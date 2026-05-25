"""
=========================================================
Execution Transition Policies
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
Transition Actions
=========================================================
"""


class TransitionAction(
    str,
    Enum,
):
    """
    Transition operation type.
    """

    START = "START"

    COMPLETE = "COMPLETE"

    FAIL = "FAIL"

    RETRY = "RETRY"

    PAUSE = "PAUSE"

    RESUME = "RESUME"

    CANCEL = "CANCEL"

    SKIP = "SKIP"

    RESET = "RESET"


"""
=========================================================
Transition Policy
=========================================================
"""


@dataclass(slots=True)
class TransitionPolicy:
    """
    Transition validation policy.
    """

    action: TransitionAction

    source: str

    target: str

    requires_reason: bool = False

    terminal: bool = False

    retryable: bool = False

    metadata: dict[
        str,
        Any,
    ] | None = None

    def __post_init__(
        self,
    ) -> None:
        """
        Normalize metadata.
        """

        if self.metadata is None:
            self.metadata = {}


"""
=========================================================
Transition Event
=========================================================
"""


@dataclass(slots=True)
class TransitionEvent:
    """
    Transition audit event.
    """

    entity_id: str

    entity_type: str

    action: TransitionAction

    from_state: str

    to_state: str

    occurred_at: datetime

    actor_id: (
        str | None
    ) = None

    reason: (
        str | None
    ) = None

    metadata: dict[
        str,
        Any,
    ] | None = None

    def __post_init__(
        self,
    ) -> None:
        """
        Normalize metadata.
        """

        if self.metadata is None:
            self.metadata = {}


"""
=========================================================
Execution Transition Registry
=========================================================
"""


EXECUTION_TRANSITIONS: list[
    TransitionPolicy
] = [
    TransitionPolicy(
        action=(
            TransitionAction.START
        ),
        source="PENDING",
        target="RUNNING",
    ),
    TransitionPolicy(
        action=(
            TransitionAction.COMPLETE
        ),
        source="RUNNING",
        target="COMPLETED",
        terminal=True,
    ),
    TransitionPolicy(
        action=(
            TransitionAction.FAIL
        ),
        source="RUNNING",
        target="FAILED",
        requires_reason=True,
        retryable=True,
    ),
    TransitionPolicy(
        action=(
            TransitionAction.RETRY
        ),
        source="FAILED",
        target="RETRYING",
        retryable=True,
    ),
    TransitionPolicy(
        action=(
            TransitionAction.RESUME
        ),
        source="RETRYING",
        target="RUNNING",
    ),
    TransitionPolicy(
        action=(
            TransitionAction.PAUSE
        ),
        source="RUNNING",
        target="PAUSED",
    ),
    TransitionPolicy(
        action=(
            TransitionAction.RESUME
        ),
        source="PAUSED",
        target="RUNNING",
    ),
    TransitionPolicy(
        action=(
            TransitionAction.CANCEL
        ),
        source="PENDING",
        target="CANCELLED",
        terminal=True,
    ),
    TransitionPolicy(
        action=(
            TransitionAction.CANCEL
        ),
        source="RUNNING",
        target="CANCELLED",
        terminal=True,
    ),
    TransitionPolicy(
        action=(
            TransitionAction.CANCEL
        ),
        source="PAUSED",
        target="CANCELLED",
        terminal=True,
    ),
]


"""
=========================================================
Step Transition Registry
=========================================================
"""


STEP_TRANSITIONS: list[
    TransitionPolicy
] = [
    TransitionPolicy(
        action=(
            TransitionAction.RESET
        ),
        source="PENDING",
        target="READY",
    ),
    TransitionPolicy(
        action=(
            TransitionAction.START
        ),
        source="READY",
        target="RUNNING",
    ),
    TransitionPolicy(
        action=(
            TransitionAction.COMPLETE
        ),
        source="RUNNING",
        target="COMPLETED",
        terminal=True,
    ),
    TransitionPolicy(
        action=(
            TransitionAction.FAIL
        ),
        source="RUNNING",
        target="FAILED",
        retryable=True,
        requires_reason=True,
    ),
    TransitionPolicy(
        action=(
            TransitionAction.RETRY
        ),
        source="FAILED",
        target="RETRYING",
        retryable=True,
    ),
    TransitionPolicy(
        action=(
            TransitionAction.RESET
        ),
        source="RETRYING",
        target="READY",
    ),
    TransitionPolicy(
        action=(
            TransitionAction.SKIP
        ),
        source="READY",
        target="SKIPPED",
        terminal=True,
    ),
]


"""
=========================================================
Transition Manager
=========================================================
"""


