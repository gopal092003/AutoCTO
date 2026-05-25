from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class SandboxStatus(StrEnum):
    CREATED = "created"

    STARTING = "starting"

    RUNNING = "running"

    STOPPED = "stopped"

    FAILED = "failed"

    DESTROYED = "destroyed"


class SandboxRuntime(StrEnum):
    DOCKER = "docker"

    CONTAINERD = "containerd"

    FIRECRACKER = "firecracker"


=====================================================
# RESOURCE LIMITS
=====================================================


@dataclass(slots=True)
class ResourceLimits:
    cpu_cores: float
    memory_mb: int
    disk_mb: int
    max_runtime_seconds: int

    def serialize_limits(
        self,
    ) -> dict[str, Any]:
        return {
            "cpu_cores": (
                self.cpu_cores
            ),
            "memory_mb": (
                self.memory_mb
            ),
            "disk_mb": (
                self.disk_mb
            ),
            "max_runtime_seconds": (
                self.max_runtime_seconds
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return (
            self.serialize_limits()
        )


=====================================================
# NETWORK POLICY
=====================================================


@dataclass(slots=True)
class NetworkPolicy:
    allow_external_egress: bool
    allow_internal_services: bool
    allowed_domains: list[str]
    blocked_domains: list[str]

    def serialize_policy(
        self,
    ) -> dict[str, Any]:
        return {
            "allow_external_egress": (
                self.allow_external_egress
            ),
            "allow_internal_services": (
                self.allow_internal_services
            ),
            "allowed_domains": (
                self.allowed_domains
            ),
            "blocked_domains": (
                self.blocked_domains
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return (
            self.serialize_policy()
        )


=====================================================
# FILESYSTEM POLICY
=====================================================


@dataclass(slots=True)
class FilesystemPolicy:
    read_only_root: bool
    writable_paths: list[str]
    blocked_paths: list[str]
    mount_workspace: bool

    def serialize_policy(
        self,
    ) -> dict[str, Any]:
        return {
            "read_only_root": (
                self.read_only_root
            ),
            "writable_paths": (
                self.writable_paths
            ),
            "blocked_paths": (
                self.blocked_paths
            ),
            "mount_workspace": (
                self.mount_workspace
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return (
            self.serialize_policy()
        )


=====================================================
# SANDBOX EXECUTION
=====================================================


@dataclass(slots=True)
class SandboxExecution:
    execution_id: str
    command: str
    started_at: datetime
    completed_at: datetime | None
    exit_code: int | None
    stdout: str
    stderr: str

    def serialize_execution(
        self,
    ) -> dict[str, Any]:
        return {
            "execution_id": (
                self.execution_id
            ),
            "command": self.command,
            "started_at": (
                self.started_at.isoformat()
            ),
            "completed_at": (
                self.completed_at.isoformat()
                if self.completed_at
                else None
            ),
            "exit_code": (
                self.exit_code
            ),
            "stdout": self.stdout,
            "stderr": self.stderr,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "execution_id": (
                self.execution_id
            ),
            "command": self.command,
            "exit_code": (
                self.exit_code
            ),
        }


=====================================================
# SANDBOX DOMAIN MODEL
=====================================================


@dataclass(slots=True)
class Sandbox:
    sandbox_id: str
    runtime: SandboxRuntime
    image: str
    status: SandboxStatus
    created_at: datetime
    updated_at: datetime
    resource_limits: (
        ResourceLimits
    )
    network_policy: (
        NetworkPolicy
    )
    filesystem_policy: (
        FilesystemPolicy
    )
    workspace_path: str
    executions: list[
        SandboxExecution
    ]

    async def start(
        self,
    ) -> None:
        logger.info(
            "sandbox_starting",
            extra={
                "sandbox_id": (
                    self.sandbox_id
                ),
            },
        )

        self.status = (
            SandboxStatus.STARTING
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

        await asyncio.sleep(
            0.1,
        )

        self.status = (
            SandboxStatus.RUNNING
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

        logger.info(
            "sandbox_started",
            extra={
                "sandbox": (
                    self.snapshot()
                ),
            },
        )

    async def stop(
        self,
    ) -> None:
        logger.info(
            "sandbox_stopping",
            extra={
                "sandbox_id": (
                    self.sandbox_id
                ),
            },
        )

        self.status = (
            SandboxStatus.STOPPED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

        logger.info(
            "sandbox_stopped",
            extra={
                "sandbox": (
                    self.snapshot()
                ),
            },
        )

    async def destroy(
        self,
    ) -> None:
        logger.info(
            "sandbox_destroying",
            extra={
                "sandbox_id": (
                    self.sandbox_id
                ),
            },
        )

        self.status = (
            SandboxStatus.DESTROYED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

        self.executions.clear()

        logger.info(
            "sandbox_destroyed",
            extra={
                "sandbox": (
                    self.snapshot()
                ),
            },
        )

    async def execute(
        self,
        command: str,
    ) -> SandboxExecution:
        logger.info(
            "sandbox_execution_started",
            extra={
                "sandbox_id": (
                    self.sandbox_id
                ),
                "command": command,
            },
        )

        execution = SandboxExecution(
            execution_id=str(
                uuid.uuid4(),
            ),
            command=command,
            started_at=datetime.now(
                UTC,
            ),
            completed_at=None,
            exit_code=None,
            stdout="",
            stderr="",
        )

        await asyncio.sleep(
            0.1,
        )

        execution.exit_code = 0

        execution.stdout = (
            "sandbox execution completed"
        )

        execution.completed_at = (
            datetime.now(
                UTC,
            )
        )

        self.executions.append(
            execution,
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

        logger.info(
            "sandbox_execution_completed",
            extra={
                "execution": (
                    execution.snapshot()
                ),
            },
        )

        return execution

    def serialize_sandbox(
        self,
    ) -> dict[str, Any]:
        return {
            "sandbox_id": (
                self.sandbox_id
            ),
            "runtime": (
                self.runtime.value
            ),
            "image": self.image,
            "status": (
                self.status.value
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "resource_limits": (
                self.resource_limits.serialize_limits()
            ),
            "network_policy": (
                self.network_policy.serialize_policy()
            ),
            "filesystem_policy": (
                self.filesystem_policy.serialize_policy()
            ),
            "workspace_path": (
                self.workspace_path
            ),
            "executions": [
                execution.serialize_execution()
                for execution in self.executions
            ],
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "sandbox_id": (
                self.sandbox_id
            ),
            "runtime": (
                self.runtime.value
            ),
            "status": (
                self.status.value
            ),
            "execution_count": len(
                self.executions,
            ),
            "workspace_path": (
                self.workspace_path
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_sandbox(
    image: str,
    workspace_path: str,
    runtime: SandboxRuntime = (
        SandboxRuntime.DOCKER
    ),
) -> Sandbox:
    now = datetime.now(
        UTC,
    )

    return Sandbox(
        sandbox_id=str(
            uuid.uuid4(),
        ),
        runtime=runtime,
        image=image,
        status=SandboxStatus.CREATED,
        created_at=now,
        updated_at=now,
        resource_limits=(
            ResourceLimits(
                cpu_cores=2.0,
                memory_mb=2048,
                disk_mb=10240,
                max_runtime_seconds=1800,
            )
        ),
        network_policy=(
            NetworkPolicy(
                allow_external_egress=False,
                allow_internal_services=True,
                allowed_domains=[],
                blocked_domains=[
                    "*",
                ],
            )
        ),
        filesystem_policy=(
            FilesystemPolicy(
                read_only_root=True,
                writable_paths=[
                    "/tmp",
                    "/workspace",
                ],
                blocked_paths=[
                    "/proc",
                    "/sys",
                    "/dev",
                ],
                mount_workspace=True,
            )
        ),
        workspace_path=workspace_path,
        executions=[],
    )