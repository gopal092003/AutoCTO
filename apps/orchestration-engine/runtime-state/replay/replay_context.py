"""
=========================================================
Replay Execution Context
=========================================================
"""

from __future__ import annotations

import copy
import logging
from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from typing import Any

from autocto_orchestration_engine.runtime_state.replay.event_replayer import (
    ReplayEvent,
)
from autocto_orchestration_engine.runtime_state.replay.event_replayer import (
    ReplayEventType,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Replay Cursor
=========================================================
"""


@dataclass(slots=True)
class ReplayCursor:
    """
    Replay sequence cursor.
    """

    sequence: int = 0

    offset: int = 0

    exhausted: bool = False

    updated_at: datetime = field(
        default_factory=lambda: (
            datetime.now(UTC)
        )
    )


"""
=========================================================
Replay Mutation
=========================================================
"""


@dataclass(slots=True)
class ReplayMutation:
    """
    Context mutation descriptor.
    """

    key: str

    previous: Any

    current: Any

    source_event: str

    occurred_at: datetime


"""
=========================================================
Replay Context
=========================================================
"""


class ReplayContext:
    """
    Stateful replay execution context.
    """

    def __init__(
        self,
        *,
        execution_id: str,
    ) -> None:
        self.execution_id = (
            execution_id
        )

        self.created_at = (
            datetime.now(UTC)
        )

        self.cursor = (
            ReplayCursor()
        )

        self.events: list[
            ReplayEvent
        ] = []

        self.context: dict[
            str,
            Any,
        ] = {}

        self.outputs: dict[
            str,
            Any,
        ] = {}

        self.metadata: dict[
            str,
            Any,
        ] = {}

        self.mutations: list[
            ReplayMutation
        ] = []

        self.snapshots: list[
            dict[str, Any]
        ] = []

    """
    =====================================================
    Event Registration
    =====================================================
    """

    def append(
        self,
        event: ReplayEvent,
    ) -> None:
        """
        Register replay event.
        """

        self.events.append(
            event
        )

        self.events.sort(
            key=lambda item: (
                item.sequence
            )
        )

        logger.debug(
            "Replay context event appended",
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
        Register multiple events.
        """

        for event in events:
            self.append(
                event
            )

    """
    =====================================================
    Replay Iteration
    =====================================================
    """

    def next_event(
        self,
    ) -> (
        ReplayEvent | None
    ):
        """
        Retrieve next replay event.
        """

        if (
            self.cursor.offset
            >= len(self.events)
        ):
            self.cursor.exhausted = (
                True
            )

            return None

        event = self.events[
            self.cursor.offset
        ]

        self.cursor.sequence = (
            event.sequence
        )

        self.cursor.offset += 1

        self.cursor.updated_at = (
            datetime.now(UTC)
        )

        return event

    def rewind(
        self,
        *,
        sequence: int = 0,
    ) -> None:
        """
        Reset replay cursor.
        """

        self.cursor.sequence = (
            sequence
        )

        self.cursor.offset = 0

        self.cursor.exhausted = (
            False
        )

        self.cursor.updated_at = (
            datetime.now(UTC)
        )

        for index, event in enumerate(
            self.events
        ):
            if (
                event.sequence
                >= sequence
            ):
                self.cursor.offset = (
                    index
                )

                break

    """
    =====================================================
    Context Mutation
    =====================================================
    """

    def apply_event(
        self,
        event: ReplayEvent,
    ) -> None:
        """
        Apply replay event to context.
        """

        logger.debug(
            "Applying replay context event",
            extra={
                "event_type": (
                    event.event_type.value
                ),
                "sequence": (
                    event.sequence
                ),
            },
        )

        if (
            event.event_type
            == ReplayEventType.CONTEXT_UPDATED
        ):
            self._apply_context_update(
                event
            )

        elif (
            event.event_type
            == ReplayEventType.OUTPUT_UPDATED
        ):
            self._apply_output_update(
                event
            )

        self.metadata[
            "last_event_id"
        ] = event.id

        self.metadata[
            "last_event_type"
        ] = (
            event.event_type.value
        )

        self.metadata[
            "last_sequence"
        ] = (
            event.sequence
        )

    def _apply_context_update(
        self,
        event: ReplayEvent,
    ) -> None:
        """
        Apply context mutation.
        """

        key = event.payload.get(
            "key"
        )

        value = event.payload.get(
            "value"
        )

        previous = (
            self.context.get(
                key
            )
        )

        self.context[
            key
        ] = value

        self.mutations.append(
            ReplayMutation(
                key=key,
                previous=previous,
                current=value,
                source_event=(
                    event.id
                ),
                occurred_at=(
                    event.occurred_at
                ),
            )
        )

    def _apply_output_update(
        self,
        event: ReplayEvent,
    ) -> None:
        """
        Apply output mutation.
        """

        key = event.payload.get(
            "key"
        )

        value = event.payload.get(
            "value"
        )

        previous = (
            self.outputs.get(
                key
            )
        )

        self.outputs[
            key
        ] = value

        self.mutations.append(
            ReplayMutation(
                key=key,
                previous=previous,
                current=value,
                source_event=(
                    event.id
                ),
                occurred_at=(
                    event.occurred_at
                ),
            )
        )

    """
    =====================================================
    Snapshotting
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Create replay state snapshot.
        """

        snapshot = {
            "execution_id": (
                self.execution_id
            ),
            "cursor": {
                "sequence": (
                    self.cursor.sequence
                ),
                "offset": (
                    self.cursor.offset
                ),
                "exhausted": (
                    self.cursor.exhausted
                ),
                "updated_at": (
                    self.cursor.updated_at.isoformat()
                ),
            },
            "context": copy.deepcopy(
                self.context
            ),
            "outputs": copy.deepcopy(
                self.outputs
            ),
            "metadata": copy.deepcopy(
                self.metadata
            ),
            "mutations": [
                {
                    "key": (
                        item.key
                    ),
                    "previous": (
                        item.previous
                    ),
                    "current": (
                        item.current
                    ),
                    "source_event": (
                        item.source_event
                    ),
                    "occurred_at": (
                        item.occurred_at.isoformat()
                    ),
                }
                for item in (
                    self.mutations
                )
            ],
            "captured_at": (
                datetime.now(
                    UTC
                ).isoformat()
            ),
        }

        self.snapshots.append(
            snapshot
        )

        return snapshot

    def restore_snapshot(
        self,
        snapshot: dict[
            str,
            Any,
        ],
    ) -> None:
        """
        Restore replay snapshot.
        """

        cursor = snapshot[
            "cursor"
        ]

        self.cursor.sequence = (
            cursor["sequence"]
        )

        self.cursor.offset = (
            cursor["offset"]
        )

        self.cursor.exhausted = (
            cursor["exhausted"]
        )

        self.cursor.updated_at = (
            datetime.fromisoformat(
                cursor[
                    "updated_at"
                ]
            )
        )

        self.context = (
            copy.deepcopy(
                snapshot[
                    "context"
                ]
            )
        )

        self.outputs = (
            copy.deepcopy(
                snapshot[
                    "outputs"
                ]
            )
        )

        self.metadata = (
            copy.deepcopy(
                snapshot[
                    "metadata"
                ]
            )
        )

        self.mutations = [
            ReplayMutation(
                key=item["key"],
                previous=item[
                    "previous"
                ],
                current=item[
                    "current"
                ],
                source_event=item[
                    "source_event"
                ],
                occurred_at=(
                    datetime.fromisoformat(
                        item[
                            "occurred_at"
                        ]
                    )
                ),
            )
            for item in (
                snapshot[
                    "mutations"
                ]
            )
        ]

    """
    =====================================================
    Recovery
    =====================================================
    """

    def rebuild_plan(
        self,
        plan: ExecutionPlan,
    ) -> ExecutionPlan:
        """
        Restore plan state from replay context.
        """

        restored = copy.deepcopy(
            plan
        )

        restored.context.update(
            self.context
        )

        restored.outputs.update(
            self.outputs
        )

        restored.metadata.update(
            self.metadata
        )

        return restored

    def apply_step_outputs(
        self,
        step: ExecutionStep,
    ) -> ExecutionStep:
        """
        Restore step outputs from replay context.
        """

        if (
            step.id
            in self.outputs
        ):
            step.outputs = (
                self.outputs[
                    step.id
                ]
            )

        return step

    """
    =====================================================
    Introspection
    =====================================================
    """

    @property
    def exhausted(
        self,
    ) -> bool:
        """
        Determine replay completion.
        """

        return (
            self.cursor.exhausted
        )

    @property
    def event_count(
        self,
    ) -> int:
        """
        Retrieve event count.
        """

        return len(
            self.events
        )

    @property
    def mutation_count(
        self,
    ) -> int:
        """
        Retrieve mutation count.
        """

        return len(
            self.mutations
        )

    def mutation_history(
        self,
        key: str,
    ) -> list[
        ReplayMutation
    ]:
        """
        Retrieve mutation history.
        """

        return [
            mutation
            for mutation in (
                self.mutations
            )
            if (
                mutation.key
                == key
            )
        ]

    """
    =====================================================
    Cleanup
    =====================================================
    """

    def clear(
        self,
    ) -> None:
        """
        Reset replay state.
        """

        self.events.clear()

        self.context.clear()

        self.outputs.clear()

        self.metadata.clear()

        self.mutations.clear()

        self.snapshots.clear()

        self.cursor = (
            ReplayCursor()
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
    ) -> dict[str, Any]:
        """
        Serialize replay context.
        """

        return {
            "execution_id": (
                self.execution_id
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "cursor": {
                "sequence": (
                    self.cursor.sequence
                ),
                "offset": (
                    self.cursor.offset
                ),
                "exhausted": (
                    self.cursor.exhausted
                ),
                "updated_at": (
                    self.cursor.updated_at.isoformat()
                ),
            },
            "context": (
                self.context
            ),
            "outputs": (
                self.outputs
            ),
            "metadata": (
                self.metadata
            ),
            "events": [
                {
                    "id": (
                        event.id
                    ),
                    "event_type": (
                        event.event_type.value
                    ),
                    "entity_id": (
                        event.entity_id
                    ),
                    "execution_id": (
                        event.execution_id
                    ),
                    "occurred_at": (
                        event.occurred_at.isoformat()
                    ),
                    "payload": (
                        event.payload
                    ),
                    "metadata": (
                        event.metadata
                    ),
                    "sequence": (
                        event.sequence
                    ),
                    "correlation_id": (
                        event.correlation_id
                    ),
                }
                for event in (
                    self.events
                )
            ],
        }


"""
=========================================================
Factory
=========================================================
"""


def create_replay_context(
    execution_id: str,
) -> ReplayContext:
    """
    Build replay context.
    """

    return ReplayContext(
        execution_id=execution_id
    )