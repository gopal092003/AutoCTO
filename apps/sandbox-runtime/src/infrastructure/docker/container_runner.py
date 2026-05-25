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

import aiodocker
import aiofiles

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# CONTAINER CONFIG
=====================================================


@dataclass(slots=True)
class ContainerConfig:
    image: str
    command: list[str]
    environment: dict[str, str]
    workspace_path: str
    network_disabled: bool
    memory_limit_mb: int
    cpu_limit: float
    timeout_seconds: int
    read_only_rootfs: bool
    seccomp_profile_path: str

    def serialize_config(
        self,
    ) -> dict[str, Any]:
        return {
            "image": self.image,
            "command": self.command,
            "environment": (
                self.environment
            ),
            "workspace_path": (
                self.workspace_path
            ),
            "network_disabled": (
                self.network_disabled
            ),
            "memory_limit_mb": (
                self.memory_limit_mb
            ),
            "cpu_limit": (
                self.cpu_limit
            ),
            "timeout_seconds": (
                self.timeout_seconds
            ),
            "read_only_rootfs": (
                self.read_only_rootfs
            ),
            "seccomp_profile_path": (
                self.seccomp_profile_path
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "image": self.image,
            "command": self.command,
            "workspace_path": (
                self.workspace_path
            ),
            "network_disabled": (
                self.network_disabled
            ),
        }


=====================================================
# CONTAINER EXECUTION RESULT
=====================================================


@dataclass(slots=True)
class ContainerExecutionResult:
    container_id: str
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
            "exit_code": (
                self.exit_code
            ),
            "duration_seconds": (
                self.duration_seconds
            ),
        }


=====================================================
# CONTAINER RUNNER
=====================================================


@dataclass(slots=True)
class DockerContainerRunner:
    docker: aiodocker.Docker

    active_containers: dict[
        str,
        datetime
    ]

    async def run_container(
        self,
        config: ContainerConfig,
    ) -> ContainerExecutionResult:
        logger.info(
            "docker_container_execution_started",
            extra={
                "config": (
                    config.snapshot()
                ),
            },
        )

        started_at = datetime.now(
            UTC,
        )

        seccomp_profile = (
            await self._load_seccomp_profile(
                config.seccomp_profile_path,
            )
        )

        container_name = (
            f"autocto-sandbox-"
            f"{uuid.uuid4()}"
        )

        container_definition = {
            "Image": config.image,
            "Cmd": config.command,
            "Env": [
                (
                    f"{key}={value}"
                )
                for (
                    key,
                    value,
                ) in config.environment.items()
            ],
            "WorkingDir": (
                "/workspace"
            ),
            "AttachStdout": True,
            "AttachStderr": True,
            "Tty": False,
            "HostConfig": {
                "NetworkMode": (
                    "none"
                    if (
                        config.network_disabled
                    )
                    else "bridge"
                ),
                "ReadonlyRootfs": (
                    config.read_only_rootfs
                ),
                "Memory": (
                    config.memory_limit_mb *
                    1024 *
                    1024
                ),
                "NanoCpus": int(
                    config.cpu_limit *
                    1_000_000_000,
                ),
                "Binds": [
                    (
                        f"{config.workspace_path}"
                        f":/workspace"
                    ),
                ],
                "SecurityOpt": [
                    (
                        f"seccomp="
                        f"{config.seccomp_profile_path}"
                    ),
                ],
                "CapDrop": [
                    "ALL",
                ],
                "PidsLimit": 128,
                "AutoRemove": False,
            },
        }

        container = (
            await self.docker.containers.create(
                config=(
                    container_definition
                ),
                name=container_name,
            )
        )

        container_id = (
            container.id
        )

        self.active_containers[
            container_id
        ] = started_at

        logger.info(
            "docker_container_created",
            extra={
                "container_id": (
                    container_id
                ),
            },
        )

        try:
            await container.start()

            logger.info(
                "docker_container_started",
                extra={
                    "container_id": (
                        container_id
                    ),
                },
            )

            wait_result = (
                await asyncio.wait_for(
                    container.wait(),
                    timeout=(
                        config.timeout_seconds
                    ),
                )
            )

            exit_code = int(
                wait_result.get(
                    "StatusCode",
                    -1,
                ),
            )

            logs = (
                await container.log(
                    stdout=True,
                    stderr=True,
                )
            )

            stdout = ""
            stderr = ""

            if isinstance(
                logs,
                list,
            ):
                stdout = "\n".join(
                    str(
                        line,
                    )
                    for line in logs
                )

            completed_at = (
                datetime.now(
                    UTC,
                )
            )

            duration_seconds = (
                (
                    completed_at -
                    started_at
                ).total_seconds()
            )

            result = (
                ContainerExecutionResult(
                    container_id=(
                        container_id
                    ),
                    exit_code=(
                        exit_code
                    ),
                    stdout=stdout,
                    stderr=stderr,
                    started_at=(
                        started_at
                    ),
                    completed_at=(
                        completed_at
                    ),
                    duration_seconds=(
                        duration_seconds
                    ),
                )
            )

            logger.info(
                "docker_container_execution_completed",
                extra={
                    "result": (
                        result.snapshot()
                    ),
                },
            )

            return result

        except TimeoutError:
            logger.warning(
                "docker_container_execution_timeout",
                extra={
                    "container_id": (
                        container_id
                    ),
                },
            )

            await container.kill()

            completed_at = (
                datetime.now(
                    UTC,
                )
            )

            return (
                ContainerExecutionResult(
                    container_id=(
                        container_id
                    ),
                    exit_code=-1,
                    stdout="",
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
                "docker_container_execution_failed",
                extra={
                    "container_id": (
                        container_id
                    ),
                },
            )

            raise

        finally:
            try:
                await container.delete(
                    force=True,
                )

            except Exception:
                logger.exception(
                    "docker_container_cleanup_failed",
                    extra={
                        "container_id": (
                            container_id
                        ),
                    },
                )

            self.active_containers.pop(
                container_id,
                None,
            )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "runner": (
                "docker_container_runner"
            ),
            "active_container_count": len(
                self.active_containers,
            ),
            "active_containers": [
                {
                    "container_id": (
                        container_id
                    ),
                    "started_at": (
                        started_at.isoformat()
                    ),
                }
                for (
                    container_id,
                    started_at,
                ) in (
                    self.active_containers.items()
                )
            ],
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def close(
        self,
    ) -> None:
        logger.info(
            "docker_runner_shutdown_started",
        )

        await self.docker.close()

        logger.info(
            "docker_runner_shutdown_completed",
        )

    async def _load_seccomp_profile(
        self,
        profile_path: str,
    ) -> dict[str, Any]:
        path = Path(
            profile_path,
        )

        async with aiofiles.open(
            path,
            mode="r",
        ) as file_handle:
            content = (
                await file_handle.read()
            )

        return json.loads(
            content,
        )


=====================================================
# FACTORY
=====================================================


async def create_docker_container_runner(
) -> DockerContainerRunner:
    docker = (
        aiodocker.Docker()
    )

    return DockerContainerRunner(
        docker=docker,
        active_containers={},
    )