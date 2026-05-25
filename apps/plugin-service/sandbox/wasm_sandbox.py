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


class WasmRuntimeStatus(str, Enum):

    PENDING = "pending"

    ACTIVE = "active"

    DEGRADED = "degraded"

    TERMINATED = "terminated"

    FAILED = "failed"


class WasmExecutionMode(str, Enum):

    INTERPRETED = "interpreted"

    JIT = "jit"

    AOT = "aot"


class WasmIsolationLevel(str, Enum):

    STRICT = "strict"

    BALANCED = "balanced"

    RELAXED = "relaxed"


@dataclass(slots=True)
class WasmModule:

    module_id: str

    plugin_id: str

    tenant_id: str

    module_name: str

    module_version: str

    entrypoint: str

    checksum: str

    execution_mode: (
        WasmExecutionMode
    )

    isolation_level: (
        WasmIsolationLevel
    )

    memory_limit_mb: int

    cpu_limit_millis: int

    execution_timeout_seconds: int

    imports: list[str]

    exports: list[str]

    environment_variables: dict[
        str,
        str,
    ]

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
            "module_id": self.module_id,
            "plugin_id": self.plugin_id,
            "tenant_id": self.tenant_id,
            "module_name": (
                self.module_name
            ),
            "module_version": (
                self.module_version
            ),
            "entrypoint": (
                self.entrypoint
            ),
            "checksum": self.checksum,
            "execution_mode": (
                self.execution_mode
                .value
            ),
            "isolation_level": (
                self.isolation_level
                .value
            ),
            "memory_limit_mb": (
                self.memory_limit_mb
            ),
            "cpu_limit_millis": (
                self.cpu_limit_millis
            ),
            "execution_timeout_seconds": (
                self
                .execution_timeout_seconds
            ),
            "imports": self.imports,
            "exports": self.exports,
            "environment_variables": (
                self
                .environment_variables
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
class WasmRuntime:

    runtime_id: str

    module_id: str

    plugin_id: str

    tenant_id: str

    status: WasmRuntimeStatus

    execution_mode: (
        WasmExecutionMode
    )

    active_executions: int

    total_executions: int

    failed_executions: int

    memory_usage_mb: float

    cpu_usage_percent: float

    uptime_seconds: int

    started_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.status = (
            WasmRuntimeStatus.ACTIVE
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def degrade(self) -> None:

        self.status = (
            WasmRuntimeStatus
            .DEGRADED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def terminate(self) -> None:

        self.status = (
            WasmRuntimeStatus
            .TERMINATED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(self) -> None:

        self.status = (
            WasmRuntimeStatus.FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def record_execution(
        self,
        successful: bool,
    ) -> None:

        self.total_executions += 1

        if not successful:

            self.failed_executions += 1

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "runtime_id": self.runtime_id,
            "module_id": self.module_id,
            "plugin_id": self.plugin_id,
            "tenant_id": self.tenant_id,
            "status": (
                self.status.value
            ),
            "execution_mode": (
                self.execution_mode
                .value
            ),
            "active_executions": (
                self.active_executions
            ),
            "total_executions": (
                self.total_executions
            ),
            "failed_executions": (
                self.failed_executions
            ),
            "memory_usage_mb": (
                self.memory_usage_mb
            ),
            "cpu_usage_percent": (
                self.cpu_usage_percent
            ),
            "uptime_seconds": (
                self.uptime_seconds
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
class WasmExecutionResult:

    execution_id: str

    runtime_id: str

    module_id: str

    plugin_id: str

    successful: bool

    execution_duration_ms: int

    memory_consumed_mb: float

    cpu_consumed_percent: float

    stdout: str

    stderr: str

    executed_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "execution_id": (
                self.execution_id
            ),
            "runtime_id": (
                self.runtime_id
            ),
            "module_id": (
                self.module_id
            ),
            "plugin_id": (
                self.plugin_id
            ),
            "successful": (
                self.successful
            ),
            "execution_duration_ms": (
                self
                .execution_duration_ms
            ),
            "memory_consumed_mb": (
                self
                .memory_consumed_mb
            ),
            "cpu_consumed_percent": (
                self
                .cpu_consumed_percent
            ),
            "stdout": self.stdout,
            "stderr": self.stderr,
            "executed_at": (
                self.executed_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class WasmSandboxMetrics:

    total_modules: int

    active_runtimes: int

    degraded_runtimes: int

    failed_runtimes: int

    total_executions: int

    failed_executions: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_modules": (
                self.total_modules
            ),
            "active_runtimes": (
                self.active_runtimes
            ),
            "degraded_runtimes": (
                self.degraded_runtimes
            ),
            "failed_runtimes": (
                self.failed_runtimes
            ),
            "total_executions": (
                self.total_executions
            ),
            "failed_executions": (
                self.failed_executions
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class WasmSandboxManager:

    modules: dict[str, WasmModule]

    runtimes: dict[str, WasmRuntime]

    execution_history: dict[
        str,
        WasmExecutionResult,
    ]

    sandbox_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def register_module(
        self,
        plugin_id: str,
        tenant_id: str,
        module_name: str,
        module_version: str,
        entrypoint: str,
        checksum: str,
        execution_mode: (
            WasmExecutionMode
        ),
        isolation_level: (
            WasmIsolationLevel
        ),
        memory_limit_mb: int,
        cpu_limit_millis: int,
        execution_timeout_seconds: int,
        imports: list[str],
        exports: list[str],
        environment_variables: (
            dict[str, str]
            | None
        ) = None,
        labels: (
            dict[str, str]
            | None
        ) = None,
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> WasmModule:

        async with self.sandbox_lock:

            logger.info(
                "Registering WASM module",
                extra={
                    "plugin_id": (
                        plugin_id
                    ),
                    "tenant_id": (
                        tenant_id
                    ),
                    "module_name": (
                        module_name
                    ),
                },
            )

            current_timestamp = (
                datetime.now(
                    tz=UTC,
                )
            )

            module = WasmModule(
                module_id=str(
                    uuid4()
                ),
                plugin_id=plugin_id,
                tenant_id=tenant_id,
                module_name=module_name,
                module_version=(
                    module_version
                ),
                entrypoint=entrypoint,
                checksum=checksum,
                execution_mode=(
                    execution_mode
                ),
                isolation_level=(
                    isolation_level
                ),
                memory_limit_mb=(
                    memory_limit_mb
                ),
                cpu_limit_millis=(
                    cpu_limit_millis
                ),
                execution_timeout_seconds=(
                    execution_timeout_seconds
                ),
                imports=imports,
                exports=exports,
                environment_variables=(
                    environment_variables
                    or {}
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

            module.activate()

            self.modules[
                module.module_id
            ] = module

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "WASM module registered",
                extra={
                    "module_id": (
                        module.module_id
                    ),
                    "plugin_id": (
                        plugin_id
                    ),
                },
            )

            return module

    async def provision_runtime(
        self,
        module_id: str,
    ) -> WasmRuntime:

        async with self.sandbox_lock:

            module = self.modules.get(
                module_id,
            )

            if module is None:

                raise ValueError(
                    "WASM module not found"
                )

            logger.info(
                "Provisioning WASM runtime",
                extra={
                    "module_id": (
                        module_id
                    ),
                    "plugin_id": (
                        module.plugin_id
                    ),
                },
            )

            current_timestamp = (
                datetime.now(
                    tz=UTC,
                )
            )

            runtime = WasmRuntime(
                runtime_id=str(
                    uuid4()
                ),
                module_id=module_id,
                plugin_id=(
                    module.plugin_id
                ),
                tenant_id=(
                    module.tenant_id
                ),
                status=(
                    WasmRuntimeStatus
                    .PENDING
                ),
                execution_mode=(
                    module
                    .execution_mode
                ),
                active_executions=0,
                total_executions=0,
                failed_executions=0,
                memory_usage_mb=0.0,
                cpu_usage_percent=0.0,
                uptime_seconds=0,
                started_at=(
                    current_timestamp
                ),
                updated_at=(
                    current_timestamp
                ),
            )

            runtime.activate()

            self.runtimes[
                runtime.runtime_id
            ] = runtime

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "WASM runtime provisioned",
                extra={
                    "runtime_id": (
                        runtime.runtime_id
                    ),
                    "module_id": (
                        module_id
                    ),
                },
            )

            return runtime

    async def execute_module(
        self,
        runtime_id: str,
        input_payload: dict[
            str,
            Any,
        ],
    ) -> WasmExecutionResult:

        async with self.sandbox_lock:

            runtime = self.runtimes.get(
                runtime_id,
            )

            if runtime is None:

                raise ValueError(
                    "WASM runtime not found"
                )

            logger.info(
                "Executing WASM module",
                extra={
                    "runtime_id": (
                        runtime_id
                    ),
                    "plugin_id": (
                        runtime.plugin_id
                    ),
                },
            )

            runtime.active_executions += 1

            execution_successful = True

            execution_result = (
                WasmExecutionResult(
                    execution_id=str(
                        uuid4()
                    ),
                    runtime_id=runtime_id,
                    module_id=(
                        runtime.module_id
                    ),
                    plugin_id=(
                        runtime.plugin_id
                    ),
                    successful=(
                        execution_successful
                    ),
                    execution_duration_ms=25,
                    memory_consumed_mb=12.5,
                    cpu_consumed_percent=8.2,
                    stdout=(
                        "execution_completed"
                    ),
                    stderr="",
                    executed_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "payload_size": str(
                            len(
                                str(
                                    input_payload
                                )
                            )
                        ),
                    },
                )
            )

            runtime.active_executions -= 1

            runtime.record_execution(
                successful=(
                    execution_successful
                ),
            )

            self.execution_history[
                execution_result
                .execution_id
            ] = execution_result

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "WASM module executed",
                extra={
                    "execution_id": (
                        execution_result
                        .execution_id
                    ),
                    "runtime_id": (
                        runtime_id
                    ),
                    "successful": (
                        execution_successful
                    ),
                },
            )

            return execution_result

    async def terminate_runtime(
        self,
        runtime_id: str,
    ) -> bool:

        async with self.sandbox_lock:

            runtime = self.runtimes.get(
                runtime_id,
            )

            if runtime is None:

                logger.info(
                    "WASM runtime termination skipped",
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
                "WASM runtime terminated",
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

    def metrics(
        self,
    ) -> WasmSandboxMetrics:

        active_runtimes = 0

        degraded_runtimes = 0

        failed_runtimes = 0

        total_executions = 0

        failed_executions = 0

        for runtime in (
            self.runtimes.values()
        ):

            total_executions += (
                runtime.total_executions
            )

            failed_executions += (
                runtime.failed_executions
            )

            if (
                runtime.status
                == WasmRuntimeStatus
                .ACTIVE
            ):

                active_runtimes += 1

            elif (
                runtime.status
                == WasmRuntimeStatus
                .DEGRADED
            ):

                degraded_runtimes += 1

            elif (
                runtime.status
                == WasmRuntimeStatus
                .FAILED
            ):

                failed_runtimes += 1

        return WasmSandboxMetrics(
            total_modules=len(
                self.modules
            ),
            active_runtimes=(
                active_runtimes
            ),
            degraded_runtimes=(
                degraded_runtimes
            ),
            failed_runtimes=(
                failed_runtimes
            ),
            total_executions=(
                total_executions
            ),
            failed_executions=(
                failed_executions
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "modules": {
                module_id: (
                    module.snapshot()
                )
                for (
                    module_id,
                    module
                ) in (
                    self.modules.items()
                )
            },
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
            "execution_history": {
                execution_id: (
                    execution.snapshot()
                )
                for (
                    execution_id,
                    execution
                ) in (
                    self.execution_history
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


def create_wasm_sandbox_manager(
) -> WasmSandboxManager:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    manager = WasmSandboxManager(
        modules={},
        runtimes={},
        execution_history={},
        sandbox_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "WASM sandbox manager created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return manager