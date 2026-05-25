"""
=========================================================
Realtime Fanout Broadcaster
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

from autocto_realtime_server.handlers.subscribe import (
    SubscriptionManager,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Fanout Strategy
=========================================================
"""


class FanoutStrategy(
    str,
    Enum,
):
    """
    Broadcast fanout strategy.
    """

    ALL = "ALL"

    ROUND_ROBIN = (
        "ROUND_ROBIN"
    )

    SHARDED = "SHARDED"

    TARGETED = (
        "TARGETED"
    )


"""
=========================================================
Broadcast Status
=========================================================
"""


class BroadcastStatus(
    str,
    Enum,
):
    """
    Broadcast lifecycle state.
    """

    PENDING = "PENDING"

    RUNNING = "RUNNING"

    COMPLETED = "COMPLETED"

    PARTIAL = "PARTIAL"

    FAILED = "FAILED"


"""
=========================================================
Broadcast Event
=========================================================
"""


@dataclass(slots=True)
class BroadcastEvent:
    """
    Realtime broadcast event.
    """

    event_id: str

    channel: str

    event: str

    payload: dict[
        str,
        Any,
    ]

    strategy: (
        FanoutStrategy
    )

    created_at: datetime

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Broadcast Result
=========================================================
"""


@dataclass(slots=True)
class BroadcastResult:
    """
    Broadcast execution result.
    """

    event_id: str

    status: BroadcastStatus

    delivered: int

    failed: int

    started_at: datetime

    completed_at: datetime

    error: (
        str | None
    ) = None


"""
=========================================================
Fanout Broadcaster
=========================================================
"""


class FanoutBroadcaster:
    """
    Distributed realtime fanout broadcaster.
    """

    def __init__(
        self,
        *,
        subscriptions: (
            SubscriptionManager
        ),
    ) -> None:
        self._subscriptions = (
            subscriptions
        )

        self._channel_offsets: dict[
            str,
            int,
        ] = defaultdict(
            int
        )

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Broadcasting
    =====================================================
    """

    async def broadcast(
        self,
        *,
        event_id: str,
        channel: str,
        event: str,
        payload: dict[
            str,
            Any,
        ],
        strategy: (
            FanoutStrategy
        ) = (
            FanoutStrategy.ALL
        ),
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> BroadcastResult:
        """
        Execute realtime fanout broadcast.
        """

        started_at = (
            datetime.now(UTC)
        )

        broadcast_event = (
            BroadcastEvent(
                event_id=event_id,
                channel=channel,
                event=event,
                payload=payload,
                strategy=strategy,
                created_at=(
                    started_at
                ),
                metadata=(
                    metadata
                    or {}
                ),
            )
        )

        logger.info(
            "Realtime fanout broadcast started",
            extra={
                "event_id": (
                    event_id
                ),
                "channel": channel,
                "strategy": (
                    strategy.value
                ),
            },
        )

        try:
            delivered = (
                await self._dispatch(
                    broadcast_event
                )
            )

            subscribers = (
                self._subscriptions.subscribers(
                    channel
                )
            )

            failed = max(
                0,
                len(subscribers)
                - delivered,
            )

            status = (
                BroadcastStatus.COMPLETED
            )

            if (
                failed > 0
                and delivered > 0
            ):
                status = (
                    BroadcastStatus.PARTIAL
                )

            elif delivered == 0:
                status = (
                    BroadcastStatus.FAILED
                )

            result = (
                BroadcastResult(
                    event_id=event_id,
                    status=status,
                    delivered=(
                        delivered
                    ),
                    failed=failed,
                    started_at=(
                        started_at
                    ),
                    completed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                )
            )

            logger.info(
                "Realtime fanout broadcast completed",
                extra={
                    "event_id": (
                        event_id
                    ),
                    "delivered": (
                        delivered
                    ),
                    "failed": failed,
                },
            )

            return result

        except Exception as error:
            logger.exception(
                "Realtime fanout broadcast failed",
                exc_info=error,
                extra={
                    "event_id": (
                        event_id
                    )
                },
            )

            return BroadcastResult(
                event_id=event_id,
                status=(
                    BroadcastStatus.FAILED
                ),
                delivered=0,
                failed=0,
                started_at=(
                    started_at
                ),
                completed_at=(
                    datetime.now(
                        UTC
                    )
                ),
                error=str(
                    error
                ),
            )

    """
    =====================================================
    Dispatch
    =====================================================
    """

    async def _dispatch(
        self,
        event: BroadcastEvent,
    ) -> int:
        """
        Dispatch fanout event.
        """

        if (
            event.strategy
            == FanoutStrategy.ALL
        ):
            return (
                await self._broadcast_all(
                    event
                )
            )

        if (
            event.strategy
            == FanoutStrategy.ROUND_ROBIN
        ):
            return (
                await self._broadcast_round_robin(
                    event
                )
            )

        if (
            event.strategy
            == FanoutStrategy.SHARDED
        ):
            return (
                await self._broadcast_sharded(
                    event
                )
            )

        if (
            event.strategy
            == FanoutStrategy.TARGETED
        ):
            return (
                await self._broadcast_targeted(
                    event
                )
            )

        raise ValueError(
            (
                "Unsupported fanout strategy: "
                f"{event.strategy}"
            )
        )

    """
    =====================================================
    Strategies
    =====================================================
    """

    async def _broadcast_all(
        self,
        event: BroadcastEvent,
    ) -> int:
        """
        Broadcast to all subscribers.
        """

        return (
            await self._subscriptions.broadcast(
                channel=(
                    event.channel
                ),
                event=(
                    event.event
                ),
                payload=(
                    event.payload
                ),
            )
        )

    async def _broadcast_round_robin(
        self,
        event: BroadcastEvent,
    ) -> int:
        """
        Broadcast to one subscriber using
        round-robin routing.
        """

        subscribers = (
            self._subscriptions.subscribers(
                event.channel
            )
        )

        if not subscribers:
            return 0

        async with self._lock:
            offset = (
                self._channel_offsets[
                    event.channel
                ]
            )

            subscriber = subscribers[
                offset
                % len(
                    subscribers
                )
            ]

            self._channel_offsets[
                event.channel
            ] += 1

        success = (
            await self._subscriptions.send_to_connection(
                connection_id=(
                    subscriber.connection_id
                ),
                event=(
                    event.event
                ),
                payload=(
                    event.payload
                ),
            )
        )

        return (
            1
            if success
            else 0
        )

    async def _broadcast_sharded(
        self,
        event: BroadcastEvent,
    ) -> int:
        """
        Broadcast to deterministic shard subset.
        """

        subscribers = (
            self._subscriptions.subscribers(
                event.channel
            )
        )

        if not subscribers:
            return 0

        shard_key = (
            event.metadata.get(
                "shard_key",
                event.event_id,
            )
        )

        shard_count = int(
            event.metadata.get(
                "shard_count",
                2,
            )
        )

        shard = (
            hash(
                shard_key
            )
            % shard_count
        )

        delivered = 0

        for (
            index,
            subscriber,
        ) in enumerate(
            subscribers
        ):
            if (
                index
                % shard_count
                != shard
            ):
                continue

            success = (
                await self._subscriptions.send_to_connection(
                    connection_id=(
                        subscriber.connection_id
                    ),
                    event=(
                        event.event
                    ),
                    payload=(
                        event.payload
                    ),
                )
            )

            if success:
                delivered += 1

        return delivered

    async def _broadcast_targeted(
        self,
        event: BroadcastEvent,
    ) -> int:
        """
        Broadcast to explicitly targeted
        connections.
        """

        targets = (
            event.metadata.get(
                "targets",
                [],
            )
        )

        if not targets:
            return 0

        delivered = 0

        for connection_id in (
            targets
        ):
            success = (
                await self._subscriptions.send_to_connection(
                    connection_id=(
                        connection_id
                    ),
                    event=(
                        event.event
                    ),
                    payload=(
                        event.payload
                    ),
                )
            )

            if success:
                delivered += 1

        return delivered

    """
    =====================================================
    Batch Broadcast
    =====================================================
    """

    async def broadcast_batch(
        self,
        events: list[
            BroadcastEvent
        ],
    ) -> list[
        BroadcastResult
    ]:
        """
        Execute batch realtime broadcasts.
        """

        logger.info(
            "Realtime batch fanout started",
            extra={
                "events": (
                    len(events)
                )
            },
        )

        tasks = [
            self.broadcast(
                event_id=(
                    event.event_id
                ),
                channel=(
                    event.channel
                ),
                event=(
                    event.event
                ),
                payload=(
                    event.payload
                ),
                strategy=(
                    event.strategy
                ),
                metadata=(
                    event.metadata
                ),
            )
            for event in events
        ]

        return await asyncio.gather(
            *tasks
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_event(
        self,
        event: BroadcastEvent,
    ) -> dict[str, Any]:
        """
        Serialize broadcast event.
        """

        return {
            "event_id": (
                event.event_id
            ),
            "channel": (
                event.channel
            ),
            "event": (
                event.event
            ),
            "payload": (
                event.payload
            ),
            "strategy": (
                event.strategy.value
            ),
            "created_at": (
                event.created_at.isoformat()
            ),
            "metadata": (
                event.metadata
            ),
        }

    def serialize_result(
        self,
        result: BroadcastResult,
    ) -> dict[str, Any]:
        """
        Serialize broadcast result.
        """

        return {
            "event_id": (
                result.event_id
            ),
            "status": (
                result.status.value
            ),
            "delivered": (
                result.delivered
            ),
            "failed": (
                result.failed
            ),
            "started_at": (
                result.started_at.isoformat()
            ),
            "completed_at": (
                result.completed_at.isoformat()
            ),
            "error": (
                result.error
            ),
        }

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build broadcaster diagnostics.
        """

        return {
            "channels": list(
                self._channel_offsets.keys()
            ),
            "round_robin_offsets": dict(
                self._channel_offsets
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_fanout_broadcaster(
    *,
    subscriptions: (
        SubscriptionManager
    ),
) -> FanoutBroadcaster:
    """
    Build realtime fanout broadcaster.
    """

    return FanoutBroadcaster(
        subscriptions=(
            subscriptions
        )
    )