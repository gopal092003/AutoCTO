"""
=========================================================
Execution State Machine
=========================================================
"""

from __future__ import annotations

import logging
from collections import defaultdict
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
State Transition
=========================================================
"""


@dataclass(slots=True)
class StateTransition:
    """
    Execution state transition.
    """

    entity_id: str

    from_state: str

    to_state: str

    timestamp: datetime

    metadata: dict[
        str,
        Any,
    ]

    actor_id: (
        str | None
    ) = None

    reason: (
        str | None
    ) = None


"""
=========================================================
Transition Result
=========================================================
"""


@dataclass(slots=True)
class TransitionResult:
    """
    Transition operation result.
    """

    success: bool

    previous_state: str

    current_state: str

    transition: (
        StateTransition
        | None
    ) = None

    error: (
        str | None
    ) = None


"""
=========================================================
State Machine Errors
=========================================================
"""


class InvalidTransitionError(
    Exception
):
    """
    Invalid state transition.
    """


class UnknownStateError(
    Exception
):
    """
    Unknown state reference.
    """


"""
=========================================================
Execution State Machine
=========================================================
"""


class ExecutionStateMachine:
    """
    Workflow execution state machine.
    """

    VALID_TRANSITIONS: dict[
        ExecutionStatus,
        set[
            ExecutionStatus
        ],
    ] = {
        ExecutionStatus.PENDING: {
            ExecutionStatus.RUNNING,
            ExecutionStatus.CANCELLED,
        },
        ExecutionStatus.RUNNING: {
            ExecutionStatus.COMPLETED,
            ExecutionStatus.FAILED,
            ExecutionStatus.PAUSED,
            ExecutionStatus.CANCELLED,
            ExecutionStatus.RETRYING,
        },
        ExecutionStatus.PAUSED: {
            ExecutionStatus.RUNNING,
            ExecutionStatus.CANCELLED,
        },
        ExecutionStatus.RETRYING: {
            ExecutionStatus.RUNNING,
            ExecutionStatus.FAILED,
            ExecutionStatus.CANCELLED,
        },
        ExecutionStatus.FAILED: {
            ExecutionStatus.RETRYING,
            ExecutionStatus.CANCELLED,
        },
        ExecutionStatus.COMPLETED: set(),
        ExecutionStatus.CANCELLED: set(),
    }

    def __init__(
        self,
    ) -> None:
        self._history: dict[
            str,
            list[
                StateTransition
            ],
        ] = defaultdict(
            list
        )

    """
    =====================================================
    Execution Transitions
    =====================================================
    """

    def transition_execution(
        self,
        plan: ExecutionPlan,
        target: (
            ExecutionStatus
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
    ) -> TransitionResult:
        """
        Transition execution plan state.
        """

        current = (
            plan.status
        )

        logger.info(
            "Execution state transition",
            extra={
                "execution_id": (
                    plan.id
                ),
                "from": (
                    current.value
                ),
                "to": (
                    target.value
                ),
            },
        )

        if not self.can_transition(
            current,
            target,
        ):
            error = (
                f"Invalid transition "
                f"{current.value} -> "
                f"{target.value}"
            )

            logger.error(
                error
            )

            return TransitionResult(
                success=False,
                previous_state=(
                    current.value
                ),
                current_state=(
                    current.value
                ),
                error=error,
            )

        previous = (
            current
        )

        plan.status = target

        if (
            target
            == ExecutionStatus.RUNNING
        ):
            if not plan.started_at:
                plan.started_at = (
                    datetime.now(
                        UTC
                    )
                )

        if target in {
            ExecutionStatus.COMPLETED,
            ExecutionStatus.FAILED,
            ExecutionStatus.CANCELLED,
        }:
            plan.completed_at = (
                datetime.now(
                    UTC
                )
            )

        transition = (
            StateTransition(
                entity_id=(
                    plan.id
                ),
                from_state=(
                    previous.value
                ),
                to_state=(
                    target.value
                ),
                timestamp=(
                    datetime.now(
                        UTC
                    )
                ),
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

        self._history[
            plan.id
        ].append(
            transition
        )

        return TransitionResult(
            success=True,
            previous_state=(
                previous.value
            ),
            current_state=(
                target.value
            ),
            transition=(
                transition
            ),
        )

    """
    =====================================================
    Step Transitions
    =====================================================
    """

    def transition_step(
        self,
        step: ExecutionStep,
        target: (
            StepExecutionStatus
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
    ) -> TransitionResult:
        """
        Transition workflow step.
        """

        current = (
            step.status
        )

        logger.info(
            "Step state transition",
            extra={
                "step_id": (
                    step.id
                ),
                "from": (
                    current.value
                ),
                "to": (
                    target.value
                ),
            },
        )

        if not self.can_transition_step(
            current,
            target,
        ):
            error = (
                f"Invalid step "
                f"transition "
                f"{current.value} -> "
                f"{target.value}"
            )

            return TransitionResult(
                success=False,
                previous_state=(
                    current.value
                ),
                current_state=(
                    current.value
                ),
                error=error,
            )

        previous = (
            current
        )

        step.status = target

        if (
            target
            == StepExecutionStatus.RUNNING
        ):
            step.started_at = (
                datetime.now(
                    UTC
                )
            )

        if target in {
            StepExecutionStatus.COMPLETED,
            StepExecutionStatus.FAILED,
            StepExecutionStatus.SKIPPED,
        }:
            step.completed_at = (
                datetime.now(
                    UTC
                )
            )

        transition = (
            StateTransition(
                entity_id=(
                    step.id
                ),
                from_state=(
                    previous.value
                ),
                to_state=(
                    target.value
                ),
                timestamp=(
                    datetime.now(
                        UTC
                    )
                ),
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

        self._history[
            step.id
        ].append(
            transition
        )

        return TransitionResult(
            success=True,
            previous_state=(
                previous.value
            ),
            current_state=(
                target.value
            ),
            transition=(
                transition
            ),
        )

    """
    =====================================================
    Transition Validation
    =====================================================
    """

    def can_transition(
        self,
        current: (
            ExecutionStatus
        ),
        target: (
            ExecutionStatus
        ),
    ) -> bool:
        """
        Validate execution transition.
        """

        if (
            current
            not in self.VALID_TRANSITIONS
        ):
            raise UnknownStateError(
                (
                    "Unknown execution "
                    f"state: {current}"
                )
            )

        return (
            target
            in self.VALID_TRANSITIONS[
                current
            ]
        )

    def can_transition_step(
        self,
        current: (
            StepExecutionStatus
        ),
        target: (
            StepExecutionStatus
        ),
    ) -> bool:
        """
        Validate step transition.
        """

        valid: dict[
            StepExecutionStatus,
            set[
                StepExecutionStatus
            ],
        ] = {
            StepExecutionStatus.PENDING: {
                StepExecutionStatus.READY,
                StepExecutionStatus.SKIPPED,
            },
            StepExecutionStatus.READY: {
                StepExecutionStatus.RUNNING,
                StepExecutionStatus.SKIPPED,
            },
            StepExecutionStatus.RUNNING: {
                StepExecutionStatus.COMPLETED,
                StepExecutionStatus.FAILED,
                StepExecutionStatus.RETRYING,
            },
            StepExecutionStatus.RETRYING: {
                StepExecutionStatus.READY,
                StepExecutionStatus.FAILED,
            },
            StepExecutionStatus.FAILED: {
                StepExecutionStatus.RETRYING,
            },
            StepExecutionStatus.COMPLETED: set(),
            StepExecutionStatus.SKIPPED: set(),
        }

        if current not in valid:
            raise UnknownStateError(
                (
                    "Unknown step "
                    f"state: {current}"
                )
            )

        return (
            target
            in valid[current]
        )

    """
    =====================================================
    History
    =====================================================
    """

    def history(
        self,
        entity_id: str,
    ) -> list[
        StateTransition
    ]:
        """
        Retrieve transition history.
        """

        return list(
            self._history.get(
                entity_id,
                [],
            )
        )

    def latest_transition(
        self,
        entity_id: str,
    ) -> (
        StateTransition | None
    ):
        """
        Retrieve latest transition.
        """

        history = (
            self.history(
                entity_id
            )
        )

        if not history:
            return None

        return history[-1]

    def clear_history(
        self,
        entity_id: str,
    ) -> None:
        """
        Remove transition history.
        """

        self._history.pop(
            entity_id,
            None,
        )

    """
    =====================================================
    State Recovery
    =====================================================
    """

    def recover_execution(
        self,
        plan: ExecutionPlan,
    ) -> TransitionResult:
        """
        Recover interrupted execution.
        """

        logger.warning(
            "Recovering execution",
            extra={
                "execution_id": (
                    plan.id
                ),
                "status": (
                    plan.status.value
                ),
            },
        )

        if (
            plan.status
            == ExecutionStatus.RUNNING
        ):
            return (
                self.transition_execution(
                    plan,
                    ExecutionStatus.RETRYING,
                    reason=(
                        "Recovered from "
                        "unexpected shutdown"
                    ),
                )
            )

        if (
            plan.status
            == ExecutionStatus.RETRYING
        ):
            return (
                self.transition_execution(
                    plan,
                    ExecutionStatus.RUNNING,
                    reason=(
                        "Retry recovery"
                    ),
                )
            )

        return TransitionResult(
            success=True,
            previous_state=(
                plan.status.value
            ),
            current_state=(
                plan.status.value
            ),
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_history(
        self,
        entity_id: str,
    ) -> list[
        dict[str, Any]
    ]:
        """
        Serialize transition history.
        """

        return [
            {
                "entity_id": (
                    item.entity_id
                ),
                "from_state": (
                    item.from_state
                ),
                "to_state": (
                    item.to_state
                ),
                "timestamp": (
                    item.timestamp.isoformat()
                ),
                "actor_id": (
                    item.actor_id
                ),
                "reason": (
                    item.reason
                ),
                "metadata": (
                    item.metadata
                ),
            }
            for item in (
                self.history(
                    entity_id
                )
            )
        ]


"""
=========================================================
Factory
=========================================================
"""


def create_state_machine(
) -> ExecutionStateMachine:
    """
    Build execution state machine.
    """

    return (
        ExecutionStateMachine()
    )