class TransitionManager:
    """
    Transition validation and application service.
    """

    def __init__(
        self,
    ) -> None:
        self._events: list[
            TransitionEvent
        ] = []

    """
    =====================================================
    Execution Transitions
    =====================================================
    """

    def apply_execution_transition(
        self,
        plan: ExecutionPlan,
        action: (
            TransitionAction
        ),
        *,
        actor_id: (
            str | None
        ) = None,
        reason: (
            str | None
        ) = None,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> TransitionEvent:
        """
        Apply execution transition.
        """

        current = (
            plan.status.value
        )

        policy = (
            self._resolve_policy(
                EXECUTION_TRANSITIONS,
                current,
                action,
            )
        )

        if not policy:
            raise ValueError(
                (
                    "Invalid execution "
                    f"transition from "
                    f"{current} using "
                    f"{action.value}"
                )
            )

        if (
            policy.requires_reason
            and not reason
        ):
            raise ValueError(
                "Transition reason required"
            )

        target = (
            ExecutionStatus[
                policy.target
            ]
        )

        logger.info(
            "Applying execution transition",
            extra={
                "execution_id": (
                    plan.id
                ),
                "from": current,
                "to": (
                    target.value
                ),
                "action": (
                    action.value
                ),
            },
        )

        plan.status = target

        now = datetime.now(
            UTC
        )

        if (
            target
            == ExecutionStatus.RUNNING
        ):
            plan.started_at = (
                plan.started_at
                or now
            )

        if target in {
            ExecutionStatus.COMPLETED,
            ExecutionStatus.FAILED,
            ExecutionStatus.CANCELLED,
        }:
            plan.completed_at = now

        event = (
            TransitionEvent(
                entity_id=(
                    plan.id
                ),
                entity_type="execution",
                action=action,
                from_state=current,
                to_state=(
                    target.value
                ),
                occurred_at=now,
                actor_id=(
                    actor_id
                ),
                reason=reason,
                metadata=(
                    metadata
                    or {}
                ),
            )
        )

        self._events.append(
            event
        )

        return event

    """
    =====================================================
    Step Transitions
    =====================================================
    """

    def apply_step_transition(
        self,
        step: ExecutionStep,
        action: (
            TransitionAction
        ),
        *,
        actor_id: (
            str | None
        ) = None,
        reason: (
            str | None
        ) = None,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> TransitionEvent:
        """
        Apply step transition.
        """

        current = (
            step.status.value
        )

        policy = (
            self._resolve_policy(
                STEP_TRANSITIONS,
                current,
                action,
            )
        )

        if not policy:
            raise ValueError(
                (
                    "Invalid step "
                    f"transition from "
                    f"{current} using "
                    f"{action.value}"
                )
            )

        if (
            policy.requires_reason
            and not reason
        ):
            raise ValueError(
                "Transition reason required"
            )

        target = (
            StepExecutionStatus[
                policy.target
            ]
        )

        logger.info(
            "Applying step transition",
            extra={
                "step_id": (
                    step.id
                ),
                "from": current,
                "to": (
                    target.value
                ),
                "action": (
                    action.value
                ),
            },
        )

        step.status = target

        now = datetime.now(
            UTC
        )

        if (
            target
            == StepExecutionStatus.RUNNING
        ):
            step.started_at = (
                step.started_at
                or now
            )

        if target in {
            StepExecutionStatus.COMPLETED,
            StepExecutionStatus.FAILED,
            StepExecutionStatus.SKIPPED,
        }:
            step.completed_at = now

        event = (
            TransitionEvent(
                entity_id=(
                    step.id
                ),
                entity_type="step",
                action=action,
                from_state=current,
                to_state=(
                    target.value
                ),
                occurred_at=now,
                actor_id=(
                    actor_id
                ),
                reason=reason,
                metadata=(
                    metadata
                    or {}
                ),
            )
        )

        self._events.append(
            event
        )

        return event

    """
    =====================================================
    Policy Resolution
    =====================================================
    """

    def _resolve_policy(
        self,
        registry: list[
            TransitionPolicy
        ],
        source: str,
        action: (
            TransitionAction
        ),
    ) -> (
        TransitionPolicy | None
    ):
        """
        Resolve matching transition policy.
        """

        for policy in registry:
            if (
                policy.source
                == source
                and policy.action
                == action
            ):
                return policy

        return None

    """
    =====================================================
    Validation
    =====================================================
    """

    def can_apply_execution(
        self,
        status: (
            ExecutionStatus
        ),
        action: (
            TransitionAction
        ),
    ) -> bool:
        """
        Validate execution action.
        """

        return (
            self._resolve_policy(
                EXECUTION_TRANSITIONS,
                status.value,
                action,
            )
            is not None
        )

    def can_apply_step(
        self,
        status: (
            StepExecutionStatus
        ),
        action: (
            TransitionAction
        ),
    ) -> bool:
        """
        Validate step action.
        """

        return (
            self._resolve_policy(
                STEP_TRANSITIONS,
                status.value,
                action,
            )
            is not None
        )

    """
    =====================================================
    Event History
    =====================================================
    """

    @property
    def events(
        self,
    ) -> list[
        TransitionEvent
    ]:
        """
        Retrieve transition events.
        """

        return list(
            self._events
        )

    def events_for_entity(
        self,
        entity_id: str,
    ) -> list[
        TransitionEvent
    ]:
        """
        Retrieve entity events.
        """

        return [
            event
            for event in (
                self._events
            )
            if (
                event.entity_id
                == entity_id
            )
        ]

    def clear(
        self,
    ) -> None:
        """
        Clear transition events.
        """

        self._events.clear()

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_events(
        self,
    ) -> list[
        dict[str, Any]
    ]:
        """
        Serialize transition events.
        """

        return [
            {
                "entity_id": (
                    event.entity_id
                ),
                "entity_type": (
                    event.entity_type
                ),
                "action": (
                    event.action.value
                ),
                "from_state": (
                    event.from_state
                ),
                "to_state": (
                    event.to_state
                ),
                "occurred_at": (
                    event.occurred_at.isoformat()
                ),
                "actor_id": (
                    event.actor_id
                ),
                "reason": (
                    event.reason
                ),
                "metadata": (
                    event.metadata
                ),
            }
            for event in (
                self._events
            )
        ]


"""
=========================================================
Factory
=========================================================
"""


def create_transition_manager(
) -> TransitionManager:
    """
    Build transition manager.
    """

    return (
        TransitionManager()
    )