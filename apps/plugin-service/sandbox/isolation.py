from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

import structlog


logger = structlog.get_logger(__name__)


class IsolationMode(str, Enum):

    NAMESPACE = "namespace"

    PROCESS = "process"

    CONTAINER = "container"

    SANDBOX = "sandbox"

    VM = "vm"


class IsolationStatus(str, Enum):

    PENDING = "pending"

    ACTIVE = "active"

    DEGRADED = "degraded"

    TERMINATED = "terminated"

    FAILED = "failed"


class IsolationPolicy(str, Enum):

    STRICT = "strict"

    BALANCED = "balanced"

    PERMISSIVE = "permissive"


@dataclass(slots=True)
class IsolationBoundary:

    boundary_id: str

    plugin_id: str

    tenant_id: str

    namespace: str

    runtime_id: str

    isolation_mode: IsolationMode

    isolation_policy: IsolationPolicy

    network_access_enabled: bool

    filesystem_access_enabled: bool

    secret_access_enabled: bool

    cpu_limit_cores: int

    memory_limit_mb: int

    execution_timeout_seconds: int

    labels: dict[str, str]

    metadata: dict[str, str]

    created_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "boundary_id": (
                self.boundary_id
            ),
            "plugin_id": self.plugin_id,
            "tenant_id": self.tenant_id,
            "namespace": self.namespace,
            "runtime_id": self.runtime_id,
            "isolation_mode": (
                self.isolation_mode
                .value
            ),
            "isolation_policy": (
                self.isolation_policy
                .value
            ),
            "network_access_enabled": (
                self
                .network_access_enabled
            ),
            "filesystem_access_enabled": (
                self
                .filesystem_access_enabled
            ),
            "secret_access_enabled": (
                self
                .secret_access_enabled
            ),
            "cpu_limit_cores": (
                self.cpu_limit_cores
            ),
            "memory_limit_mb": (
                self.memory_limit_mb
            ),
            "execution_timeout_seconds": (
                self
                .execution_timeout_seconds
            ),
            "labels": self.labels,
            "metadata": self.metadata,
            "created_at": (
                self.created_at
                .isoformat()
            ),
            "updated_at": (
                self.updated_at
                .isoformat()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class SandboxRuntime:

    runtime_id: str

    plugin_id: str

    tenant_id: str

    isolation_mode: IsolationMode

    status: IsolationStatus

    process_count: int

    active_executions: int

    cpu_usage_percent: float

    memory_usage_mb: float

    network_egress_kb: float

    filesystem_usage_mb: float

    started_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.status = (
            IsolationStatus.ACTIVE
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def degrade(self) -> None:

        self.status = (
            IsolationStatus.DEGRADED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def terminate(self) -> None:

        self.status = (
            IsolationStatus.TERMINATED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(self) -> None:

        self.status = (
            IsolationStatus.FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "runtime_id": self.runtime_id,
            "plugin_id": self.plugin_id,
            "tenant_id": self.tenant_id,
            "isolation_mode": (
                self.isolation_mode
                .value
            ),
            "status": (
                self.status.value
            ),
            "process_count": (
                self.process_count
            ),
            "active_executions": (
                self.active_executions
            ),
            "cpu_usage_percent": (
                self.cpu_usage_percent
            ),
            "memory_usage_mb": (
                self.memory_usage_mb
            ),
            "network_egress_kb": (
                self.network_egress_kb
            ),
            "filesystem_usage_mb": (
                self
                .filesystem_usage_mb
            ),
            "started_at": (
                self.started_at
                .isoformat()
            ),
            "updated_at": (
                self.updated_at
                .isoformat()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class IsolationMetrics:

    total_runtimes: int

    active_runtimes: int

    degraded_runtimes: int

    terminated_runtimes: int

    failed_runtimes: int

    total_boundaries: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_runtimes": (
                self.total_runtimes
            ),
            "active_runtimes": (
                self.active_runtimes
            ),
            "degraded_runtimes": (
                self.degraded_runtimes
            ),
            "terminated_runtimes": (
                self.terminated_runtimes
            ),
            "failed_runtimes": (
                self.failed_runtimes
            ),
            "total_boundaries": (
                self.total_boundaries
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class SandboxIsolationManager:

    runtimes: dict[
        str,
        SandboxRuntime
    ]

    boundaries: dict[
        str,
        IsolationBoundary
    ]

    isolation_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def provision_runtime(
        self,
        plugin_id: str,
        tenant_id: str,
        isolation_mode: IsolationMode,
        isolation_policy: (
            IsolationPolicy
        ),
        namespace: str,
        cpu_limit_cores: int,
        memory_limit_mb: int,
        execution_timeout_seconds: int,
        network_access_enabled: bool = False,
        filesystem_access_enabled: bool = False,
        secret_access_enabled: bool = False,
        labels: (
            dict[str, str]
            | None
        ) = None,
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> SandboxRuntime:

        async with self.isolation_lock:

            logger.info(
                "Provisioning sandbox runtime",
                extra={
                    "plugin_id": (
                        plugin_id
                    ),
                    "tenant_id": (
                        tenant_id
                    ),
                    "isolation_mode": (
                        isolation_mode
                        .value
                    ),
                },
            )

            current_timestamp = (
                datetime.now(
                    tz=UTC,
                )
            )

            runtime_id = str(
                uuid4()
            )

            boundary_id = str(
                uuid4()
            )

            boundary = IsolationBoundary(
                boundary_id=boundary_id,
                plugin_id=plugin_id,
                tenant_id=tenant_id,
                namespace=namespace,
                runtime_id=runtime_id,
                isolation_mode=(
                    isolation_mode
                ),
                isolation_policy=(
                    isolation_policy
                ),
                network_access_enabled=(
                    network_access_enabled
                ),
                filesystem_access_enabled=(
                    filesystem_access_enabled
                ),
                secret_access_enabled=(
                    secret_access_enabled
                ),
                cpu_limit_cores=(
                    cpu_limit_cores
                ),
                memory_limit_mb=(
                    memory_limit_mb
                ),
                execution_timeout_seconds=(
                    execution_timeout_seconds
                ),
                labels=labels or {},
                metadata=metadata or {},
                created_at=(
                    current_timestamp
                ),
                updated_at=(
                    current_timestamp
                ),
            )

            runtime = SandboxRuntime(
                runtime_id=runtime_id,
                plugin_id=plugin_id,
                tenant_id=tenant_id,
                isolation_mode=(
                    isolation_mode
                ),
                status=(
                    IsolationStatus
                    .PENDING
                ),
                process_count=0,
                active_executions=0,
                cpu_usage_percent=0.0,
                memory_usage_mb=0.0,
                network_egress_kb=0.0,
                filesystem_usage_mb=0.0,
                started_at=(
                    current_timestamp
                ),
                updated_at=(
                    current_timestamp
                ),
            )

            runtime.activate()

            boundary.activate()

            self.runtimes[
                runtime.runtime_id
            ] = runtime

            self.boundaries[
                boundary.boundary_id
            ] = boundary

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Sandbox runtime provisioned",
                extra={
                    "runtime_id": (
                        runtime.runtime_id
                    ),
                    "boundary_id": (
                        boundary
                        .boundary_id
                    ),
                    "plugin_id": (
                        plugin_id
                    ),
                },
            )

            return runtime

    async def terminate_runtime(
        self,
        runtime_id: str,
    ) -> bool:

        async with self.isolation_lock:

            runtime = (
                self.runtimes.get(
                    runtime_id,
                )
            )

            if runtime is None:

                logger.info(
                    "Runtime termination skipped",
                    extra={
                        "runtime_id": (
                            runtime_id
                        ),
                        "reason": (
                            "runtime_not_found"
                        ),
                    },
                )

                return False

            runtime.terminate()

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Sandbox runtime terminated",
                extra={
                    "runtime_id": (
                        runtime_id
                    ),
                    "plugin_id": (
                        runtime
                        .plugin_id
                    ),
                },
            )

            return True

    async def get_runtime(
        self,
        runtime_id: str,
    ) -> (
        SandboxRuntime
        | None
    ):

        async with self.isolation_lock:

            runtime = (
                self.runtimes.get(
                    runtime_id,
                )
            )

            logger.info(
                "Sandbox runtime retrieved",
                extra={
                    "runtime_id": (
                        runtime_id
                    ),
                    "runtime_found": (
                        runtime
                        is not None
                    ),
                },
            )

            return runtime

    async def get_boundary(
        self,
        boundary_id: str,
    ) -> (
        IsolationBoundary
        | None
    ):

        async with self.isolation_lock:

            boundary = (
                self.boundaries.get(
                    boundary_id,
                )
            )

            logger.info(
                "Isolation boundary retrieved",
                extra={
                    "boundary_id": (
                        boundary_id
                    ),
                    "boundary_found": (
                        boundary
                        is not None
                    ),
                },
            )

            return boundary

    def metrics(
        self,
    ) -> IsolationMetrics:

        active_runtimes = 0

        degraded_runtimes = 0

        terminated_runtimes = 0

        failed_runtimes = 0

        for runtime in (
            self.runtimes.values()
        ):

            if (
                runtime.status
                == IsolationStatus
                .ACTIVE
            ):

                active_runtimes += 1

            elif (
                runtime.status
                == IsolationStatus
                .DEGRADED
            ):

                degraded_runtimes += 1

            elif (
                runtime.status
                == IsolationStatus
                .TERMINATED
            ):

                terminated_runtimes += 1

            elif (
                runtime.status
                == IsolationStatus
                .FAILED
            ):

                failed_runtimes += 1

        return IsolationMetrics(
            total_runtimes=len(
                self.runtimes
            ),
            active_runtimes=(
                active_runtimes
            ),
            degraded_runtimes=(
                degraded_runtimes
            ),
            terminated_runtimes=(
                terminated_runtimes
            ),
            failed_runtimes=(
                failed_runtimes
            ),
            total_boundaries=len(
                self.boundaries
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "runtimes": {
                runtime_id: (
                    runtime.snapshot()
                )
                for (
                    runtime_id,
                    runtime
                ) in (
                    self.runtimes.items()
                )
            },
            "boundaries": {
                boundary_id: (
                    boundary.snapshot()
                )
                for (
                    boundary_id,
                    boundary
                ) in (
                    self.boundaries
                    .items()
                )
            },
            "metrics": (
                self.metrics()
                .snapshot()
            ),
            "created_at": (
                self.created_at
                .isoformat()
            ),
            "updated_at": (
                self.updated_at
                .isoformat()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_sandbox_isolation_manager(
) -> SandboxIsolationManager:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    manager = SandboxIsolationManager(
        runtimes={},
        boundaries={},
        isolation_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Sandbox isolation manager created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return manager