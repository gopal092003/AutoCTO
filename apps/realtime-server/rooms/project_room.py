"""
=========================================================
Realtime Project Room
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
Project Room Status
=========================================================
"""


class ProjectRoomStatus(
    str,
    Enum,
):
    """
    Project room lifecycle.
    """

    ACTIVE = "ACTIVE"

    IDLE = "IDLE"

    CLOSED = "CLOSED"


"""
=========================================================
Project Event Type
=========================================================
"""


class ProjectEventType(
    str,
    Enum,
):
    """
    Project realtime event types.
    """

    PROJECT_UPDATED = (
        "PROJECT_UPDATED"
    )

    WORKFLOW_STARTED = (
        "WORKFLOW_STARTED"
    )

    WORKFLOW_COMPLETED = (
        "WORKFLOW_COMPLETED"
    )

    WORKFLOW_FAILED = (
        "WORKFLOW_FAILED"
    )

    DEPLOYMENT_STARTED = (
        "DEPLOYMENT_STARTED"
    )

    DEPLOYMENT_COMPLETED = (
        "DEPLOYMENT_COMPLETED"
    )

    DEPLOYMENT_FAILED = (
        "DEPLOYMENT_FAILED"
    )

    AGENT_ACTIVITY = (
        "AGENT_ACTIVITY"
    )

    USER_JOINED = (
        "USER_JOINED"
    )

    USER_LEFT = (
        "USER_LEFT"
    )

    MESSAGE = "MESSAGE"


"""
=========================================================
Project Room Member
=========================================================
"""


