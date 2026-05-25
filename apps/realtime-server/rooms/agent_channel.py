"""
=========================================================
Realtime Agent Channel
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

from autocto_realtime_server.handlers.subscribe import (
    SubscriptionManager,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Agent Channel Status
=========================================================
"""


class AgentChannelStatus(
    str,
    Enum,
):
    """
    Agent channel lifecycle.
    """

    ACTIVE = "ACTIVE"

    IDLE = "IDLE"

    DISCONNECTED = (
        "DISCONNECTED"
    )


"""
=========================================================
Agent Event Type
=========================================================
"""


class AgentEventType(
    str,
    Enum,
):
    """
    Agent realtime event types.
    """

    AGENT_STARTED = (
        "AGENT_STARTED"
    )

    AGENT_STOPPED = (
        "AGENT_STOPPED"
    )

    AGENT_PROGRESS = (
        "AGENT_PROGRESS"
    )

    AGENT_COMPLETED = (
        "AGENT_COMPLETED"
    )

    AGENT_FAILED = (
        "AGENT_FAILED"
    )

    AGENT_LOG = (
        "AGENT_LOG"
    )

    TOOL_EXECUTION = (
        "TOOL_EXECUTION"
    )

    TOOL_COMPLETED = (
        "TOOL_COMPLETED"
    )

    TOOL_FAILED = (
        "TOOL_FAILED"
    )

    TOKEN_STREAM = (
        "TOKEN_STREAM"
    )

    HEARTBEAT = (
        "HEARTBEAT"
    )


"""
=========================================================
Agent Session
=========================================================
"""


@dataclass(slots=True)
class AgentSession:
    """
    Active realtime agent session.
    """

    agent_id: str

    execution_id: str

    created_at: datetime

    updated_at: datetime

    status: AgentChannelStatus

    metadata: dict[
        str,
        Any,
    ]

    subscribers: set[
        str
    ]


"""
=========================================================
Agent Channel Manager
=========================================================
"""


