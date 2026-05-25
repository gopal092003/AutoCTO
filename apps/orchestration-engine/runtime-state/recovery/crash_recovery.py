"""
=========================================================
Crash Recovery Manager
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

from autocto_orchestration_engine.runtime_state.checkpointing.checkpoint_manager import (
    CheckpointManager,
)
from autocto_orchestration_engine.runtime_state.replay.event_replayer import (
    EventReplayer,
)
from autocto_orchestration_engine.runtime_state.replay.replay_context import (
    ReplayContext,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    StepExecutionStatus,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Recovery Status
=========================================================
"""


class RecoveryStatus(
    str,
    Enum,
):
    """
    Recovery lifecycle state.
    """

    PENDING = "PENDING"

    RUNNING = "RUNNING"

    RECOVERED = "RECOVERED"

    FAILED = "FAILED"

    PARTIAL = "PARTIAL"

    SKIPPED = "SKIPPED"


"""
=========================================================
Recovery Strategy
=========================================================
"""


class RecoveryStrategy(
    str,
    Enum,
):
    """
    Recovery execution strategy.
    """

    CHECKPOINT_ONLY = (
        "CHECKPOINT_ONLY"
    )

    EVENT_REPLAY = (
        "EVENT_REPLAY"
    )

    HYBRID = "HYBRID"

    CLEAN_RESTART = (
        "CLEAN_RESTART"
    )


"""
=========================================================
Recovery Report
=========================================================
"""


