"""
=========================================================
Execution Resume Strategies
=========================================================
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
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


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Resume Mode
=========================================================
"""


class ResumeMode(
    str,
    Enum,
):
    """
    Resume strategy mode.
    """

    SAFE = "SAFE"

    FORCE = "FORCE"

    PARTIAL = "PARTIAL"

    CLEAN = "CLEAN"

    STEP_ONLY = "STEP_ONLY"


"""
=========================================================
Resume Decision
=========================================================
"""


@dataclass(slots=True)
class ResumeDecision:
    """
    Resume execution decision.
    """

    execution_id: str

    mode: ResumeMode

    resumable: bool

    reason: str

    steps_to_resume: list[
        str
    ]

    steps_to_reset: list[
        str
    ]

    warnings: list[
        str
    ]

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Resume Result
=========================================================
"""


@dataclass(slots=True)
class ResumeResult:
    """
    Resume operation result.
    """

    execution_id: str

    resumed: bool

    resumed_steps: int

    reset_steps: int

    skipped_steps: int

    started_at: datetime

    completed_at: datetime

    errors: list[
        str
    ]

    warnings: list[
        str
    ]


"""
=========================================================
Resume Strategy Engine
=========================================================
"""


class ResumeStrategyEngine:
    """
    Workflow resume decision engine.
    """

    TERMINAL_STATUSES = {
        ExecutionStatus.COMPLETED,
        ExecutionStatus.CANCELLED,
    }

    TERMINAL_STEP_STATUSES = {
        StepExecutionStatus.COMPLETED,
        StepExecutionStatus.SKIPPED,
    }

    def __init__(
        self,
    ) -> None:
        self._history: list[
            ResumeResult
        ] = []

    """
    =====================================================
    Resume Planning
    =====================================================
    """

    def plan_resume(
        self,
        plan: ExecutionPlan,
        *,
        mode: ResumeMode = (
            ResumeMode.SAFE
        ),
    ) -> ResumeDecision:
        """
        Build execution resume strategy.
        """

        logger.info(
            "Planning execution resume",
            extra={
                "execution_id": (
                    plan.id
                ),
                "mode": (
                    mode.value
                ),
            },
        )

        warnings: list[
            str
        ] = []

        if (
            plan.status
            in self.TERMINAL_STATUSES
            and mode
            != ResumeMode.FORCE
        ):
            return ResumeDecision(
                execution_id=(
                    plan.id
                ),
                mode=mode,
                resumable=False,
                reason=(
                    "Execution already "
                    "terminated"
                ),
                steps_to_resume=[],
                steps_to_reset=[],
                warnings=[],
                metadata={},
            )

        resumable_steps: list[
            str
        ] = []

        reset_steps: list[
            str
        ] = []

        for step in (
            plan.steps
        ):
            match mode:
                case ResumeMode.SAFE:
                    self._safe_strategy(
                        step,
                        resumable_steps,
                        reset_steps,
                    )

                case ResumeMode.FORCE:
                    self._force_strategy(
                        step,
                        resumable_steps,
                        reset_steps,
                    )

                case ResumeMode.PARTIAL:
                    self._partial_strategy(
                        step,
                        resumable_steps,
                        reset_steps,
                    )

                case ResumeMode.CLEAN:
                    self._clean_strategy(
                        step,
                        resumable_steps,
                        reset_steps,
                    )

                case ResumeMode.STEP_ONLY:
                    self._step_only_strategy(
                        step,
                        resumable_steps,
                        reset_steps,
                    )

        if not resumable_steps:
            warnings.append(
                (
                    "No resumable steps "
                    "identified"
                )
            )

        return ResumeDecision(
            execution_id=(
                plan.id
            ),
            mode=mode,
            resumable=(
                len(
                    resumable_steps
                )
                > 0
            ),
            reason=(
                "Resume strategy prepared"
            ),
            steps_to_resume=(
                resumable_steps
            ),
            steps_to_reset=(
                reset_steps
            ),
            warnings=warnings,
            metadata={
                "plan_status": (
                    plan.status.value
                ),
                "total_steps": (
                    len(plan.steps)
                ),
            },
        )

    """
    =====================================================
    Strategy Policies
    =====================================================
    """

    def _safe_strategy(
        self,
        step: ExecutionStep,
        resumable: list[str],
        reset: list[str],
    ) -> None:
        """
        Conservative recovery strategy.
        """

        if (
            step.status
            == StepExecutionStatus.COMPLETED
        ):
            return

        if (
            step.status
            in {
                StepExecutionStatus.RUNNING,
                StepExecutionStatus.RETRYING,
            }
        ):
            reset.append(
                step.id
            )

        elif (
            step.status
            in {
                StepExecutionStatus.READY,
                StepExecutionStatus.PENDING,
                StepExecutionStatus.FAILED,
            }
        ):
            resumable.append(
                step.id
            )

    def _force_strategy(
        self,
        step: ExecutionStep,
        resumable: list[str],
        reset: list[str],
    ) -> None:
        """
        Force full workflow replay.
        """

        if (
            step.status
            not in {
                StepExecutionStatus.SKIPPED
            }
        ):
            reset.append(
                step.id
            )

            resumable.append(
                step.id
            )

    def _partial_strategy(
        self,
        step: ExecutionStep,
        resumable: list[str],
        reset: list[str],
    ) -> None:
        """
        Resume only failed segments.
        """

        if (
            step.status
            == StepExecutionStatus.FAILED
        ):
            reset.append(
                step.id
            )

            resumable.append(
                step.id
            )

        elif (
            step.status
            in {
                StepExecutionStatus.READY,
                StepExecutionStatus.PENDING,
            }
        ):
            resumable.append(
                step.id
            )

    def _clean_strategy(
        self,
        step: ExecutionStep,
        resumable: list[str],
        reset: list[str],
    ) -> None:
        """
        Reset entire workflow state.
        """

        reset.append(
            step.id
        )

        resumable.append(
            step.id
        )

    def _step_only_strategy(
        self,
        step: ExecutionStep,
        resumable: list[str],
        reset: list[str],
    ) -> None:
        """
        Resume interrupted steps only.
        """

        if (
            step.status
            in {
                StepExecutionStatus.RUNNING,
                StepExecutionStatus.RETRYING,
            }
        ):
            reset.append(
                step.id
            )

            resumable.append(
                step.id
            )

    """
    =====================================================
    Resume Execution
    =====================================================
    """

    async def apply_resume(
        self,
        plan: ExecutionPlan,
        decision: ResumeDecision,
    ) -> ResumeResult:
        """
        Apply resume strategy.
        """

        started_at = (
            datetime.now(UTC)
        )

        logger.warning(
            "Applying resume strategy",
            extra={
                "execution_id": (
                    plan.id
                ),
                "mode": (
                    decision.mode.value
                ),
            },
        )

        errors: list[
            str
        ] = []

        warnings = list(
            decision.warnings
        )

        resumed_steps = 0

        reset_steps = 0

        skipped_steps = 0

        try:
            if not (
                decision.resumable
            ):
                warnings.append(
                    (
                        "Execution marked "
                        "as non-resumable"
                    )
                )

                return ResumeResult(
                    execution_id=(
                        plan.id
                    ),
                    resumed=False,
                    resumed_steps=0,
                    reset_steps=0,
                    skipped_steps=len(
                        plan.steps
                    ),
                    started_at=(
                        started_at
                    ),
                    completed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    errors=[],
                    warnings=warnings,
                )

            for step in (
                plan.steps
            ):
                if (
                    step.id
                    in decision.steps_to_reset
                ):
                    self._reset_step(
                        step
                    )

                    reset_steps += 1

                if (
                    step.id
                    in decision.steps_to_resume
                ):
                    self._resume_step(
                        step
                    )

                    resumed_steps += 1

                else:
                    skipped_steps += 1

            if (
                plan.status
                in {
                    ExecutionStatus.FAILED,
                    ExecutionStatus.RETRYING,
                    ExecutionStatus.PAUSED,
                }
            ):
                plan.status = (
                    ExecutionStatus.RUNNING
                )

            plan.metadata[
                "resumed_at"
            ] = (
                datetime.now(
                    UTC
                ).isoformat()
            )

            plan.metadata[
                "resume_mode"
            ] = (
                decision.mode.value
            )

            result = ResumeResult(
                execution_id=(
                    plan.id
                ),
                resumed=True,
                resumed_steps=(
                    resumed_steps
                ),
                reset_steps=(
                    reset_steps
                ),
                skipped_steps=(
                    skipped_steps
                ),
                started_at=(
                    started_at
                ),
                completed_at=(
                    datetime.now(
                        UTC
                    )
                ),
                errors=errors,
                warnings=warnings,
            )

            self._history.append(
                result
            )

            logger.info(
                "Execution resume completed",
                extra={
                    "execution_id": (
                        plan.id
                    ),
                    "resumed_steps": (
                        resumed_steps
                    ),
                },
            )

            return result

        except Exception as error:
            logger.exception(
                "Resume application failed",
                exc_info=error,
            )

            errors.append(
                str(error)
            )

            result = ResumeResult(
                execution_id=(
                    plan.id
                ),
                resumed=False,
                resumed_steps=(
                    resumed_steps
                ),
                reset_steps=(
                    reset_steps
                ),
                skipped_steps=(
                    skipped_steps
                ),
                started_at=(
                    started_at
                ),
                completed_at=(
                    datetime.now(
                        UTC
                    )
                ),
                errors=errors,
                warnings=warnings,
            )

            self._history.append(
                result
            )

            return result

    """
    =====================================================
    Step Recovery
    =====================================================
    """

    def _reset_step(
        self,
        step: ExecutionStep,
    ) -> None:
        """
        Reset step runtime state.
        """

        logger.debug(
            "Resetting execution step",
            extra={
                "step_id": (
                    step.id
                )
            },
        )

        step.status = (
            StepExecutionStatus.PENDING
        )

        step.started_at = None

        step.completed_at = None

        step.error = None

        step.outputs = {}

        if step.attempts > 0:
            step.attempts = 0

    def _resume_step(
        self,
        step: ExecutionStep,
    ) -> None:
        """
        Prepare step for execution.
        """

        logger.debug(
            "Preparing execution step for resume",
            extra={
                "step_id": (
                    step.id
                )
            },
        )

        if (
            step.status
            == StepExecutionStatus.PENDING
        ):
            step.status = (
                StepExecutionStatus.READY
            )

        elif (
            step.status
            == StepExecutionStatus.FAILED
        ):
            step.status = (
                StepExecutionStatus.RETRYING
            )

        elif (
            step.status
            == StepExecutionStatus.RETRYING
        ):
            step.status = (
                StepExecutionStatus.READY
            )

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate_dependencies(
        self,
        plan: ExecutionPlan,
        decision: ResumeDecision,
    ) -> bool:
        """
        Validate dependency graph.
        """

        resumable = set(
            decision.steps_to_resume
        )

        completed = {
            step.id
            for step in (
                plan.steps
            )
            if (
                step.status
                == StepExecutionStatus.COMPLETED
            )
        }

        for step in (
            plan.steps
        ):
            if (
                step.id
                not in resumable
            ):
                continue

            unresolved = [
                dependency
                for dependency in (
                    step.depends_on
                )
                if (
                    dependency
                    not in completed
                    and dependency
                    not in resumable
                )
            ]

            if unresolved:
                logger.warning(
                    "Resume dependency validation failed",
                    extra={
                        "step_id": (
                            step.id
                        ),
                        "unresolved": (
                            unresolved
                        ),
                    },
                )

                return False

        return True

    """
    =====================================================
    History
    =====================================================
    """

    @property
    def history(
        self,
    ) -> list[
        ResumeResult
    ]:
        """
        Retrieve resume history.
        """

        return list(
            self._history
        )

    def clear_history(
        self,
    ) -> None:
        """
        Clear resume history.
        """

        self._history.clear()

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build strategy diagnostics.
        """

        return {
            "resume_operations": (
                len(
                    self._history
                )
            ),
            "successful_resumes": (
                len(
                    [
                        item
                        for item in (
                            self._history
                        )
                        if item.resumed
                    ]
                )
            ),
            "failed_resumes": (
                len(
                    [
                        item
                        for item in (
                            self._history
                        )
                        if not item.resumed
                    ]
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_resume_strategy_engine(
) -> ResumeStrategyEngine:
    """
    Build resume strategy engine.
    """

    return (
        ResumeStrategyEngine()
    )