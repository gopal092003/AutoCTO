from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import json
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import aiofiles

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# GVISOR CONFIG
=====================================================


@dataclass(slots=True)
class GVisorRuntimeConfig:
    root_directory: str
    network_mode: str
    debug_enabled: bool
    platform: str
    file_access_mode: str
    overlay_enabled: bool
    seccomp_enabled: bool

    def serialize_config(
        self,
    ) -> dict[str, Any]:
        return {
            "root_directory": (
                self.root_directory
            ),
            "network_mode": (
                self.network_mode
            ),
            "debug_enabled": (
                self.debug_enabled
            ),
            "platform": self.platform,
            "file_access_mode": (
                self.file_access_mode
            ),
            "overlay_enabled": (
                self.overlay_enabled
            ),
            "seccomp_enabled": (
                self.seccomp_enabled
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return (
            self.serialize_config()
        )


=====================================================
# RUNSC EXECUTION REQUEST
=====================================================


@dataclass(slots=True)
class RunscExecutionRequest:
    bundle_path: str
    container_id: str
    command: list[str]
    environment: dict[str, str]
    timeout_seconds: int
    runtime_config: (
        GVisorRuntimeConfig
    )
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "bundle_path": (
                self.bundle_path
            ),
            "container_id": (
                self.container_id
            ),
            "command": self.command,
            "environment": (
                self.environment
            ),
            "timeout_seconds": (
                self.timeout_seconds
            ),
            "runtime_config": (
                self.runtime_config.serialize_config()
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "container_id": (
                self.container_id
            ),
            "bundle_path": (
                self.bundle_path
            ),
            "command": self.command,
        }


=====================================================
# RUNSC EXECUTION RESULT
=====================================================


@dataclass(slots=True)
class RunscExecutionResult:
    container_id: str
    process_id: int | None
    exit_code: int
    stdout: str
    stderr: str
    started_at: datetime
    completed_at: datetime
    duration_seconds: float

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "container_id": (
                self.container_id
            ),
            "process_id": (
                self.process_id
            ),
            "exit_code": (
                self.exit_code
            ),
            "stdout": self.stdout,
            "stderr": self.stderr,
            "started_at": (
                self.started_at.isoformat()
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
            "duration_seconds": (
                self.duration_seconds
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "container_id": (
                self.container_id
            ),
            "process_id": (
                self.process_id
            ),
            "exit_code": (
                self.exit_code
            ),
        }


=====================================================
# RUNSC ADAPTER
=====================================================


@dataclass(slots=True)
class RunscAdapter:
    runsc_binary_path: str

    active_containers: dict[
        str,
        int
    ]

    async def execute(
        self,
        request: RunscExecutionRequest,
    ) -> RunscExecutionResult:
        logger.info(
            "gvisor_execution_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        started_at = datetime.now(
            UTC,
        )

        runtime_config_path = (
            await self._write_runtime_config(
                request=(
                    request
                ),
            )
        )

        command = (
            self._build_runsc_command(
                request=request,
                runtime_config_path=(
                    runtime_config_path
                ),
            )
        )

        logger.info(
            "gvisor_command_built",
            extra={
                "container_id": (
                    request.container_id
                ),
                "command": command,
            },
        )

        stdout_chunks: list[
            str
        ] = []

        stderr_chunks: list[
            str
        ] = []

        try:
            process = (
                await asyncio.create_subprocess_exec(
                    *command,
                    stdout=(
                        asyncio.subprocess.PIPE
                    ),
                    stderr=(
                        asyncio.subprocess.PIPE
                    ),
                    cwd=(
                        request.bundle_path
                    ),
                )
            )

            self.active_containers[
                request.container_id
            ] = process.pid

            stdout_task = (
                asyncio.create_task(
                    self._stream_output(
                        stream=(
                            process.stdout
                        ),
                        chunks=(
                            stdout_chunks
                        ),
                    ),
                )
            )

            stderr_task = (
                asyncio.create_task(
                    self._stream_output(
                        stream=(
                            process.stderr
                        ),
                        chunks=(
                            stderr_chunks
                        ),
                    ),
                )
            )

            exit_code = (
                await asyncio.wait_for(
                    process.wait(),
                    timeout=(
                        request.timeout_seconds
                    ),
                )
            )

            await stdout_task

            await stderr_task

            completed_at = (
                datetime.now(
                    UTC,
                )
            )

            result = (
                RunscExecutionResult(
                    container_id=(
                        request.container_id
                    ),
                    process_id=(
                        process.pid
                    ),
                    exit_code=(
                        exit_code
                    ),
                    stdout="\n".join(
                        stdout_chunks,
                    ),
                    stderr="\n".join(
                        stderr_chunks,
                    ),
                    started_at=(
                        started_at
                    ),
                    completed_at=(
                        completed_at
                    ),
                    duration_seconds=(
                        (
                            completed_at -
                            started_at
                        ).total_seconds()
                    ),
                )
            )

            logger.info(
                "gvisor_execution_completed",
                extra={
                    "result": (
                        result.snapshot()
                    ),
                },
            )

            return result

        except TimeoutError:
            logger.warning(
                "gvisor_execution_timeout",
                extra={
                    "container_id": (
                        request.container_id
                    ),
                },
            )

            await self.kill_container(
                request.container_id,
            )

            completed_at = (
                datetime.now(
                    UTC,
                )
            )

            return (
                RunscExecutionResult(
                    container_id=(
                        request.container_id
                    ),
                    process_id=None,
                    exit_code=-1,
                    stdout="\n".join(
                        stdout_chunks,
                    ),
                    stderr=(
                        "execution timeout"
                    ),
                    started_at=(
                        started_at
                    ),
                    completed_at=(
                        completed_at
                    ),
                    duration_seconds=(
                        (
                            completed_at -
                            started_at
                        ).total_seconds()
                    ),
                )
            )

        except Exception:
            logger.exception(
                "gvisor_execution_failed",
                extra={
                    "container_id": (
                        request.container_id
                    ),
                },
            )

            raise

        finally:
            self.active_containers.pop(
                request.container_id,
                None,
            )

            await self._cleanup_runtime_config(
                runtime_config_path=(
                    runtime_config_path
                ),
            )

    async def kill_container(
        self,
        container_id: str,
    ) -> None:
        logger.info(
            "gvisor_container_kill_started",
            extra={
                "container_id": (
                    container_id
                ),
            },
        )

        command = [
            self.runsc_binary_path,
            "--root=/tmp/autocto-runsc",
            "kill",
            container_id,
            "SIGKILL",
        ]

        try:
            process = (
                await asyncio.create_subprocess_exec(
                    *command,
                    stdout=(
                        asyncio.subprocess.PIPE
                    ),
                    stderr=(
                        asyncio.subprocess.PIPE
                    ),
                )
            )

            await process.wait()

            logger.info(
                "gvisor_container_killed",
                extra={
                    "container_id": (
                        container_id
                    ),
                },
            )

        except Exception:
            logger.exception(
                "gvisor_container_kill_failed",
                extra={
                    "container_id": (
                        container_id
                    ),
                },
            )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "adapter": (
                "runsc_adapter"
            ),
            "runsc_binary_path": (
                self.runsc_binary_path
            ),
            "active_container_count": len(
                self.active_containers,
            ),
            "active_containers": (
                self.active_containers
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _stream_output(
        self,
        stream: (
            asyncio.StreamReader |
            None
        ),
        chunks: list[str],
    ) -> None:
        if stream is None:
            return

        while True:
            line = (
                await stream.readline()
            )

            if not line:
                break

            decoded = line.decode(
                "utf-8",
                errors="ignore",
            ).rstrip()

            chunks.append(
                decoded,
            )

    async def _write_runtime_config(
        self,
        request: RunscExecutionRequest,
    ) -> str:
        runtime_config = {
            "root": (
                request.runtime_config.root_directory
            ),
            "network": (
                request.runtime_config.network_mode
            ),
            "debug": (
                request.runtime_config.debug_enabled
            ),
            "platform": (
                request.runtime_config.platform
            ),
            "file-access": (
                request.runtime_config.file_access_mode
            ),
            "overlay": (
                request.runtime_config.overlay_enabled
            ),
            "seccomp": (
                request.runtime_config.seccomp_enabled
            ),
            "container_id": (
                request.container_id
            ),
            "generated_at": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

        config_path = (
            Path("/tmp") /
            (
                f"runsc-config-"
                f"{uuid.uuid4()}.json"
            )
        )

        async with aiofiles.open(
            config_path,
            mode="w",
        ) as file_handle:
            await file_handle.write(
                json.dumps(
                    runtime_config,
                    indent=2,
                ),
            )

        return str(
            config_path,
        )

    async def _cleanup_runtime_config(
        self,
        runtime_config_path: str,
    ) -> None:
        path = Path(
            runtime_config_path,
        )

        if not path.exists():
            return

        try:
            await asyncio.to_thread(
                path.unlink,
            )

        except Exception:
            logger.exception(
                "gvisor_runtime_config_cleanup_failed",
                extra={
                    "runtime_config_path": (
                        runtime_config_path
                    ),
                },
            )

    def _build_runsc_command(
        self,
        request: RunscExecutionRequest,
        runtime_config_path: str,
    ) -> list[str]:
        return [
            self.runsc_binary_path,
            "--root",
            (
                request.runtime_config.root_directory
            ),
            "--network",
            (
                request.runtime_config.network_mode
            ),
            "--platform",
            (
                request.runtime_config.platform
            ),
            "--file-access",
            (
                request.runtime_config.file_access_mode
            ),
            "run",
            "--bundle",
            request.bundle_path,
            request.container_id,
        ]


=====================================================
# FACTORY
=====================================================


def create_runsc_adapter(
    runsc_binary_path: str = (
        "/usr/local/bin/runsc"
    ),
) -> RunscAdapter:
    return RunscAdapter(
        runsc_binary_path=(
            runsc_binary_path
        ),
        active_containers={},
    )