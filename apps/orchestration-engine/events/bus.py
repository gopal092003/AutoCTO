"""
=========================================================
Distributed Event Bus
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from typing import Awaitable
from typing import Callable
from uuid import uuid4


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Event Priority
=========================================================
"""


class EventPriority(
    int,
    Enum,
):
    """
    Event dispatch priority.
    """

    LOW = 1

    NORMAL = 5

    HIGH = 10

    CRITICAL = 20


"""
=========================================================
Event
=========================================================
"""


@dataclass(slots=True)
class Event:
    """
    Distributed event payload.
    """

    id: str

    topic: str

    payload: dict[
        str,
        Any,
    ]

    created_at: datetime

    source: str

    correlation_id: (
        str | None
    ) = None

    priority: EventPriority = (
        EventPriority.NORMAL
    )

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
Subscription
=========================================================
"""


@dataclass(slots=True)
class Subscription:
    """
    Event subscription binding.
    """

    id: str

    topic: str

    handler: Callable[
        [Event],
        Awaitable[None],
    ]

    created_at: datetime

    durable: bool = True

    enabled: bool = True


"""
=========================================================
Dispatch Result
=========================================================
"""


@dataclass(slots=True)
class DispatchResult:
    """
    Event dispatch result.
    """

    event_id: str

    topic: str

    delivered: int

    failed: int

    duration_ms: float

    errors: list[
        str
    ]


"""
=========================================================
Event Bus
=========================================================
"""


class EventBus:
    """
    Async distributed event bus.
    """

    def __init__(
        self,
    ) -> None:
        self._subscriptions: dict[
            str,
            list[
                Subscription
            ],
        ] = defaultdict(
            list
        )

        self._history: list[
            Event
        ] = []

        self._running = False

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    async def start(
        self,
    ) -> None:
        """
        Start event bus.
        """

        logger.info(
            "Starting event bus"
        )

        self._running = True

    async def stop(
        self,
    ) -> None:
        """
        Stop event bus.
        """

        logger.warning(
            "Stopping event bus"
        )

        self._running = False

    """
    =====================================================
    Subscription Management
    =====================================================
    """

    def subscribe(
        self,
        topic: str,
        handler: Callable[
            [Event],
            Awaitable[None],
        ],
        *,
        durable: bool = True,
    ) -> str:
        """
        Register topic subscription.
        """

        subscription = (
            Subscription(
                id=str(
                    uuid4()
                ),
                topic=topic,
                handler=handler,
                created_at=(
                    datetime.now(
                        UTC
                    )
                ),
                durable=durable,
            )
        )

        self._subscriptions[
            topic
        ].append(
            subscription
        )

        logger.info(
            "Subscription registered",
            extra={
                "subscription_id": (
                    subscription.id
                ),
                "topic": topic,
            },
        )

        return (
            subscription.id
        )

    def unsubscribe(
        self,
        subscription_id: str,
    ) -> bool:
        """
        Remove subscription.
        """

        for (
            topic,
            subscriptions,
        ) in (
            self._subscriptions.items()
        ):
            for subscription in subscriptions:
                if (
                    subscription.id
                    == subscription_id
                ):
                    subscriptions.remove(
                        subscription
                    )

                    logger.warning(
                        "Subscription removed",
                        extra={
                            "subscription_id": (
                                subscription_id
                            ),
                            "topic": topic,
                        },
                    )

                    return True

        return False

    """
    =====================================================
    Event Publishing
    =====================================================
    """

    async def publish(
        self,
        topic: str,
        payload: dict[
            str,
            Any,
        ],
        *,
        source: str,
        correlation_id: (
            str | None
        ) = None,
        priority: (
            EventPriority
        ) = (
            EventPriority.NORMAL
        ),
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> DispatchResult:
        """
        Publish event to subscribers.
        """

        if not (
            self._running
        ):
            raise RuntimeError(
                "Event bus is not running"
            )

        event = Event(
            id=str(
                uuid4()
            ),
            topic=topic,
            payload=payload,
            created_at=(
                datetime.now(
                    UTC
                )
            ),
            source=source,
            correlation_id=(
                correlation_id
            ),
            priority=priority,
            metadata=(
                metadata
                or {}
            ),
        )

        self._history.append(
            event
        )

        subscriptions = [
            subscription
            for subscription in (
                self._subscriptions.get(
                    topic,
                    [],
                )
            )
            if (
                subscription.enabled
            )
        ]

        logger.info(
            "Publishing event",
            extra={
                "event_id": (
                    event.id
                ),
                "topic": topic,
                "subscribers": (
                    len(
                        subscriptions
                    )
                ),
            },
        )

        started = (
            asyncio.get_running_loop().time()
        )

        delivered = 0

        failed = 0

        errors: list[
            str
        ] = []

        tasks = [
            self._deliver(
                subscription,
                event,
            )
            for subscription in (
                subscriptions
            )
        ]

        results = await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

        for result in results:
            if isinstance(
                result,
                Exception,
            ):
                failed += 1

                errors.append(
                    str(result)
                )

            else:
                delivered += 1

        duration = (
            asyncio.get_running_loop().time()
            - started
        ) * 1000

        return DispatchResult(
            event_id=(
                event.id
            ),
            topic=topic,
            delivered=(
                delivered
            ),
            failed=failed,
            duration_ms=(
                duration
            ),
            errors=errors,
        )

    async def emit(
        self,
        event: Event,
    ) -> DispatchResult:
        """
        Emit prebuilt event.
        """

        return await self.publish(
            topic=event.topic,
            payload=event.payload,
            source=event.source,
            correlation_id=(
                event.correlation_id
            ),
            priority=(
                event.priority
            ),
            metadata=(
                event.metadata
            ),
        )

    """
    =====================================================
    Delivery
    =====================================================
    """

    async def _deliver(
        self,
        subscription: Subscription,
        event: Event,
    ) -> None:
        """
        Deliver event to subscriber.
        """

        logger.debug(
            "Delivering event",
            extra={
                "subscription_id": (
                    subscription.id
                ),
                "topic": (
                    event.topic
                ),
            },
        )

        await subscription.handler(
            event
        )

    """
    =====================================================
    Broadcast
    =====================================================
    """

    async def broadcast(
        self,
        payload: dict[
            str,
            Any,
        ],
        *,
        source: str,
        topics: list[
            str
        ],
    ) -> list[
        DispatchResult
    ]:
        """
        Broadcast payload to topics.
        """

        results: list[
            DispatchResult
        ] = []

        for topic in topics:
            result = await self.publish(
                topic=topic,
                payload=payload,
                source=source,
            )

            results.append(
                result
            )

        return results

    """
    =====================================================
    Subscription Controls
    =====================================================
    """

    def disable(
        self,
        subscription_id: str,
    ) -> bool:
        """
        Disable subscription.
        """

        subscription = (
            self._find_subscription(
                subscription_id
            )
        )

        if not subscription:
            return False

        subscription.enabled = (
            False
        )

        return True

    def enable(
        self,
        subscription_id: str,
    ) -> bool:
        """
        Enable subscription.
        """

        subscription = (
            self._find_subscription(
                subscription_id
            )
        )

        if not subscription:
            return False

        subscription.enabled = (
            True
        )

        return True

    def _find_subscription(
        self,
        subscription_id: str,
    ) -> (
        Subscription | None
    ):
        """
        Resolve subscription.
        """

        for subscriptions in (
            self._subscriptions.values()
        ):
            for subscription in subscriptions:
                if (
                    subscription.id
                    == subscription_id
                ):
                    return subscription

        return None

    """
    =====================================================
    Event History
    =====================================================
    """

    def history(
        self,
        *,
        topic: (
            str | None
        ) = None,
    ) -> list[
        Event
    ]:
        """
        Retrieve published events.
        """

        if not topic:
            return list(
                self._history
            )

        return [
            event
            for event in (
                self._history
            )
            if (
                event.topic
                == topic
            )
        ]

    def clear_history(
        self,
    ) -> None:
        """
        Clear event history.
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
        Build runtime diagnostics.
        """

        return {
            "running": (
                self._running
            ),
            "topics": list(
                self._subscriptions.keys()
            ),
            "subscriptions": {
                topic: len(
                    subscriptions
                )
                for (
                    topic,
                    subscriptions,
                ) in (
                    self._subscriptions.items()
                )
            },
            "events_published": (
                len(
                    self._history
                )
            ),
        }

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_history(
        self,
    ) -> list[
        dict[str, Any]
    ]:
        """
        Serialize event history.
        """

        return [
            {
                "id": (
                    event.id
                ),
                "topic": (
                    event.topic
                ),
                "payload": (
                    event.payload
                ),
                "created_at": (
                    event.created_at.isoformat()
                ),
                "source": (
                    event.source
                ),
                "correlation_id": (
                    event.correlation_id
                ),
                "priority": (
                    event.priority.value
                ),
                "metadata": (
                    event.metadata
                ),
            }
            for event in (
                self._history
            )
        ]


"""
=========================================================
Factory
=========================================================
"""


def create_event_bus(
) -> EventBus:
    """
    Build distributed event bus.
    """

    return EventBus()