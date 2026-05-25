"""
=========================================================
Execution Event Replayer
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
Replay Event Type
=========================================================
"""


class ReplayEventType(
    str,
    Enum,
):
    """
    Replayable execution events.
    """

    EXECUTION_CREATED = (
        "EXECUTION_CREATED"
    )

    EXECUTION_STARTED = (
        "EXECUTION_STARTED"
    )

    EXECUTION_COMPLETED = (
        "EXECUTION_COMPLETED"
    )

    EXECUTION_FAILED = (
        "EXECUTION_FAILED"
    )

    EXECUTION_CANCELLED = (
        "EXECUTION_CANCELLED"
    )

    STEP_CREATED = (
        "STEP_CREATED"
    )

    STEP_READY = (
        "STEP_READY"
    )

    STEP_STARTED = (
        "STEP_STARTED"
    )

    STEP_COMPLETED = (
        "STEP_COMPLETED"
    )

    STEP_FAILED = (
        "STEP_FAILED"
    )

    STEP_RETRYING = (
        "STEP_RETRYING"
    )

    STEP_SKIPPED = (
        "STEP_SKIPPED"
    )

    OUTPUT_UPDATED = (
        "OUTPUT_UPDATED"
    )

    CONTEXT_UPDATED = (
        "CONTEXT_UPDATED"
    )


"""
=========================================================
Replay Event
=========================================================
"""


@dataclass(slots=True)
class ReplayEvent:
    """
    Serializable replay event.
    """

    id: str

    event_type: ReplayEventType

    entity_id: str

    execution_id: str

    occurred_at: datetime

    payload: dict[
        str,
        Any,
    ]

    metadata: dict[
        str,
        Any,
    ]

    sequence: int

    correlation_id: (
        str | None
    ) = None


"""
=========================================================
Replay Result
=========================================================
"""


@dataclass(slots=True)
class ReplayResult:
    """
    Event replay result.
    """

    execution_id: str

    applied_events: int

    skipped_events: int

    failed_events: int

    recovered: bool

    started_at: datetime

    completed_at: datetime

    errors: list[str]


"""
=========================================================
Execution Event Replayer
=========================================================
"""


