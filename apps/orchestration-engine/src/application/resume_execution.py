"""
=========================================================
Resume Execution Use Case
=========================================================
"""

from __future__ import annotations

import logging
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
    StepExecutionStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ExecutionResult,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ResultStatus,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Command
=========================================================
"""


@dataclass(slots=True)
class ResumeExecutionCommand:
    """
    Resume execution request.
    """

    execution_id: str

    resumed_by_id: str

    reason: str | None = None

    metadata: dict[
        str,
        Any,
    ] | None = None


"""
=========================================================
Response
=========================================================
"""


@dataclass(slots=True)
class ResumeExecutionResult:
    """
    Resume execution response.
    """

    execution_id: str

    workflow_id: str

    status: str

    resumed_at: datetime

    resumed_steps: int

    correlation_id: (
        str | None
    ) = None


"""
=========================================================
Repository Contract
=========================================================
"""


class ExecutionRepositoryProtocol:
    """
    Repository abstraction.
    """

    async def get_execution_plan(
        self,
        execution_id: str,
    ) -> ExecutionPlan | None:
        raise NotImplementedError

    async def save_execution_plan(
        self,
        plan: ExecutionPlan,
    ) -> None:
        raise NotImplementedError

    async def save_execution_result(
        self,
        result: ExecutionResult,
    ) -> None:
        raise NotImplementedError


"""
=========================================================
Runtime Contract
=========================================================
"""


class ExecutionRuntimeProtocol:
    """
    Runtime abstraction.
    """

    async def schedule_execution(
        self,
        plan: ExecutionPlan,
    ) -> None:
        raise NotImplementedError


"""
=========================================================
Handler
=========================================================
"""


class ResumeExecutionHandler:
    """
    Resume paused or retryable execution.
    """

    def __init__(
        self,
        repository: (
            ExecutionRepositoryProtocol
        ),
        runtime: (
            ExecutionRuntimeProtocol
        ),
    ) -> None:
        self._repository = (
            repository
        )

        self._runtime = runtime

    """
    =====================================================
    Execute
    =====================================================
    """

    async def execute(
        self,
        command: (
            ResumeExecutionCommand
        ),
    ) -> (
        ResumeExecutionResult
    ):
        """
        Resume workflow execution.
        """

        logger.info(
            "Resuming execution",
            extra={
                "execution_id": (
                    command.execution_id
                ),
                "resumed_by_id": (
                    command.resumed_by_id
                ),
            },
        )

        plan = (
            await self._repository.get_execution_plan(
                command.execution_id
            )
        )

        if not plan:
            raise ValueError(
                "Execution plan not found"
            )

        if (
            plan.status
            not in {
                ExecutionStatus.PAUSED,
                ExecutionStatus.FAILED,
                ExecutionStatus.RETRYING,
            }
        ):
            raise ValueError(
                "Execution cannot be resumed"
            )

        resumed_steps = (
            self._prepare_steps(
                plan
            )
        )

        if resumed_steps == 0:
            raise ValueError(
                "No resumable steps found"
            )

        plan.status = (
            ExecutionStatus.RUNNING
        )

        plan.metadata[
            "resumed_by_id"
        ] = (
            command.resumed_by_id
        )

        plan.metadata[
            "resumed_at"
        ] = (
            datetime.now(
                UTC
            ).isoformat()
        )

        if command.reason:
            plan.metadata[
                "resume_reason"
            ] = command.reason

        if command.metadata:
            plan.metadata.update(
                command.metadata
            )

        await self._repository.save_execution_plan(
            plan
        )

        await self._runtime.schedule_execution(
            plan
        )

        logger.info(
            "Execution resumed",
            extra={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
                "resumed_steps": (
                    resumed_steps
                ),
            },
        )

        return ResumeExecutionResult(
            execution_id=plan.id,
            workflow_id=(
                plan.workflow_id
            ),
            status=(
                plan.status.value
            ),
            resumed_at=(
                datetime.now(UTC)
            ),
            resumed_steps=(
                resumed_steps
            ),
            correlation_id=(
                plan.correlation_id
            ),
        )

    """
    =====================================================
    Step Recovery
    =====================================================
    """

    def _prepare_steps(
        self,
        plan: ExecutionPlan,
    ) -> int:
        """
        Reset resumable steps.
        """

        resumed = 0

        completed_steps = {
            step.id
            for step in plan.steps
            if (
                step.status
                == StepExecutionStatus.COMPLETED
            )
        }

        for step in plan.steps:
            if (
                step.status
                == StepExecutionStatus.RUNNING
            ):
                step.status = (
                    StepExecutionStatus.READY
                )

                step.error = None

                resumed += 1

                continue

            if (
                step.status
                == StepExecutionStatus.RETRYING
            ):
                step.status = (
                    StepExecutionStatus.READY
                )

                resumed += 1

                continue

            if (
                step.status
                == StepExecutionStatus.FAILED
            ):
                if not step.can_retry:
                    logger.warning(
                        "Retry limit exceeded",
                        extra={
                            "step_id": (
                                step.id
                            ),
                            "attempts": (
                                step.attempts
                            ),
                        },
                    )

                    continue

                dependencies_ready = all(
                    dependency
                    in completed_steps
                    for dependency in (
                        step.depends_on
                    )
                )

                if not (
                    dependencies_ready
                ):
                    continue

                step.status = (
                    StepExecutionStatus.READY
                )

                step.error = None

                resumed += 1

        return resumed


"""
=========================================================
Factory
=========================================================
"""


def build_execution_result(
    plan: ExecutionPlan,
) -> ExecutionResult:
    """
    Build execution result snapshot.
    """

    result_status = (
        ResultStatus.SUCCESS
    )

    if (
        plan.status
        == ExecutionStatus.FAILED
    ):
        result_status = (
            ResultStatus.FAILED
        )

    elif (
        plan.status
        == ExecutionStatus.CANCELLED
    ):
        result_status = (
            ResultStatus.CANCELLED
        )

    return ExecutionResult(
        execution_id=plan.id,
        workflow_id=(
            plan.workflow_id
        ),
        triggered_by_id=(
            plan.triggered_by_id
        ),
        status=result_status,
        started_at=(
            plan.started_at
            or datetime.now(UTC)
        ),
        completed_at=(
            plan.completed_at
            or datetime.now(UTC)
        ),
        correlation_id=(
            plan.correlation_id
        ),
        outputs=plan.outputs,
        metadata=plan.metadata,
    )