@dataclass(slots=True)
class RecoveryReport:
    """
    Crash recovery result.
    """

    execution_id: str

    strategy: RecoveryStrategy

    status: RecoveryStatus

    started_at: datetime

    completed_at: datetime

    recovered_plan: (
        ExecutionPlan | None
    )

    recovered_steps: int

    failed_steps: int

    replayed_events: int

    errors: list[str]

    warnings: list[str]

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Crash Recovery Manager
=========================================================
"""


class CrashRecoveryManager:
    """
    Workflow crash recovery coordinator.
    """

    def __init__(
        self,
        *,
        checkpoint_manager: (
            CheckpointManager
            | None
        ) = None,
        event_replayer: (
            EventReplayer
            | None
        ) = None,
    ) -> None:
        self._checkpoint_manager = (
            checkpoint_manager
            or CheckpointManager()
        )

        self._event_replayer = (
            event_replayer
            or EventReplayer()
        )

    """
    =====================================================
    Recovery Entry Point
    =====================================================
    """

    async def recover(
        self,
        execution_id: str,
        *,
        strategy: (
            RecoveryStrategy
        ) = (
            RecoveryStrategy.HYBRID
        ),
    ) -> RecoveryReport:
        """
        Recover crashed execution.
        """

        started_at = (
            datetime.now(UTC)
        )

        logger.warning(
            "Starting crash recovery",
            extra={
                "execution_id": (
                    execution_id
                ),
                "strategy": (
                    strategy.value
                ),
            },
        )

        errors: list[str] = []

        warnings: list[str] = []

        recovered_plan: (
            ExecutionPlan | None
        ) = None

        replayed_events = 0

        try:
            if (
                strategy
                == RecoveryStrategy.CHECKPOINT_ONLY
            ):
                recovered_plan = (
                    await self._recover_from_checkpoint(
                        execution_id
                    )
                )

            elif (
                strategy
                == RecoveryStrategy.EVENT_REPLAY
            ):
                recovered_plan = (
                    await self._recover_from_events(
                        execution_id
                    )
                )

            elif (
                strategy
                == RecoveryStrategy.HYBRID
            ):
                recovered_plan = (
                    await self._recover_hybrid(
                        execution_id,
                        warnings,
                    )
                )

            elif (
                strategy
                == RecoveryStrategy.CLEAN_RESTART
            ):
                warnings.append(
                    (
                        "Clean restart selected. "
                        "State restoration skipped."
                    )
                )

            if not recovered_plan:
                return RecoveryReport(
                    execution_id=(
                        execution_id
                    ),
                    strategy=strategy,
                    status=(
                        RecoveryStatus.FAILED
                    ),
                    started_at=(
                        started_at
                    ),
                    completed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    recovered_plan=None,
                    recovered_steps=0,
                    failed_steps=0,
                    replayed_events=0,
                    errors=[
                        (
                            "Unable to recover "
                            "execution state"
                        )
                    ],
                    warnings=warnings,
                    metadata={},
                )

            replayed_events = len(
                self._event_replayer.events()
            )

            await self._normalize_execution(
                recovered_plan
            )

            recovered_steps = len(
                [
                    step
                    for step in (
                        recovered_plan.steps
                    )
                    if (
                        step.status
                        == StepExecutionStatus.COMPLETED
                    )
                ]
            )

            failed_steps = len(
                [
                    step
                    for step in (
                        recovered_plan.steps
                    )
                    if (
                        step.status
                        == StepExecutionStatus.FAILED
                    )
                ]
            )

            status = (
                RecoveryStatus.RECOVERED
            )

            if failed_steps > 0:
                status = (
                    RecoveryStatus.PARTIAL
                )

            logger.info(
                "Crash recovery completed",
                extra={
                    "execution_id": (
                        execution_id
                    ),
                    "status": (
                        status.value
                    ),
                },
            )

            return RecoveryReport(
                execution_id=(
                    execution_id
                ),
                strategy=strategy,
                status=status,
                started_at=(
                    started_at
                ),
                completed_at=(
                    datetime.now(
                        UTC
                    )
                ),
                recovered_plan=(
                    recovered_plan
                ),
                recovered_steps=(
                    recovered_steps
                ),
                failed_steps=(
                    failed_steps
                ),
                replayed_events=(
                    replayed_events
                ),
                errors=errors,
                warnings=warnings,
                metadata={
                    "workflow_id": (
                        recovered_plan.workflow_id
                    ),
                    "execution_status": (
                        recovered_plan.status.value
                    ),
                },
            )

        except Exception as error:
            logger.exception(
                "Crash recovery failed",
                exc_info=error,
            )

            errors.append(
                str(error)
            )

            return RecoveryReport(
                execution_id=(
                    execution_id
                ),
                strategy=strategy,
                status=(
                    RecoveryStatus.FAILED
                ),
                started_at=(
                    started_at
                ),
                completed_at=(
                    datetime.now(
                        UTC
                    )
                ),
                recovered_plan=None,
                recovered_steps=0,
                failed_steps=0,
                replayed_events=0,
                errors=errors,
                warnings=warnings,
                metadata={},
            )

    """
    =====================================================
    Recovery Strategies
    =====================================================
    """

    async def _recover_from_checkpoint(
        self,
        execution_id: str,
    ) -> (
        ExecutionPlan | None
    ):
        """
        Recover using latest checkpoint.
        """

        logger.info(
            "Recovering from checkpoint",
            extra={
                "execution_id": (
                    execution_id
                )
            },
        )

        return (
            await self._checkpoint_manager.recover_latest(
                execution_id
            )
        )

    async def _recover_from_events(
        self,
        execution_id: str,
    ) -> (
        ExecutionPlan | None
    ):
        """
        Recover using event replay.
        """

        logger.info(
            "Recovering from event replay",
            extra={
                "execution_id": (
                    execution_id
                )
            },
        )

        checkpoint = (
            await self._checkpoint_manager.recover_latest(
                execution_id
            )
        )

        if not checkpoint:
            return None

        result = (
            await self._event_replayer.replay(
                checkpoint
            )
        )

        if not (
            result.recovered
        ):
            logger.warning(
                "Replay recovery completed with errors",
                extra={
                    "execution_id": (
                        execution_id
                    ),
                    "failed_events": (
                        result.failed_events
                    ),
                },
            )

        return checkpoint

    async def _recover_hybrid(
        self,
        execution_id: str,
        warnings: list[str],
    ) -> (
        ExecutionPlan | None
    ):
        """
        Hybrid recovery strategy.
        """

        checkpoint = (
            await self._recover_from_checkpoint(
                execution_id
            )
        )

        if not checkpoint:
            warnings.append(
                (
                    "Checkpoint unavailable. "
                    "Attempting replay-only recovery."
                )
            )

            return (
                await self._recover_from_events(
                    execution_id
                )
            )

        replay_result = (
            await self._event_replayer.replay(
                checkpoint
            )
        )

        if (
            replay_result.failed_events
            > 0
        ):
            warnings.append(
                (
                    "Replay completed with "
                    f"{replay_result.failed_events} "
                    "failed events."
                )
            )

        return checkpoint

    """
    =====================================================
    Execution Normalization
    =====================================================
    """

    async def _normalize_execution(
        self,
        plan: ExecutionPlan,
    ) -> None:
        """
        Normalize execution after recovery.
        """

        logger.info(
            "Normalizing recovered execution",
            extra={
                "execution_id": (
                    plan.id
                )
            },
        )

        if (
            plan.status
            == ExecutionStatus.RUNNING
        ):
            plan.status = (
                ExecutionStatus.RETRYING
            )

        for step in (
            plan.steps
        ):
            if (
                step.status
                == StepExecutionStatus.RUNNING
            ):
                step.status = (
                    StepExecutionStatus.RETRYING
                )

                step.error = (
                    "Recovered from crash"
                )

            elif (
                step.status
                == StepExecutionStatus.READY
            ):
                continue

            elif (
                step.status
                == StepExecutionStatus.PENDING
            ):
                dependencies_complete = all(
                    (
                        dependency_step.status
                        == StepExecutionStatus.COMPLETED
                    )
                    for dependency_step in (
                        self._dependency_steps(
                            plan,
                            step,
                        )
                    )
                )

                if (
                    dependencies_complete
                ):
                    step.status = (
                        StepExecutionStatus.READY
                    )

        plan.metadata[
            "recovered_at"
        ] = (
            datetime.now(
                UTC
            ).isoformat()
        )

    """
    =====================================================
    Dependency Resolution
    =====================================================
    """

    def _dependency_steps(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
    ) -> list[
        ExecutionStep
    ]:
        """
        Resolve dependency steps.
        """

        dependencies: list[
            ExecutionStep
        ] = []

        for dependency_id in (
            step.depends_on
        ):
            for candidate in (
                plan.steps
            ):
                if (
                    candidate.id
                    == dependency_id
                ):
                    dependencies.append(
                        candidate
                    )

        return dependencies

    """
    =====================================================
    Replay Context
    =====================================================
    """

    async def rebuild_context(
        self,
        execution_id: str,
    ) -> ReplayContext:
        """
        Rebuild replay context.
        """

        logger.info(
            "Rebuilding replay context",
            extra={
                "execution_id": (
                    execution_id
                )
            },
        )

        context = ReplayContext(
            execution_id=execution_id
        )

        for event in (
            self._event_replayer.events()
        ):
            if (
                event.execution_id
                == execution_id
            ):
                context.append(
                    event
                )

                context.apply_event(
                    event
                )

        return context

    """
    =====================================================
    Recovery Validation
    =====================================================
    """

    async def validate_recovery(
        self,
        plan: ExecutionPlan,
    ) -> bool:
        """
        Validate recovered execution integrity.
        """

        logger.info(
            "Validating recovered execution",
            extra={
                "execution_id": (
                    plan.id
                )
            },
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
                step.status
                == StepExecutionStatus.COMPLETED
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
                )
            ]

            if unresolved:
                logger.warning(
                    "Recovery validation failed",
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
    Cleanup
    =====================================================
    """

    async def cleanup(
        self,
        execution_id: str,
    ) -> None:
        """
        Cleanup recovery artifacts.
        """

        logger.warning(
            "Cleaning recovery artifacts",
            extra={
                "execution_id": (
                    execution_id
                )
            },
        )

        checkpoints = (
            await self._checkpoint_manager.list_checkpoints(
                execution_id
            )
        )

        for checkpoint in (
            checkpoints
        ):
            await self._checkpoint_manager.delete_checkpoint(
                execution_id,
                checkpoint.checkpoint_id,
            )

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    async def snapshot(
        self,
        execution_id: str,
    ) -> dict[str, Any]:
        """
        Build recovery diagnostics.
        """

        checkpoints = (
            await self._checkpoint_manager.list_checkpoints(
                execution_id
            )
        )

        context = (
            await self.rebuild_context(
                execution_id
            )
        )

        return {
            "execution_id": (
                execution_id
            ),
            "checkpoint_count": (
                len(checkpoints)
            ),
            "event_count": (
                context.event_count
            ),
            "mutation_count": (
                context.mutation_count
            ),
            "latest_checkpoint": (
                checkpoints[-1].checkpoint_id
                if checkpoints
                else None
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_crash_recovery_manager(
) -> CrashRecoveryManager:
    """
    Build crash recovery manager.
    """

    return (
        CrashRecoveryManager()
    )