@dataclass(slots=True)
class ProjectRoomMember:
    """
    Active project room member.
    """

    connection_id: str

    user_id: str

    joined_at: datetime

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Project Room
=========================================================
"""


@dataclass(slots=True)
class ProjectRoom:
    """
    Realtime collaborative project room.
    """

    project_id: str

    created_at: datetime

    updated_at: datetime

    status: ProjectRoomStatus

    metadata: dict[
        str,
        Any,
    ]

    members: dict[
        str,
        ProjectRoomMember,
    ]


"""
=========================================================
Project Room Manager
=========================================================
"""


class ProjectRoomManager:
    """
    Project-based realtime collaboration manager.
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

        self._rooms: dict[
            str,
            ProjectRoom,
        ] = {}

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Room Management
    =====================================================
    """

    async def create_room(
        self,
        *,
        project_id: str,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> ProjectRoom:
        """
        Create realtime project room.
        """

        async with self._lock:
            existing = (
                self._rooms.get(
                    project_id
                )
            )

            if existing:
                return existing

            room = ProjectRoom(
                project_id=(
                    project_id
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
                    ProjectRoomStatus.ACTIVE
                ),
                metadata=(
                    metadata
                    or {}
                ),
                members={},
            )

            self._rooms[
                project_id
            ] = room

        logger.info(
            "Realtime project room created",
            extra={
                "project_id": (
                    project_id
                )
            },
        )

        return room

    async def close_room(
        self,
        project_id: str,
    ) -> bool:
        """
        Close project room.
        """

        async with self._lock:
            room = (
                self._rooms.get(
                    project_id
                )
            )

            if not room:
                return False

            room.status = (
                ProjectRoomStatus.CLOSED
            )

            room.updated_at = (
                datetime.now(
                    UTC
                )
            )

        logger.warning(
            "Realtime project room closed",
            extra={
                "project_id": (
                    project_id
                )
            },
        )

        return True

    """
    =====================================================
    Membership
    =====================================================
    """

    async def join(
        self,
        *,
        project_id: str,
        connection_id: str,
        user_id: str,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> bool:
        """
        Join realtime project room.
        """

        room = (
            self._rooms.get(
                project_id
            )
        )

        if not room:
            room = (
                await self.create_room(
                    project_id=(
                        project_id
                    )
                )
            )

        member = (
            ProjectRoomMember(
                connection_id=(
                    connection_id
                ),
                user_id=user_id,
                joined_at=(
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
            room.members[
                connection_id
            ] = member

            room.updated_at = (
                datetime.now(
                    UTC
                )
            )

        logger.info(
            "Realtime project room joined",
            extra={
                "project_id": (
                    project_id
                ),
                "user_id": user_id,
            },
        )

        await self.publish_event(
            project_id=project_id,
            event=(
                ProjectEventType.USER_JOINED
            ),
            payload={
                "user_id": user_id,
                "connection_id": (
                    connection_id
                ),
            },
        )

        return True

    async def leave(
        self,
        *,
        project_id: str,
        connection_id: str,
    ) -> bool:
        """
        Leave realtime project room.
        """

        room = (
            self._rooms.get(
                project_id
            )
        )

        if not room:
            return False

        async with self._lock:
            member = (
                room.members.pop(
                    connection_id,
                    None,
                )
            )

            room.updated_at = (
                datetime.now(
                    UTC
                )
            )

            if not room.members:
                room.status = (
                    ProjectRoomStatus.IDLE
                )

        if not member:
            return False

        logger.info(
            "Realtime project room left",
            extra={
                "project_id": (
                    project_id
                ),
                "user_id": (
                    member.user_id
                ),
            },
        )

        await self.publish_event(
            project_id=project_id,
            event=(
                ProjectEventType.USER_LEFT
            ),
            payload={
                "user_id": (
                    member.user_id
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

    async def publish_event(
        self,
        *,
        project_id: str,
        event: (
            ProjectEventType
        ),
        payload: dict[
            str,
            Any,
        ],
    ) -> int:
        """
        Publish realtime room event.
        """

        channel = (
            self._channel(
                project_id
            )
        )

        message = {
            "project_id": (
                project_id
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

        logger.info(
            "Realtime project event published",
            extra={
                "project_id": (
                    project_id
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
    Workflow Events
    =====================================================
    """

    async def workflow_started(
        self,
        *,
        project_id: str,
        workflow_id: str,
        execution_id: str,
    ) -> None:
        """
        Broadcast workflow started event.
        """

        await self.publish_event(
            project_id=project_id,
            event=(
                ProjectEventType.WORKFLOW_STARTED
            ),
            payload={
                "workflow_id": (
                    workflow_id
                ),
                "execution_id": (
                    execution_id
                ),
                "status": "RUNNING",
            },
        )

    async def workflow_completed(
        self,
        *,
        project_id: str,
        workflow_id: str,
        execution_id: str,
        outputs: dict[
            str,
            Any,
        ],
    ) -> None:
        """
        Broadcast workflow completion.
        """

        await self.publish_event(
            project_id=project_id,
            event=(
                ProjectEventType.WORKFLOW_COMPLETED
            ),
            payload={
                "workflow_id": (
                    workflow_id
                ),
                "execution_id": (
                    execution_id
                ),
                "status": "COMPLETED",
                "outputs": outputs,
            },
        )

    async def deployment_completed(
        self,
        *,
        project_id: str,
        deployment_id: str,
        environment: str,
    ) -> None:
        """
        Broadcast deployment completion.
        """

        await self.publish_event(
            project_id=project_id,
            event=(
                ProjectEventType.DEPLOYMENT_COMPLETED
            ),
            payload={
                "deployment_id": (
                    deployment_id
                ),
                "environment": (
                    environment
                ),
                "status": "DEPLOYED",
            },
        )

    """
    =====================================================
    Queries
    =====================================================
    """

    def room(
        self,
        project_id: str,
    ) -> (
        ProjectRoom
        | None
    ):
        """
        Retrieve project room.
        """

        return self._rooms.get(
            project_id
        )

    def members(
        self,
        project_id: str,
    ) -> list[
        ProjectRoomMember
    ]:
        """
        Retrieve project room members.
        """

        room = (
            self._rooms.get(
                project_id
            )
        )

        if not room:
            return []

        return list(
            room.members.values()
        )

    def active_rooms(
        self,
    ) -> list[
        ProjectRoom
    ]:
        """
        Retrieve active project rooms.
        """

        return [
            room
            for room in (
                self._rooms.values()
            )
            if (
                room.status
                == ProjectRoomStatus.ACTIVE
            )
        ]

    """
    =====================================================
    Utilities
    =====================================================
    """

    def _channel(
        self,
        project_id: str,
    ) -> str:
        """
        Build room channel name.
        """

        return (
            f"project:"
            f"{project_id}"
        )

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def cleanup_idle_rooms(
        self,
    ) -> int:
        """
        Cleanup idle rooms.
        """

        idle_rooms = [
            room.project_id
            for room in (
                self._rooms.values()
            )
            if (
                room.status
                == ProjectRoomStatus.IDLE
            )
        ]

        async with self._lock:
            for project_id in (
                idle_rooms
            ):
                self._rooms.pop(
                    project_id,
                    None,
                )

        logger.info(
            "Realtime idle rooms cleaned",
            extra={
                "removed": (
                    len(
                        idle_rooms
                    )
                )
            },
        )

        return len(
            idle_rooms
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_room(
        self,
        room: ProjectRoom,
    ) -> dict[str, Any]:
        """
        Serialize project room.
        """

        return {
            "project_id": (
                room.project_id
            ),
            "created_at": (
                room.created_at.isoformat()
            ),
            "updated_at": (
                room.updated_at.isoformat()
            ),
            "status": (
                room.status.value
            ),
            "metadata": (
                room.metadata
            ),
            "members": [
                {
                    "connection_id": (
                        member.connection_id
                    ),
                    "user_id": (
                        member.user_id
                    ),
                    "joined_at": (
                        member.joined_at.isoformat()
                    ),
                    "metadata": (
                        member.metadata
                    ),
                }
                for member in (
                    room.members.values()
                )
            ],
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
        Build realtime diagnostics.
        """

        return {
            "rooms": (
                len(
                    self._rooms
                )
            ),
            "active_rooms": (
                len(
                    self.active_rooms()
                )
            ),
            "members": sum(
                len(
                    room.members
                )
                for room in (
                    self._rooms.values()
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_project_room_manager(
    *,
    subscriptions: (
        SubscriptionManager
    ),
) -> (
    ProjectRoomManager
):
    """
    Build project room manager.
    """

    return (
        ProjectRoomManager(
            subscriptions=(
                subscriptions
            )
        )
    )