"""
=========================================================
Realtime Subscription Handler
=========================================================
"""

from __future__ import annotations

import asyncio
import json
import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

from fastapi import WebSocket
from fastapi import WebSocketDisconnect


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Subscription Status
=========================================================
"""


class SubscriptionStatus(
    str,
    Enum,
):
    """
    Subscription lifecycle state.
    """

    ACTIVE = "ACTIVE"

    DISCONNECTED = (
        "DISCONNECTED"
    )

    CLOSED = "CLOSED"


"""
=========================================================
Subscription
=========================================================
"""


@dataclass(slots=True)
class Subscription:
    """
    Websocket channel subscription.
    """

    connection_id: str

    channel: str

    websocket: WebSocket

    subscribed_at: datetime

    metadata: dict[
        str,
        Any,
    ]

    status: (
        SubscriptionStatus
    ) = (
        SubscriptionStatus.ACTIVE
    )


"""
=========================================================
Realtime Subscription Manager
=========================================================
"""


class SubscriptionManager:
    """
    Channel-based realtime subscription manager.
    """

    def __init__(
        self,
    ) -> None:
        self._subscriptions: dict[
            str,
            list[Subscription],
        ] = defaultdict(
            list
        )

        self._connections: dict[
            str,
            Subscription,
        ] = {}

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Connection Management
    =====================================================
    """

    async def connect(
        self,
        *,
        connection_id: str,
        channel: str,
        websocket: WebSocket,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> Subscription:
        """
        Register websocket subscription.
        """

        await websocket.accept()

        subscription = (
            Subscription(
                connection_id=(
                    connection_id
                ),
                channel=channel,
                websocket=websocket,
                subscribed_at=(
                    datetime.now(
                        UTC
                    )
                ),
                metadata=(
                    metadata
                    or {}
                ),
            )
        )

        async with self._lock:
            self._subscriptions[
                channel
            ].append(
                subscription
            )

            self._connections[
                connection_id
            ] = subscription

        logger.info(
            "Realtime subscription established",
            extra={
                "connection_id": (
                    connection_id
                ),
                "channel": channel,
            },
        )

        return subscription

    async def disconnect(
        self,
        connection_id: str,
    ) -> bool:
        """
        Disconnect websocket subscription.
        """

        async with self._lock:
            subscription = (
                self._connections.get(
                    connection_id
                )
            )

            if not subscription:
                return False

            subscription.status = (
                SubscriptionStatus.DISCONNECTED
            )

            if (
                subscription.channel
                in self._subscriptions
            ):
                self._subscriptions[
                    subscription.channel
                ] = [
                    item
                    for item in (
                        self._subscriptions[
                            subscription.channel
                        ]
                    )
                    if (
                        item.connection_id
                        != connection_id
                    )
                ]

            self._connections.pop(
                connection_id,
                None,
            )

        try:
            await (
                subscription.websocket.close()
            )

        except RuntimeError:
            logger.warning(
                "Websocket already closed",
                extra={
                    "connection_id": (
                        connection_id
                    )
                },
            )

        logger.info(
            "Realtime subscription disconnected",
            extra={
                "connection_id": (
                    connection_id
                ),
                "channel": (
                    subscription.channel
                ),
            },
        )

        return True

    """
    =====================================================
    Broadcasting
    =====================================================
    """

    async def broadcast(
        self,
        *,
        channel: str,
        event: str,
        payload: dict[
            str,
            Any,
        ],
    ) -> int:
        """
        Broadcast event to channel subscribers.
        """

        subscriptions = (
            self._subscriptions.get(
                channel,
                [],
            )
        )

        if not subscriptions:
            logger.debug(
                "No subscribers for channel",
                extra={
                    "channel": channel
                },
            )

            return 0

        message = {
            "event": event,
            "channel": channel,
            "payload": payload,
            "timestamp": (
                datetime.now(
                    UTC
                ).isoformat()
            ),
        }

        disconnected: list[
            str
        ] = []

        delivered = 0

        for subscription in (
            subscriptions
        ):
            try:
                await (
                    subscription.websocket.send_text(
                        json.dumps(
                            message
                        )
                    )
                )

                delivered += 1

            except (
                RuntimeError,
                WebSocketDisconnect,
            ):
                disconnected.append(
                    subscription.connection_id
                )

            except Exception as error:
                logger.exception(
                    "Realtime broadcast failed",
                    exc_info=error,
                    extra={
                        "connection_id": (
                            subscription.connection_id
                        )
                    },
                )

                disconnected.append(
                    subscription.connection_id
                )

        for connection_id in (
            disconnected
        ):
            await self.disconnect(
                connection_id
            )

        logger.info(
            "Realtime event broadcasted",
            extra={
                "channel": channel,
                "event": event,
                "delivered": delivered,
            },
        )

        return delivered

    async def send_to_connection(
        self,
        *,
        connection_id: str,
        event: str,
        payload: dict[
            str,
            Any,
        ],
    ) -> bool:
        """
        Send event to a single connection.
        """

        subscription = (
            self._connections.get(
                connection_id
            )
        )

        if not subscription:
            return False

        message = {
            "event": event,
            "channel": (
                subscription.channel
            ),
            "payload": payload,
            "timestamp": (
                datetime.now(
                    UTC
                ).isoformat()
            ),
        }

        try:
            await (
                subscription.websocket.send_text(
                    json.dumps(
                        message
                    )
                )
            )

            return True

        except Exception as error:
            logger.exception(
                "Realtime direct send failed",
                exc_info=error,
                extra={
                    "connection_id": (
                        connection_id
                    )
                },
            )

            await self.disconnect(
                connection_id
            )

            return False

    """
    =====================================================
    Subscription Queries
    =====================================================
    """

    def subscribers(
        self,
        channel: str,
    ) -> list[
        Subscription
    ]:
        """
        Retrieve channel subscribers.
        """

        return list(
            self._subscriptions.get(
                channel,
                [],
            )
        )

    def channels(
        self,
    ) -> list[str]:
        """
        Retrieve active channels.
        """

        return list(
            self._subscriptions.keys()
        )

    def active_connections(
        self,
    ) -> int:
        """
        Retrieve active connection count.
        """

        return len(
            self._connections
        )

    """
    =====================================================
    Message Loop
    =====================================================
    """

    async def receive_loop(
        self,
        connection_id: str,
    ) -> None:
        """
        Receive websocket messages continuously.
        """

        subscription = (
            self._connections.get(
                connection_id
            )
        )

        if not subscription:
            return

        websocket = (
            subscription.websocket
        )

        try:
            while True:
                message = (
                    await websocket.receive_text()
                )

                logger.debug(
                    "Realtime message received",
                    extra={
                        "connection_id": (
                            connection_id
                        ),
                        "channel": (
                            subscription.channel
                        ),
                    },
                )

                await self.handle_message(
                    connection_id=(
                        connection_id
                    ),
                    raw_message=message,
                )

        except WebSocketDisconnect:
            logger.warning(
                "Realtime websocket disconnected",
                extra={
                    "connection_id": (
                        connection_id
                    )
                },
            )

        except Exception as error:
            logger.exception(
                "Realtime receive loop failed",
                exc_info=error,
                extra={
                    "connection_id": (
                        connection_id
                    )
                },
            )

        finally:
            await self.disconnect(
                connection_id
            )

    """
    =====================================================
    Message Handling
    =====================================================
    """

    async def handle_message(
        self,
        *,
        connection_id: str,
        raw_message: str,
    ) -> None:
        """
        Handle inbound websocket message.
        """

        try:
            message = json.loads(
                raw_message
            )

        except json.JSONDecodeError:
            logger.warning(
                "Invalid realtime payload",
                extra={
                    "connection_id": (
                        connection_id
                    )
                },
            )

            return

        event = message.get(
            "event"
        )

        payload = message.get(
            "payload",
            {},
        )

        logger.debug(
            "Realtime event handled",
            extra={
                "connection_id": (
                    connection_id
                ),
                "event": event,
            },
        )

        if event == "ping":
            await self.send_to_connection(
                connection_id=(
                    connection_id
                ),
                event="pong",
                payload={
                    "ok": True
                },
            )

        elif event == "echo":
            await self.send_to_connection(
                connection_id=(
                    connection_id
                ),
                event="echo",
                payload=payload,
            )

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def shutdown(
        self,
    ) -> None:
        """
        Shutdown all active connections.
        """

        logger.warning(
            "Shutting down realtime subscriptions"
        )

        connections = list(
            self._connections.keys()
        )

        for connection_id in (
            connections
        ):
            await self.disconnect(
                connection_id
            )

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
            "channels": (
                self.channels()
            ),
            "channel_count": (
                len(
                    self._subscriptions
                )
            ),
            "connections": (
                self.active_connections()
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_subscription_manager(
) -> SubscriptionManager:
    """
    Build realtime subscription manager.
    """

    return (
        SubscriptionManager()
    )