class EventReplayer:
    """
    Deterministic execution replay engine.
    """

    def __init__(
        self,
    ) -> None:
        self._events: list[
            ReplayEvent
        ] = []

    """
    =====================================================
    Event Registry
    =====================================================
    """

    def append(
        self,
        event: ReplayEvent,
    ) -> None:
        """
        Register replay event.
        """

        self._events.append(
            event
        )

        self._events.sort(
            key=lambda item: (
                item.sequence
            )
        )

        logger.debug(
            "Replay event appended",
            extra={
                "event_id": (
                    event.id
                ),
                "event_type": (
                    event.event_type.value
                ),
            },
        )

    def extend(
        self,
        events: list[
            ReplayEvent
        ],
    ) -> None:
        """
        Register multiple replay events.
        """

        for event in events:
            self.append(
                event
            )

    """
    =====================================================
    Replay
    =====================================================
    """

    async def replay(
        self,
        plan: ExecutionPlan,
    ) -> ReplayResult:
        """
        Replay events against plan.
        """

        logger.info(
            "Starting event replay",
            extra={
                "execution_id": (
                    plan.id
                ),
                "events": (
                    len(
                        self._events
                    )
                ),
            },
        )

        started_at = (
            datetime.now(UTC)
        )

        applied = 0

        skipped = 0

        failed = 0

        errors: list[str] = []

        events = sorted(
            self._events,
            key=lambda item: (
                item.sequence
            ),
        )

        for event in events:
            try:
                handled = (
                    await self._apply_event(
                        plan,
                        event,
                    )
                )

                if handled:
                    applied += 1

                else:
                    skipped += 1

            except Exception as error:
                failed += 1

                errors.append(
                    str(error)
                )

                logger.exception(
                    "Replay event failure",
                    exc_info=error,
                    extra={
                        "event_id": (
                            event.id
                        ),
                        "event_type": (
                            event.event_type.value
                        ),
                    },
                )

        completed_at = (
            datetime.now(UTC)
        )

        return ReplayResult(
            execution_id=(
                plan.id
            ),
            applied_events=(
                applied
            ),
            skipped_events=(
                skipped
            ),
            failed_events=(
                failed
            ),
            recovered=(
                failed == 0
            ),
            started_at=(
                started_at
            ),
            completed_at=(
                completed_at
            ),
            errors=errors,
        )

    """
    =====================================================
    Event Application
    =====================================================
    """

    async def _apply_event(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply replay event.
        """

        logger.debug(
            "Applying replay event",
            extra={
                "event_type": (
                    event.event_type.value
                ),
                "entity_id": (
                    event.entity_id
                ),
            },
        )

        match event.event_type:
            case (
                ReplayEventType.EXECUTION_STARTED
            ):
                return (
                    self._apply_execution_started(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.EXECUTION_COMPLETED
            ):
                return (
                    self._apply_execution_completed(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.EXECUTION_FAILED
            ):
                return (
                    self._apply_execution_failed(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.EXECUTION_CANCELLED
            ):
                return (
                    self._apply_execution_cancelled(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.STEP_READY
            ):
                return (
                    self._apply_step_ready(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.STEP_STARTED
            ):
                return (
                    self._apply_step_started(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.STEP_COMPLETED
            ):
                return (
                    self._apply_step_completed(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.STEP_FAILED
            ):
                return (
                    self._apply_step_failed(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.STEP_RETRYING
            ):
                return (
                    self._apply_step_retrying(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.STEP_SKIPPED
            ):
                return (
                    self._apply_step_skipped(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.OUTPUT_UPDATED
            ):
                return (
                    self._apply_output_updated(
                        plan,
                        event,
                    )
                )

            case (
                ReplayEventType.CONTEXT_UPDATED
            ):
                return (
                    self._apply_context_updated(
                        plan,
                        event,
                    )
                )

            case _:
                logger.warning(
                    "Unsupported replay event",
                    extra={
                        "event_type": (
                            event.event_type.value
                        )
                    },
                )

                return False

    """
    =====================================================
    Execution Event Handlers
    =====================================================
    """

    def _apply_execution_started(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply execution started event.
        """

        plan.status = (
            ExecutionStatus.RUNNING
        )

        plan.started_at = (
            event.occurred_at
        )

        return True

    def _apply_execution_completed(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply execution completed event.
        """

        plan.status = (
            ExecutionStatus.COMPLETED
        )

        plan.completed_at = (
            event.occurred_at
        )

        return True

    def _apply_execution_failed(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply execution failed event.
        """

        plan.status = (
            ExecutionStatus.FAILED
        )

        plan.completed_at = (
            event.occurred_at
        )

        plan.metadata[
            "replay_error"
        ] = event.payload.get(
            "error"
        )

        return True

    def _apply_execution_cancelled(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply execution cancelled event.
        """

        plan.status = (
            ExecutionStatus.CANCELLED
        )

        plan.completed_at = (
            event.occurred_at
        )

        return True

    """
    =====================================================
    Step Event Handlers
    =====================================================
    """

    def _apply_step_ready(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply step ready event.
        """

        step = self._resolve_step(
            plan,
            event.entity_id,
        )

        if not step:
            return False

        step.status = (
            StepExecutionStatus.READY
        )

        return True

    def _apply_step_started(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply step started event.
        """

        step = self._resolve_step(
            plan,
            event.entity_id,
        )

        if not step:
            return False

        step.status = (
            StepExecutionStatus.RUNNING
        )

        step.started_at = (
            event.occurred_at
        )

        return True

    def _apply_step_completed(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply step completed event.
        """

        step = self._resolve_step(
            plan,
            event.entity_id,
        )

        if not step:
            return False

        step.status = (
            StepExecutionStatus.COMPLETED
        )

        step.completed_at = (
            event.occurred_at
        )

        step.outputs = (
            event.payload.get(
                "outputs",
                {},
            )
        )

        plan.outputs[
            step.id
        ] = step.outputs

        return True

    def _apply_step_failed(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply step failed event.
        """

        step = self._resolve_step(
            plan,
            event.entity_id,
        )

        if not step:
            return False

        step.status = (
            StepExecutionStatus.FAILED
        )

        step.completed_at = (
            event.occurred_at
        )

        step.error = (
            event.payload.get(
                "error"
            )
        )

        return True

    def _apply_step_retrying(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply retry event.
        """

        step = self._resolve_step(
            plan,
            event.entity_id,
        )

        if not step:
            return False

        step.status = (
            StepExecutionStatus.RETRYING
        )

        step.attempts = (
            event.payload.get(
                "attempts",
                step.attempts,
            )
        )

        return True

    def _apply_step_skipped(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply skipped event.
        """

        step = self._resolve_step(
            plan,
            event.entity_id,
        )

        if not step:
            return False

        step.status = (
            StepExecutionStatus.SKIPPED
        )

        step.completed_at = (
            event.occurred_at
        )

        return True

    """
    =====================================================
    Context / Outputs
    =====================================================
    """

    def _apply_output_updated(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply output update.
        """

        key = event.payload.get(
            "key"
        )

        value = event.payload.get(
            "value"
        )

        if not key:
            return False

        plan.outputs[
            key
        ] = value

        return True

    def _apply_context_updated(
        self,
        plan: ExecutionPlan,
        event: ReplayEvent,
    ) -> bool:
        """
        Apply context update.
        """

        key = event.payload.get(
            "key"
        )

        value = event.payload.get(
            "value"
        )

        if not key:
            return False

        plan.context[
            key
        ] = value

        return True

    """
    =====================================================
    Resolution
    =====================================================
    """

    def _resolve_step(
        self,
        plan: ExecutionPlan,
        step_id: str,
    ) -> (
        ExecutionStep | None
    ):
        """
        Resolve execution step.
        """

        for step in (
            plan.steps
        ):
            if (
                step.id
                == step_id
            ):
                return step

        logger.warning(
            "Replay step missing",
            extra={
                "step_id": step_id
            },
        )

        return None

    """
    =====================================================
    Event Introspection
    =====================================================
    """

    def events(
        self,
    ) -> list[
        ReplayEvent
    ]:
        """
        Retrieve replay events.
        """

        return list(
            self._events
        )

    def clear(
        self,
    ) -> None:
        """
        Clear replay events.
        """

        self._events.clear()

    async def replay_from(
        self,
        plan: ExecutionPlan,
        sequence: int,
    ) -> ReplayResult:
        """
        Replay from sequence number.
        """

        subset = [
            event
            for event in (
                self._events
            )
            if (
                event.sequence
                >= sequence
            )
        ]

        original = (
            self._events
        )

        self._events = subset

        try:
            return await self.replay(
                plan
            )

        finally:
            self._events = (
                original
            )


"""
=========================================================
Factory
=========================================================
"""


def create_event_replayer(
) -> EventReplayer:
    """
    Build event replayer.
    """

    return EventReplayer()