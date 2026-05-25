"""
=========================================================
Execution Event Publisher
=========================================================
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

from autocto_orchestration_engine.events.bus import (
    EventBus,
)
from autocto_orchestration_engine.events.bus import (
    EventPriority,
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
Event Topics
=========================================================
"""


class EventTopic(
    str,
    Enum,
):
    """
    Workflow orchestration topics.
    """

    EXECUTION_CREATED = (
        "execution.created"
    )

    EXECUTION_STARTED = (
        "execution.started"
    )

    EXECUTION_COMPLETED = (
        "execution.completed"
    )

    EXECUTION_FAILED = (
        "execution.failed"
    )

    EXECUTION_CANCELLED = (
        "execution.cancelled"
    )

    EXECUTION_PAUSED = (
        "execution.paused"
    )

    EXECUTION_RESUMED = (
        "execution.resumed"
    )

    STEP_CREATED = (
        "step.created"
    )

    STEP_READY = (
        "step.ready"
    )

    STEP_STARTED = (
        "step.started"
    )

    STEP_COMPLETED = (
        "step.completed"
    )

    STEP_FAILED = (
        "step.failed"
    )

    STEP_RETRYING = (
        "step.retrying"
    )

    STEP_SKIPPED = (
        "step.skipped"
    )

    CONTEXT_UPDATED = (
        "context.updated"
    )

    OUTPUT_UPDATED = (
        "output.updated"
    )

    CHECKPOINT_CREATED = (
        "checkpoint.created"
    )

    SNAPSHOT_CREATED = (
        "snapshot.created"
    )

    RECOVERY_STARTED = (
        "recovery.started"
    )

    RECOVERY_COMPLETED = (
        "recovery.completed"
    )


"""
=========================================================
Published Event
=========================================================
"""


@dataclass(slots=True)
class PublishedEvent:
    """
    Published orchestration event.
    """

    topic: EventTopic

    payload: dict[
        str,
        Any,
    ]

    priority: EventPriority

    created_at: datetime

    correlation_id: (
        str | None
    ) = None


"""
=========================================================
Execution Event Publisher
=========================================================
"""


