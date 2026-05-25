from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import json
import logging
import os
import signal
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
# FIRECRACKER PROCESS
=====================================================


@dataclass(slots=True)
class FirecrackerProcess:
    vm_id: str
    process_id: int
    socket_path: str
    config_path: str
    started_at: datetime

    def serialize_process(
        self,
    ) -> dict[str, Any]:
        return {
            "vm_id": self.vm_id,
            "process_id": (
                self.process_id
            ),
            "socket_path": (
                self.socket_path
            ),
            "config_path": (
                self.config_path
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "vm_id": self.vm_id,
            "process_id": (
                self.process_id
            ),
            "socket_path": (
                self.socket_path
            ),
        }


=====================================================
# VM LAUNCH REQUEST
=====================================================


@dataclass(slots=True)
class FirecrackerLaunchRequest:
    vm_config_path: str
    firecracker_binary_path: str
    jailer_binary_path: str | None
    workspace_path: str
    enable_jailer: bool = True
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "vm_config_path": (
                self.vm_config_path
            ),
            "firecracker_binary_path": (
                self.firecracker_binary_path
            ),
            "jailer_binary_path": (
                self.jailer_binary_path
            ),
            "workspace_path": (
                self.workspace_path
            ),
            "enable_jailer": (
                self.enable_jailer
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "vm_config_path": (
                self.vm_config_path
            ),
            "workspace_path": (
                self.workspace_path
            ),
            "enable_jailer": (
                self.enable_jailer
            ),
        }


=====================================================
# VM LAUNCH RESULT
=====================================================


@dataclass(slots=True)
class FirecrackerLaunchResult:
    vm_id: str
    process: FirecrackerProcess
    launched_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "vm_id": self.vm_id,
            "process": (
                self.process.serialize_process()
            ),
            "launched_at": (
                self.launched_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "vm_id": self.vm_id,
            "process_id": (
                self.process.process_id
            ),
        }


=====================================================
# VM TERMINATION RESULT
=====================================================


@dataclass(slots=True)
class FirecrackerTerminationResult:
    vm_id: str
    terminated: bool
    terminated_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "vm_id": self.vm_id,
            "terminated": (
                self.terminated
            ),
            "terminated_at": (
                self.terminated_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "vm_id": self.vm_id,
            "terminated": (
                self.terminated
            ),
        }


=====================================================
# FIRECRACKER VM LAUNCHER
=====================================================


@dataclass(slots=True)
class FirecrackerVMLauncher:
    active_processes: dict[
        str,
        FirecrackerProcess
    ]

    async def launch_vm(
        self,
        request: FirecrackerLaunchRequest,
    ) -> FirecrackerLaunchResult:
        logger.info(
            "firecracker_vm_launch_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        vm_id = str(
            uuid.uuid4(),
        )

        socket_path = (
            f"/tmp/firecracker-"
            f"{vm_id}.sock"
        )

        config_payload = (
            await self._load_config(
                config_path=(
                    request.vm_config_path
                ),
            )
        )

        config_payload[
            "api-sock"
        ] = socket_path

        runtime_config_path = (
            await self._write_runtime_config(
                vm_id=vm_id,
                config=config_payload,
            )
        )

        command = (
            self._build_launch_command(
                request=request,
                vm_id=vm_id,
                socket_path=socket_path,
                config_path=(
                    runtime_config_path
                ),
            )
        )

        logger.info(
            "firecracker_launch_command_built",
            extra={
                "vm_id": vm_id,
                "command": command,
            },
        )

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

        firecracker_process = (
            FirecrackerProcess(
                vm_id=vm_id,
                process_id=process.pid,
                socket_path=(
                    socket_path
                ),
                config_path=(
                    runtime_config_path
                ),
                started_at=datetime.now(
                    UTC,
                ),
            )
        )

        self.active_processes[
            vm_id
        ] = firecracker_process

        await asyncio.sleep(
            1.0,
        )

        result = (
            FirecrackerLaunchResult(
                vm_id=vm_id,
                process=(
                    firecracker_process
                ),
                launched_at=datetime.now(
                    UTC,
                ),
            )
        )

        logger.info(
            "firecracker_vm_launch_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    async def terminate_vm(
        self,
        vm_id: str,
    ) -> FirecrackerTerminationResult:
        logger.info(
            "firecracker_vm_termination_started",
            extra={
                "vm_id": vm_id,
            },
        )

        process = (
            self.active_processes.get(
                vm_id,
            )
        )

        if process is None:
            logger.warning(
                "firecracker_vm_not_found",
                extra={
                    "vm_id": vm_id,
                },
            )

            return (
                FirecrackerTerminationResult(
                    vm_id=vm_id,
                    terminated=False,
                    terminated_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

        try:
            os.kill(
                process.process_id,
                signal.SIGTERM,
            )

            await asyncio.sleep(
                0.5,
            )

            socket_path = Path(
                process.socket_path,
            )

            if socket_path.exists():
                await asyncio.to_thread(
                    socket_path.unlink,
                )

            config_path = Path(
                process.config_path,
            )

            if config_path.exists():
                await asyncio.to_thread(
                    config_path.unlink,
                )

            self.active_processes.pop(
                vm_id,
                None,
            )

            result = (
                FirecrackerTerminationResult(
                    vm_id=vm_id,
                    terminated=True,
                    terminated_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

            logger.info(
                "firecracker_vm_termination_completed",
                extra={
                    "result": (
                        result.snapshot()
                    ),
                },
            )

            return result

        except Exception:
            logger.exception(
                "firecracker_vm_termination_failed",
                extra={
                    "vm_id": vm_id,
                },
            )

            return (
                FirecrackerTerminationResult(
                    vm_id=vm_id,
                    terminated=False,
                    terminated_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "launcher": (
                "firecracker_vm_launcher"
            ),
            "active_vm_count": len(
                self.active_processes,
            ),
            "active_vms": [
                process.snapshot()
                for process in (
                    self.active_processes.values()
                )
            ],
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _load_config(
        self,
        config_path: str,
    ) -> dict[str, Any]:
        async with aiofiles.open(
            config_path,
            mode="r",
        ) as file_handle:
            content = (
                await file_handle.read()
            )

        return json.loads(
            content,
        )

    async def _write_runtime_config(
        self,
        vm_id: str,
        config: dict[str, Any],
    ) -> str:
        runtime_path = (
            Path("/tmp") /
            f"firecracker-{vm_id}.json"
        )

        async with aiofiles.open(
            runtime_path,
            mode="w",
        ) as file_handle:
            await file_handle.write(
                json.dumps(
                    config,
                    indent=2,
                ),
            )

        return str(
            runtime_path,
        )

    def _build_launch_command(
        self,
        request: FirecrackerLaunchRequest,
        vm_id: str,
        socket_path: str,
        config_path: str,
    ) -> list[str]:
        if (
            request.enable_jailer and
            request.jailer_binary_path
        ):
            return [
                request.jailer_binary_path,
                "--id",
                vm_id,
                "--exec-file",
                request.firecracker_binary_path,
                "--uid",
                "1000",
                "--gid",
                "1000",
                "--",
                "--api-sock",
                socket_path,
                "--config-file",
                config_path,
            ]

        return [
            request.firecracker_binary_path,
            "--api-sock",
            socket_path,
            "--config-file",
            config_path,
        ]


=====================================================
# FACTORY
=====================================================


def create_firecracker_vm_launcher(
) -> FirecrackerVMLauncher:
    return FirecrackerVMLauncher(
        active_processes={},
    )