class AgentChannelManager:
    """
    Realtime agent event channel manager.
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

        self._sessions: dict[
            str,
            AgentSession,
        ] = {}

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Session Management
    =====================================================
    """

    async def create_session(
        self,
        *,
        agent_id: str,
        execution_id: str,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> AgentSession:
        """
        Create realtime agent session.
        """

        session_key = (
            self._session_key(
                agent_id,
                execution_id,
            )
        )

        async with self._lock:
            existing = (
                self._sessions.get(
                    session_key
                )
            )

            if existing:
                return existing

            session = AgentSession(
                agent_id=agent_id,
                execution_id=(
                    execution_id
                ),
                created_at=(
                    datetime.now(
                        UTC
                    )
                ),
                updated_at=(
                    datetime.now(
                        UTC
                    )
                ),
                status=(
                    AgentChannelStatus.ACTIVE
                ),
                metadata=(
                    metadata
                    or {}
                ),
                subscribers=set(),
            )

            self._sessions[
                session_key
            ] = session

        logger.info(
            "Realtime agent session created",
            extra={
                "agent_id": (
                    agent_id
                ),
                "execution_id": (
                    execution_id
                ),
            },
        )

        return session

    async def close_session(
        self,
        *,
        agent_id: str,
        execution_id: str,
    ) -> bool:
        """
        Close realtime agent session.
        """

        session_key = (
            self._session_key(
                agent_id,
                execution_id,
            )
        )

        async with self._lock:
            session = (
                self._sessions.get(
                    session_key
                )
            )

            if not session:
                return False

            session.status = (
                AgentChannelStatus.DISCONNECTED
            )

            session.updated_at = (
                datetime.now(
                    UTC
                )
            )

        logger.warning(
            "Realtime agent session closed",
            extra={
                "agent_id": (
                    agent_id
                ),
                "execution_id": (
                    execution_id
                ),
            },
        )

        return True

    """
    =====================================================
    Subscribers
    =====================================================
    """

    async def subscribe(
        self,
        *,
        agent_id: str,
        execution_id: str,
        connection_id: str,
    ) -> bool:
        """
        Subscribe connection to agent channel.
        """

        session = (
            await self.create_session(
                agent_id=agent_id,
                execution_id=(
                    execution_id
                ),
            )
        )

        async with self._lock:
            session.subscribers.add(
                connection_id
            )

            session.updated_at = (
                datetime.now(
                    UTC
                )
            )

        logger.info(
            "Realtime agent subscriber added",
            extra={
                "agent_id": (
                    agent_id
                ),
                "execution_id": (
                    execution_id
                ),
                "connection_id": (
                    connection_id
                ),
            },
        )

        return True

    async def unsubscribe(
        self,
        *,
        agent_id: str,
        execution_id: str,
        connection_id: str,
    ) -> bool:
        """
        Remove subscriber from agent channel.
        """

        session_key = (
            self._session_key(
                agent_id,
                execution_id,
            )
        )

        session = (
            self._sessions.get(
                session_key
            )
        )

        if not session:
            return False

        async with self._lock:
            session.subscribers.discard(
                connection_id
            )

            session.updated_at = (
                datetime.now(
                    UTC
                )
            )

            if not (
                session.subscribers
            ):
                session.status = (
                    AgentChannelStatus.IDLE
                )

        logger.info(
            "Realtime agent subscriber removed",
            extra={
                "agent_id": (
                    agent_id
                ),
                "execution_id": (
                    execution_id
                ),
                "connection_id": (
                    connection_id
                ),
            },
        )

        return True

    """
    =====================================================
    Event Publishing
    =====================================================
    """

    async def publish(
        self,
        *,
        agent_id: str,
        execution_id: str,
        event: AgentEventType,
        payload: dict[
            str,
            Any,
        ],
    ) -> int:
        """
        Publish realtime agent event.
        """

        channel = self._channel(
            agent_id,
            execution_id,
        )

        message = {
            "agent_id": (
                agent_id
            ),
            "execution_id": (
                execution_id
            ),
            "event_type": (
                event.value
            ),
            "payload": payload,
            "timestamp": (
                datetime.now(
                    UTC
                ).isoformat()
            ),
        }

        delivered = (
            await self._subscriptions.broadcast(
                channel=channel,
                event=(
                    event.value
                ),
                payload=message,
            )
        )

        logger.debug(
            "Realtime agent event published",
            extra={
                "agent_id": (
                    agent_id
                ),
                "execution_id": (
                    execution_id
                ),
                "event": (
                    event.value
                ),
                "delivered": (
                    delivered
                ),
            },
        )

        return delivered

    """
    =====================================================
    High-Level Events
    =====================================================
    """

    async def agent_started(
        self,
        *,
        agent_id: str,
        execution_id: str,
    ) -> None:
        """
        Publish agent started event.
        """

        await self.publish(
            agent_id=agent_id,
            execution_id=(
                execution_id
            ),
            event=(
                AgentEventType.AGENT_STARTED
            ),
            payload={
                "status": "RUNNING"
            },
        )

    async def agent_progress(
        self,
        *,
        agent_id: str,
        execution_id: str,
        progress: float,
        message: str,
    ) -> None:
        """
        Publish agent progress event.
        """

        await self.publish(
            agent_id=agent_id,
            execution_id=(
                execution_id
            ),
            event=(
                AgentEventType.AGENT_PROGRESS
            ),
            payload={
                "progress": (
                    progress
                ),
                "message": (
                    message
                ),
            },
        )

    async def token_stream(
        self,
        *,
        agent_id: str,
        execution_id: str,
        token: str,
    ) -> None:
        """
        Stream realtime token output.
        """

        await self.publish(
            agent_id=agent_id,
            execution_id=(
                execution_id
            ),
            event=(
                AgentEventType.TOKEN_STREAM
            ),
            payload={
                "token": token
            },
        )

    async def tool_execution(
        self,
        *,
        agent_id: str,
        execution_id: str,
        tool: str,
        status: str,
    ) -> None:
        """
        Publish tool execution event.
        """

        await self.publish(
            agent_id=agent_id,
            execution_id=(
                execution_id
            ),
            event=(
                AgentEventType.TOOL_EXECUTION
            ),
            payload={
                "tool": tool,
                "status": status,
            },
        )

    async def agent_completed(
        self,
        *,
        agent_id: str,
        execution_id: str,
        output: Any,
    ) -> None:
        """
        Publish completion event.
        """

        await self.publish(
            agent_id=agent_id,
            execution_id=(
                execution_id
            ),
            event=(
                AgentEventType.AGENT_COMPLETED
            ),
            payload={
                "status": "COMPLETED",
                "output": output,
            },
        )

    async def agent_failed(
        self,
        *,
        agent_id: str,
        execution_id: str,
        error: str,
    ) -> None:
        """
        Publish failure event.
        """

        await self.publish(
            agent_id=agent_id,
            execution_id=(
                execution_id
            ),
            event=(
                AgentEventType.AGENT_FAILED
            ),
            payload={
                "status": "FAILED",
                "error": error,
            },
        )

    """
    =====================================================
    Queries
    =====================================================
    """

    def session(
        self,
        *,
        agent_id: str,
        execution_id: str,
    ) -> (
        AgentSession
        | None
    ):
        """
        Retrieve agent session.
        """

        return self._sessions.get(
            self._session_key(
                agent_id,
                execution_id,
            )
        )

    def active_sessions(
        self,
    ) -> list[
        AgentSession
    ]:
        """
        Retrieve active sessions.
        """

        return [
            session
            for session in (
                self._sessions.values()
            )
            if (
                session.status
                == AgentChannelStatus.ACTIVE
            )
        ]

    """
    =====================================================
    Utilities
    =====================================================
    """

    def _channel(
        self,
        agent_id: str,
        execution_id: str,
    ) -> str:
        """
        Build realtime channel name.
        """

        return (
            f"agent:"
            f"{agent_id}:"
            f"{execution_id}"
        )

    def _session_key(
        self,
        agent_id: str,
        execution_id: str,
    ) -> str:
        """
        Build session key.
        """

        return (
            f"{agent_id}:"
            f"{execution_id}"
        )

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def cleanup_idle_sessions(
        self,
    ) -> int:
        """
        Cleanup idle sessions.
        """

        idle = [
            key
            for (
                key,
                session,
            ) in self._sessions.items()
            if (
                session.status
                == AgentChannelStatus.IDLE
            )
        ]

        async with self._lock:
            for key in idle:
                self._sessions.pop(
                    key,
                    None,
                )

        logger.info(
            "Realtime idle agent sessions cleaned",
            extra={
                "removed": (
                    len(idle)
                )
            },
        )

        return len(
            idle
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
        session: AgentSession,
    ) -> dict[str, Any]:
        """
        Serialize agent session.
        """

        return {
            "agent_id": (
                session.agent_id
            ),
            "execution_id": (
                session.execution_id
            ),
            "created_at": (
                session.created_at.isoformat()
            ),
            "updated_at": (
                session.updated_at.isoformat()
            ),
            "status": (
                session.status.value
            ),
            "metadata": (
                session.metadata
            ),
            "subscribers": list(
                session.subscribers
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
        Build runtime diagnostics.
        """

        return {
            "sessions": (
                len(
                    self._sessions
                )
            ),
            "active_sessions": (
                len(
                    self.active_sessions()
                )
            ),
            "subscribers": sum(
                len(
                    session.subscribers
                )
                for session in (
                    self._sessions.values()
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_agent_channel_manager(
    *,
    subscriptions: (
        SubscriptionManager
    ),
) -> (
    AgentChannelManager
):
    """
    Build realtime agent channel manager.
    """

    return (
        AgentChannelManager(
            subscriptions=(
                subscriptions
            )
        )
    )