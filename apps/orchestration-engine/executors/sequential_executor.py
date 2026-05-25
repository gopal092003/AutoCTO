"""
=========================================================
Sequential Workflow Executor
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
    ExecutionStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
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
Sequential Handler
=========================================================
"""

SequentialHandler = Callable[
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
Registered Handler
=========================================================
"""


@dataclass(slots=True)
class RegisteredSequentialHandler:
    """
    Registered sequential handler.
    """

    name: str

    handler: SequentialHandler

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Sequential Executor
=========================================================
"""


class SequentialExecutor:
    """
    Deterministic sequential workflow executor.
    """

    def __init__(
        self,
    ) -> None:
        self._handlers: dict[
            str,
            RegisteredSequentialHandler,
        ] = {}

    """
    =====================================================
    Handler Registry
    =====================================================
    """

    def register(
        self,
        name: str,
        handler: SequentialHandler,
        *,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Register execution handler.
        """

        self._handlers[name] = (
            RegisteredSequentialHandler(
                name=name,
                handler=handler,
                metadata=(
                    metadata or {}
                ),
            )
        )

        logger.info(
            "Registered sequential handler",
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
        Execute workflow sequentially.
        """

        logger.info(
            "Starting sequential execution",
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

        execution_order = (
            plan.topological_order()
        )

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
            for step_id in (
                execution_order
            ):
                step = (
                    plan.get_step(
                        step_id
                    )
                )

                if not (
                    step.enabled
                ):
                    step.mark_skipped()

                    logger.info(
                        "Skipping disabled step",
                        extra={
                            "step_id": (
                                step.id
                            )
                        },
                    )

                    continue

                success = (
                    await self._run_step(
                        plan,
                        step,
                        result,
                    )
                )

                if not success:
                    logger.error(
                        "Sequential execution halted",
                        extra={
                            "step_id": (
                                step.id
                            )
                        },
                    )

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
                "Sequential execution completed",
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
                "Sequential execution failed",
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
    ) -> bool:
        """
        Execute workflow step.
        """

        logger.info(
            "Executing sequential step",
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
            error = (
                "Unknown handler: "
                f"{step.handler}"
            )

            step.mark_failed(
                error
            )

            result.add_step_result(
                self._failure_result(
                    step,
                    error,
                )
            )

            return False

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

            return True

        except Exception as error:
            logger.exception(
                "Sequential step failed",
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

                logger.warning(
                    "Retrying sequential step",
                    extra={
                        "step_id": (
                            step.id
                        ),
                        "attempt": (
                            step.attempts
                        ),
                    },
                )

                await asyncio.sleep(
                    step.retry_delay_ms
                    / 1000
                )

                return (
                    await self._run_step(
                        plan,
                        step,
                        result,
                    )
                )

            step.mark_failed(
                str(error)
            )

            result.add_step_result(
                self._failure_result(
                    step,
                    str(error),
                )
            )

            return False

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
        Build successful result.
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
        Build failure result.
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
Default Sequential Handlers
=========================================================
"""


async def initialize_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Initialization step.
    """

    await asyncio.sleep(
        0.02
    )

    return {
        "initialized": True,
        "execution_id": (
            context[
                "execution_id"
            ]
        ),
    }


async def validate_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Validation step.
    """

    await asyncio.sleep(
        0.03
    )

    payload = (
        step.inputs.get(
            "payload",
            {},
        )
    )

    return {
        "validated": True,
        "payload": payload,
    }


async def finalize_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Finalization step.
    """

    await asyncio.sleep(
        0.01
    )

    return {
        "finalized": True,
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


def create_sequential_executor(
) -> SequentialExecutor:
    """
    Build sequential executor.
    """

    executor = (
        SequentialExecutor()
    )

    executor.register(
        "initialize",
        initialize_handler,
    )

    executor.register(
        "validate",
        validate_handler,
    )

    executor.register(
        "finalize",
        finalize_handler,
    )

    return executor