class EventPublisher:
    """
    Workflow orchestration event publisher.
    """

    SOURCE = (
        "orchestration-engine"
    )

    def __init__(
        self,
        *,
        bus: (
            EventBus
            | None
        ) = None,
    ) -> None:
        self._bus = (
            bus
            or EventBus()
        )

        self._history: list[
            PublishedEvent
        ] = []

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    async def start(
        self,
    ) -> None:
        """
        Start publisher runtime.
        """

        await self._bus.start()

    async def stop(
        self,
    ) -> None:
        """
        Stop publisher runtime.
        """

        await self._bus.stop()

    """
    =====================================================
    Execution Events
    =====================================================
    """

    async def execution_created(
        self,
        plan: ExecutionPlan,
    ) -> None:
        """
        Publish execution created event.
        """

        await self._publish(
            topic=(
                EventTopic.EXECUTION_CREATED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
                "triggered_by_id": (
                    plan.triggered_by_id
                ),
                "status": (
                    plan.status.value
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
        )

    async def execution_started(
        self,
        plan: ExecutionPlan,
    ) -> None:
        """
        Publish execution started event.
        """

        await self._publish(
            topic=(
                EventTopic.EXECUTION_STARTED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
                "started_at": (
                    plan.started_at.isoformat()
                    if plan.started_at
                    else None
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
            priority=(
                EventPriority.HIGH
            ),
        )

    async def execution_completed(
        self,
        plan: ExecutionPlan,
    ) -> None:
        """
        Publish execution completed event.
        """

        await self._publish(
            topic=(
                EventTopic.EXECUTION_COMPLETED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
                "outputs": (
                    plan.outputs
                ),
                "completed_at": (
                    plan.completed_at.isoformat()
                    if plan.completed_at
                    else None
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
            priority=(
                EventPriority.CRITICAL
            ),
        )

    async def execution_failed(
        self,
        plan: ExecutionPlan,
        *,
        error: str,
    ) -> None:
        """
        Publish execution failure event.
        """

        await self._publish(
            topic=(
                EventTopic.EXECUTION_FAILED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
                "error": error,
            },
            correlation_id=(
                plan.correlation_id
            ),
            priority=(
                EventPriority.CRITICAL
            ),
        )

    async def execution_cancelled(
        self,
        plan: ExecutionPlan,
    ) -> None:
        """
        Publish execution cancelled event.
        """

        await self._publish(
            topic=(
                EventTopic.EXECUTION_CANCELLED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
            priority=(
                EventPriority.HIGH
            ),
        )

    """
    =====================================================
    Step Events
    =====================================================
    """

    async def step_created(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
    ) -> None:
        """
        Publish step creation event.
        """

        await self._publish(
            topic=(
                EventTopic.STEP_CREATED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "step_id": (
                    step.id
                ),
                "name": (
                    step.name
                ),
                "handler": (
                    step.handler
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
        )

    async def step_started(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
    ) -> None:
        """
        Publish step started event.
        """

        await self._publish(
            topic=(
                EventTopic.STEP_STARTED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "step_id": (
                    step.id
                ),
                "started_at": (
                    step.started_at.isoformat()
                    if step.started_at
                    else None
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
            priority=(
                EventPriority.HIGH
            ),
        )

    async def step_completed(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
    ) -> None:
        """
        Publish step completed event.
        """

        await self._publish(
            topic=(
                EventTopic.STEP_COMPLETED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "step_id": (
                    step.id
                ),
                "outputs": (
                    step.outputs
                ),
                "attempts": (
                    step.attempts
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
            priority=(
                EventPriority.HIGH
            ),
        )

    async def step_failed(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
    ) -> None:
        """
        Publish step failure event.
        """

        await self._publish(
            topic=(
                EventTopic.STEP_FAILED
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "step_id": (
                    step.id
                ),
                "error": (
                    step.error
                ),
                "attempts": (
                    step.attempts
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
            priority=(
                EventPriority.CRITICAL
            ),
        )

    async def step_retrying(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
    ) -> None:
        """
        Publish step retry event.
        """

        await self._publish(
            topic=(
                EventTopic.STEP_RETRYING
            ),
            payload={
                "execution_id": (
                    plan.id
                ),
                "step_id": (
                    step.id
                ),
                "attempts": (
                    step.attempts
                ),
            },
            correlation_id=(
                plan.correlation_id
            ),
            priority=(
                EventPriority.HIGH
            ),
        )

    """
    =====================================================
    Runtime Events
    =====================================================
    """

    async def context_updated(
        self,
        execution_id: str,
        *,
        key: str,
        value: Any,
        correlation_id: (
            str | None
        ) = None,
    ) -> None:
        """
        Publish context mutation.
        """

        await self._publish(
            topic=(
                EventTopic.CONTEXT_UPDATED
            ),
            payload={
                "execution_id": (
                    execution_id
                ),
                "key": key,
                "value": value,
            },
            correlation_id=(
                correlation_id
            ),
        )

    async def output_updated(
        self,
        execution_id: str,
        *,
        key: str,
        value: Any,
        correlation_id: (
            str | None
        ) = None,
    ) -> None:
        """
        Publish output mutation.
        """

        await self._publish(
            topic=(
                EventTopic.OUTPUT_UPDATED
            ),
            payload={
                "execution_id": (
                    execution_id
                ),
                "key": key,
                "value": value,
            },
            correlation_id=(
                correlation_id
            ),
        )

    async def checkpoint_created(
        self,
        execution_id: str,
        checkpoint_id: str,
    ) -> None:
        """
        Publish checkpoint event.
        """

        await self._publish(
            topic=(
                EventTopic.CHECKPOINT_CREATED
            ),
            payload={
                "execution_id": (
                    execution_id
                ),
                "checkpoint_id": (
                    checkpoint_id
                ),
            },
        )

    async def snapshot_created(
        self,
        execution_id: str,
        snapshot_id: str,
    ) -> None:
        """
        Publish runtime snapshot event.
        """

        await self._publish(
            topic=(
                EventTopic.SNAPSHOT_CREATED
            ),
            payload={
                "execution_id": (
                    execution_id
                ),
                "snapshot_id": (
                    snapshot_id
                ),
            },
        )

    """
    =====================================================
    Recovery Events
    =====================================================
    """

    async def recovery_started(
        self,
        execution_id: str,
    ) -> None:
        """
        Publish recovery start event.
        """

        await self._publish(
            topic=(
                EventTopic.RECOVERY_STARTED
            ),
            payload={
                "execution_id": (
                    execution_id
                ),
            },
            priority=(
                EventPriority.HIGH
            ),
        )

    async def recovery_completed(
        self,
        execution_id: str,
        *,
        recovered: bool,
    ) -> None:
        """
        Publish recovery completion event.
        """

        await self._publish(
            topic=(
                EventTopic.RECOVERY_COMPLETED
            ),
            payload={
                "execution_id": (
                    execution_id
                ),
                "recovered": (
                    recovered
                ),
            },
            priority=(
                EventPriority.CRITICAL
            ),
        )

    """
    =====================================================
    Core Publish
    =====================================================
    """

    async def _publish(
        self,
        *,
        topic: EventTopic,
        payload: dict[
            str,
            Any,
        ],
        correlation_id: (
            str | None
        ) = None,
        priority: (
            EventPriority
        ) = (
            EventPriority.NORMAL
        ),
    ) -> None:
        """
        Publish orchestration event.
        """

        logger.info(
            "Publishing orchestration event",
            extra={
                "topic": (
                    topic.value
                ),
                "priority": (
                    priority.value
                ),
            },
        )

        await self._bus.publish(
            topic=topic.value,
            payload=payload,
            source=self.SOURCE,
            correlation_id=(
                correlation_id
            ),
            priority=priority,
        )

        self._history.append(
            PublishedEvent(
                topic=topic,
                payload=payload,
                priority=priority,
                created_at=(
                    datetime.now(
                        UTC
                    )
                ),
                correlation_id=(
                    correlation_id
                ),
            )
        )

    """
    =====================================================
    Introspection
    =====================================================
    """

    @property
    def bus(
        self,
    ) -> EventBus:
        """
        Retrieve event bus.
        """

        return self._bus

    @property
    def history(
        self,
    ) -> list[
        PublishedEvent
    ]:
        """
        Retrieve published history.
        """

        return list(
            self._history
        )

    def clear_history(
        self,
    ) -> None:
        """
        Clear publisher history.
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
        Build publisher diagnostics.
        """

        return {
            "published_events": (
                len(
                    self._history
                )
            ),
            "topics": list(
                {
                    event.topic.value
                    for event in (
                        self._history
                    )
                }
            ),
            "bus": (
                self._bus.snapshot()
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_event_publisher(
) -> EventPublisher:
    """
    Build execution event publisher.
    """

    return (
        EventPublisher()
    )