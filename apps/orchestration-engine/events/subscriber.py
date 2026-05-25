"""
=========================================================
Execution Event Subscriber
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any
from typing import Awaitable
from typing import Callable

from autocto_orchestration_engine.events.bus import (
    Event,
)
from autocto_orchestration_engine.events.bus import (
    EventBus,
)
from autocto_orchestration_engine.events.publisher import (
    EventTopic,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Subscriber Result
=========================================================
"""


@dataclass(slots=True)
class SubscriberResult:
    """
    Event subscriber execution result.
    """

    subscription_id: str

    topic: str

    success: bool

    processed_at: datetime

    duration_ms: float

    error: (
        str | None
    ) = None


"""
=========================================================
Registered Handler
=========================================================
"""


@dataclass(slots=True)
class RegisteredHandler:
    """
    Registered subscriber handler.
    """

    subscription_id: str

    topic: str

    callback: Callable[
        [Event],
        Awaitable[None],
    ]

    created_at: datetime

    enabled: bool = True

    retries: int = 0


"""
=========================================================
Execution Event Subscriber
=========================================================
"""


class EventSubscriber:
    """
    Async orchestration event subscriber.
    """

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

        self._handlers: dict[
            str,
            list[
                RegisteredHandler
            ],
        ] = defaultdict(
            list
        )

        self._results: list[
            SubscriberResult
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
        Start subscriber runtime.
        """

        logger.info(
            "Starting event subscriber"
        )

        self._running = True

        await self._bus.start()

    async def stop(
        self,
    ) -> None:
        """
        Stop subscriber runtime.
        """

        logger.warning(
            "Stopping event subscriber"
        )

        self._running = False

        await self._bus.stop()

    """
    =====================================================
    Subscription Registration
    =====================================================
    """

    def subscribe(
        self,
        topic: (
            EventTopic | str
        ),
        callback: Callable[
            [Event],
            Awaitable[None],
        ],
    ) -> str:
        """
        Register orchestration event handler.
        """

        topic_name = (
            topic.value
            if isinstance(
                topic,
                EventTopic,
            )
            else topic
        )

        async def wrapped(
            event: Event,
        ) -> None:
            await self._execute(
                topic_name,
                callback,
                event,
            )

        subscription_id = (
            self._bus.subscribe(
                topic_name,
                wrapped,
            )
        )

        self._handlers[
            topic_name
        ].append(
            RegisteredHandler(
                subscription_id=(
                    subscription_id
                ),
                topic=(
                    topic_name
                ),
                callback=callback,
                created_at=(
                    datetime.now(
                        UTC
                    )
                ),
            )
        )

        logger.info(
            "Subscriber registered",
            extra={
                "subscription_id": (
                    subscription_id
                ),
                "topic": (
                    topic_name
                ),
            },
        )

        return subscription_id

    def unsubscribe(
        self,
        subscription_id: str,
    ) -> bool:
        """
        Remove subscription handler.
        """

        removed = (
            self._bus.unsubscribe(
                subscription_id
            )
        )

        if not removed:
            return False

        for (
            topic,
            handlers,
        ) in (
            self._handlers.items()
        ):
            self._handlers[
                topic
            ] = [
                handler
                for handler in (
                    handlers
                )
                if (
                    handler.subscription_id
                    != subscription_id
                )
            ]

        logger.warning(
            "Subscriber removed",
            extra={
                "subscription_id": (
                    subscription_id
                )
            },
        )

        return True

    """
    =====================================================
    Execution
    =====================================================
    """

    async def _execute(
        self,
        topic: str,
        callback: Callable[
            [Event],
            Awaitable[None],
        ],
        event: Event,
    ) -> None:
        """
        Execute event callback.
        """

        started = (
            asyncio.get_running_loop().time()
        )

        subscription = (
            self._resolve_handler(
                topic,
                callback,
            )
        )

        if not subscription:
            logger.warning(
                "Missing subscriber handler",
                extra={
                    "topic": topic
                },
            )

            return

        logger.debug(
            "Executing subscriber callback",
            extra={
                "subscription_id": (
                    subscription.subscription_id
                ),
                "topic": topic,
            },
        )

        try:
            await callback(
                event
            )

            duration = (
                asyncio.get_running_loop().time()
                - started
            ) * 1000

            self._results.append(
                SubscriberResult(
                    subscription_id=(
                        subscription.subscription_id
                    ),
                    topic=topic,
                    success=True,
                    processed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    duration_ms=(
                        duration
                    ),
                )
            )

        except Exception as error:
            duration = (
                asyncio.get_running_loop().time()
                - started
            ) * 1000

            subscription.retries += 1

            logger.exception(
                "Subscriber callback failed",
                exc_info=error,
                extra={
                    "subscription_id": (
                        subscription.subscription_id
                    ),
                    "topic": topic,
                },
            )

            self._results.append(
                SubscriberResult(
                    subscription_id=(
                        subscription.subscription_id
                    ),
                    topic=topic,
                    success=False,
                    processed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    duration_ms=(
                        duration
                    ),
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    Handler Resolution
    =====================================================
    """

    def _resolve_handler(
        self,
        topic: str,
        callback: Callable[
            [Event],
            Awaitable[None],
        ],
    ) -> (
        RegisteredHandler | None
    ):
        """
        Resolve registered handler.
        """

        for handler in (
            self._handlers.get(
                topic,
                [],
            )
        ):
            if (
                handler.callback
                == callback
            ):
                return handler

        return None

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
        Disable event handler.
        """

        for handlers in (
            self._handlers.values()
        ):
            for handler in handlers:
                if (
                    handler.subscription_id
                    == subscription_id
                ):
                    handler.enabled = (
                        False
                    )

                    return (
                        self._bus.disable(
                            subscription_id
                        )
                    )

        return False

    def enable(
        self,
        subscription_id: str,
    ) -> bool:
        """
        Enable event handler.
        """

        for handlers in (
            self._handlers.values()
        ):
            for handler in handlers:
                if (
                    handler.subscription_id
                    == subscription_id
                ):
                    handler.enabled = (
                        True
                    )

                    return (
                        self._bus.enable(
                            subscription_id
                        )
                    )

        return False

    """
    =====================================================
    Bulk Registration
    =====================================================
    """

    def register_defaults(
        self,
    ) -> None:
        """
        Register default orchestration handlers.
        """

        self.subscribe(
            EventTopic.EXECUTION_STARTED,
            self._on_execution_started,
        )

        self.subscribe(
            EventTopic.EXECUTION_COMPLETED,
            self._on_execution_completed,
        )

        self.subscribe(
            EventTopic.EXECUTION_FAILED,
            self._on_execution_failed,
        )

        self.subscribe(
            EventTopic.STEP_STARTED,
            self._on_step_started,
        )

        self.subscribe(
            EventTopic.STEP_COMPLETED,
            self._on_step_completed,
        )

        self.subscribe(
            EventTopic.STEP_FAILED,
            self._on_step_failed,
        )

    """
    =====================================================
    Default Handlers
    =====================================================
    """

    async def _on_execution_started(
        self,
        event: Event,
    ) -> None:
        """
        Handle execution start.
        """

        logger.info(
            "Execution started",
            extra=event.payload,
        )

    async def _on_execution_completed(
        self,
        event: Event,
    ) -> None:
        """
        Handle execution completion.
        """

        logger.info(
            "Execution completed",
            extra=event.payload,
        )

    async def _on_execution_failed(
        self,
        event: Event,
    ) -> None:
        """
        Handle execution failure.
        """

        logger.error(
            "Execution failed",
            extra=event.payload,
        )

    async def _on_step_started(
        self,
        event: Event,
    ) -> None:
        """
        Handle step start.
        """

        logger.info(
            "Execution step started",
            extra=event.payload,
        )

    async def _on_step_completed(
        self,
        event: Event,
    ) -> None:
        """
        Handle step completion.
        """

        logger.info(
            "Execution step completed",
            extra=event.payload,
        )

    async def _on_step_failed(
        self,
        event: Event,
    ) -> None:
        """
        Handle step failure.
        """

        logger.error(
            "Execution step failed",
            extra=event.payload,
        )

    """
    =====================================================
    Introspection
    =====================================================
    """

    @property
    def handlers(
        self,
    ) -> dict[
        str,
        list[
            RegisteredHandler
        ],
    ]:
        """
        Retrieve handlers.
        """

        return dict(
            self._handlers
        )

    @property
    def results(
        self,
    ) -> list[
        SubscriberResult
    ]:
        """
        Retrieve execution results.
        """

        return list(
            self._results
        )

    def clear_results(
        self,
    ) -> None:
        """
        Clear subscriber results.
        """

        self._results.clear()

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build subscriber diagnostics.
        """

        successful = len(
            [
                result
                for result in (
                    self._results
                )
                if result.success
            ]
        )

        failed = len(
            [
                result
                for result in (
                    self._results
                )
                if not result.success
            ]
        )

        return {
            "running": (
                self._running
            ),
            "topics": list(
                self._handlers.keys()
            ),
            "handlers": {
                topic: len(
                    handlers
                )
                for (
                    topic,
                    handlers,
                ) in (
                    self._handlers.items()
                )
            },
            "successful_callbacks": (
                successful
            ),
            "failed_callbacks": (
                failed
            ),
        }

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_results(
        self,
    ) -> list[
        dict[str, Any]
    ]:
        """
        Serialize subscriber results.
        """

        return [
            {
                "subscription_id": (
                    result.subscription_id
                ),
                "topic": (
                    result.topic
                ),
                "success": (
                    result.success
                ),
                "processed_at": (
                    result.processed_at.isoformat()
                ),
                "duration_ms": (
                    result.duration_ms
                ),
                "error": (
                    result.error
                ),
            }
            for result in (
                self._results
            )
        ]


"""
=========================================================
Factory
=========================================================
"""


def create_event_subscriber(
) -> EventSubscriber:
    """
    Build orchestration event subscriber.
    """

    return (
        EventSubscriber()
    )