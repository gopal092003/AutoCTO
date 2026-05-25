"""
=========================================================
Async Workflow Executor
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    StepExecutionStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ExecutionResult,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ResultStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    StepExecutionResult,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Async Handler Type
=========================================================
"""

AsyncExecutionHandler = Callable[
    [
        ExecutionStep,
        dict[str, Any],
    ],
    Awaitable[
        dict[str, Any]
    ],
]


"""
=========================================================
Registered Async Handler
=========================================================
"""


@dataclass(slots=True)
class RegisteredAsyncHandler:
    """
    Registered async execution handler.
    """

    name: str

    handler: AsyncExecutionHandler

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Async Executor
=========================================================
"""


class AsyncExecutor:
    """
    Concurrent async workflow executor.
    """

    def __init__(
        self,
        *,
        max_concurrency: int = 20,
    ) -> None:
        self._handlers: dict[
            str,
            RegisteredAsyncHandler,
        ] = {}

        self._semaphore = (
            asyncio.Semaphore(
                max_concurrency
            )
        )

        self._max_concurrency = (
            max_concurrency
        )

    """
    =====================================================
    Handler Registry
    =====================================================
    """

    def register(
        self,
        name: str,
        handler: AsyncExecutionHandler,
        *,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Register async handler.
        """

        self._handlers[name] = (
            RegisteredAsyncHandler(
                name=name,
                handler=handler,
                metadata=(
                    metadata or {}
                ),
            )
        )

        logger.info(
            "Registered async handler",
            extra={
                "handler": name
            },
        )

    def has_handler(
        self,
        name: str,
    ) -> bool:
        """
        Determine handler existence.
        """

        return (
            name
            in self._handlers
        )

    """
    =====================================================
    Workflow Execution
    =====================================================
    """

    async def execute(
        self,
        plan: ExecutionPlan,
    ) -> ExecutionResult:
        """
        Execute workflow plan asynchronously.
        """

        logger.info(
            "Starting async execution",
            extra={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
            },
        )

        plan.validate()

        plan.start()

        result = (
            ExecutionResult(
                execution_id=(
                    plan.id
                ),
                workflow_id=(
                    plan.workflow_id
                ),
                triggered_by_id=(
                    plan.triggered_by_id
                ),
                status=(
                    ResultStatus.SUCCESS
                ),
                started_at=(
                    plan.started_at
                ),
                completed_at=(
                    datetime.now(UTC)
                ),
                correlation_id=(
                    plan.correlation_id
                ),
                metadata=(
                    plan.metadata
                ),
            )
        )

        try:
            while True:
                ready_steps = (
                    plan.ready_steps()
                )

                if not ready_steps:
                    break

                await asyncio.gather(
                    *[
                        self._run_step(
                            plan,
                            step,
                            result,
                        )
                        for step in (
                            ready_steps
                        )
                    ]
                )

                if (
                    plan.failed_steps
                    > 0
                ):
                    plan.fail()

                    result.status = (
                        ResultStatus.FAILED
                    )

                    break

            if (
                plan.status
                != ExecutionStatus.FAILED
            ):
                plan.complete()

                result.status = (
                    ResultStatus.SUCCESS
                )

            result.completed_at = (
                datetime.now(UTC)
            )

            result.merge_outputs()

            logger.info(
                "Async execution completed",
                extra={
                    "execution_id": (
                        plan.id
                    ),
                    "status": (
                        result.status.value
                    ),
                },
            )

            return result

        except Exception as error:
            logger.exception(
                "Async execution failure",
                exc_info=error,
            )

            plan.fail()

            result.status = (
                ResultStatus.FAILED
            )

            result.error = str(
                error
            )

            result.completed_at = (
                datetime.now(UTC)
            )

            return result

    """
    =====================================================
    Step Execution
    =====================================================
    """

    async def _run_step(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
        result: ExecutionResult,
    ) -> None:
        """
        Execute individual step.
        """

        async with self._semaphore:
            logger.info(
                "Running async step",
                extra={
                    "step_id": (
                        step.id
                    ),
                    "handler": (
                        step.handler
                    ),
                },
            )

            if not self.has_handler(
                step.handler
            ):
                step.mark_failed(
                    (
                        "Unknown handler: "
                        f"{step.handler}"
                    )
                )

                return

            handler = (
                self._handlers[
                    step.handler
                ].handler
            )

            step.mark_running()

            try:
                outputs = (
                    await asyncio.wait_for(
                        handler(
                            step,
                            {
                                "execution_id": (
                                    plan.id
                                ),
                                "workflow_id": (
                                    plan.workflow_id
                                ),
                                "context": (
                                    plan.context
                                ),
                                "outputs": (
                                    plan.outputs
                                ),
                            },
                        ),
                        timeout=(
                            step.timeout_ms
                            / 1000
                        ),
                    )
                )

                step.mark_completed(
                    outputs
                )

                result.add_step_result(
                    self._success_result(
                        step
                    )
                )

            except Exception as error:
                logger.exception(
                    "Step execution failed",
                    exc_info=error,
                    extra={
                        "step_id": (
                            step.id
                        )
                    },
                )

                if step.can_retry:
                    step.mark_retrying(
                        str(error)
                    )

                    await asyncio.sleep(
                        step.retry_delay_ms
                        / 1000
                    )

                    await self._run_step(
                        plan,
                        step,
                        result,
                    )

                    return

                step.mark_failed(
                    str(error)
                )

                result.add_step_result(
                    self._failure_result(
                        step,
                        str(error),
                    )
                )

    """
    =====================================================
    Result Builders
    =====================================================
    """

    def _success_result(
        self,
        step: ExecutionStep,
    ) -> StepExecutionResult:
        """
        Build successful step result.
        """

        return (
            StepExecutionResult(
                step_id=(
                    step.id
                ),
                step_name=(
                    step.name
                ),
                step_type=(
                    step.step_type
                ),
                status=(
                    ResultStatus.SUCCESS
                ),
                started_at=(
                    step.started_at
                ),
                completed_at=(
                    step.completed_at
                ),
                duration_ms=(
                    self._duration_ms(
                        step
                    )
                ),
                attempts=(
                    step.attempts
                ),
                outputs=(
                    step.outputs
                ),
            )
        )

    def _failure_result(
        self,
        step: ExecutionStep,
        error: str,
    ) -> StepExecutionResult:
        """
        Build failed step result.
        """

        return (
            StepExecutionResult(
                step_id=(
                    step.id
                ),
                step_name=(
                    step.name
                ),
                step_type=(
                    step.step_type
                ),
                status=(
                    ResultStatus.FAILED
                ),
                started_at=(
                    step.started_at
                ),
                completed_at=(
                    step.completed_at
                ),
                duration_ms=(
                    self._duration_ms(
                        step
                    )
                ),
                attempts=(
                    step.attempts
                ),
                outputs=(
                    step.outputs
                ),
                error=error,
            )
        )

    """
    =====================================================
    Utilities
    =====================================================
    """

    def _duration_ms(
        self,
        step: ExecutionStep,
    ) -> int:
        """
        Compute step duration.
        """

        if not (
            step.started_at
            and step.completed_at
        ):
            return 0

        return int(
            (
                step.completed_at
                - step.started_at
            ).total_seconds()
            * 1000
        )


"""
=========================================================
Default Async Handlers
=========================================================
"""


async def noop_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    No-op async handler.
    """

    await asyncio.sleep(
        0.01
    )

    return {
        "status": "ok",
        "step_id": step.id,
    }


async def fetch_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Simulated fetch handler.
    """

    await asyncio.sleep(
        0.05
    )

    resource = (
        step.inputs.get(
            "resource",
            "unknown",
        )
    )

    return {
        "resource": resource,
        "fetched": True,
    }


async def compute_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Simulated compute handler.
    """

    await asyncio.sleep(
        0.1
    )

    payload = (
        step.inputs.get(
            "payload",
            {},
        )
    )

    return {
        "computed": True,
        "payload": payload,
        "timestamp": (
            datetime.now(
                UTC
            ).isoformat()
        ),
    }


"""
=========================================================
Factory
=========================================================
"""


def create_async_executor(
) -> AsyncExecutor:
    """
    Build async executor.
    """

    executor = AsyncExecutor()

    executor.register(
        "noop",
        noop_handler,
    )

    executor.register(
        "fetch",
        fetch_handler,
    )

    executor.register(
        "compute",
        compute_handler,
    )

    return executor