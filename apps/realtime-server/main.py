"""
=========================================================
AutoCTO Realtime Server
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
import signal
import uuid
from contextlib import asynccontextmanager
from typing import Any

import uvicorn
from fastapi import FastAPI
from fastapi import WebSocket
from fastapi import WebSocketDisconnect
from fastapi import status
from fastapi.responses import JSONResponse

from autocto_realtime_server.broadcaster.fanout import (
    FanoutStrategy,
)
from autocto_realtime_server.broadcaster.fanout import (
    create_fanout_broadcaster,
)
from autocto_realtime_server.handlers.ack import (
    create_ack_manager,
)
from autocto_realtime_server.handlers.ping import (
    create_ping_manager,
)
from autocto_realtime_server.handlers.subscribe import (
    create_subscription_manager,
)
from autocto_realtime_server.rooms.agent_channel import (
    AgentEventType,
)
from autocto_realtime_server.rooms.agent_channel import (
    create_agent_channel_manager,
)
from autocto_realtime_server.rooms.project_room import (
    ProjectEventType,
)
from autocto_realtime_server.rooms.project_room import (
    create_project_room_manager,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s "
        "%(levelname)s "
        "%(name)s "
        "%(message)s"
    ),
)

logger = logging.getLogger(
    __name__
)


"""
=========================================================
Application State
=========================================================
"""


class RealtimeState:
    """
    Shared realtime runtime state.
    """

    def __init__(
        self,
    ) -> None:
        self.subscriptions = (
            create_subscription_manager()
        )

        self.acks = (
            create_ack_manager()
        )

        self.pings = (
            create_ping_manager()
        )

        self.project_rooms = (
            create_project_room_manager(
                subscriptions=(
                    self.subscriptions
                )
            )
        )

        self.agent_channels = (
            create_agent_channel_manager(
                subscriptions=(
                    self.subscriptions
                )
            )
        )

        self.broadcaster = (
            create_fanout_broadcaster(
                subscriptions=(
                    self.subscriptions
                )
            )
        )

        self.background_tasks: list[
            asyncio.Task[
                Any
            ]
        ] = []


state = RealtimeState()


"""
=========================================================
Lifecycle
=========================================================
"""


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    """
    FastAPI lifespan lifecycle.
    """

    logger.info(
        "Starting realtime server"
    )

    monitor_task = (
        asyncio.create_task(
            state.pings.monitor_loop()
        )
    )

    state.background_tasks.append(
        monitor_task
    )

    def _shutdown(
        *_: Any,
    ) -> None:
        logger.warning(
            "Realtime shutdown signal received"
        )

        for task in (
            state.background_tasks
        ):
            task.cancel()

    signal.signal(
        signal.SIGINT,
        _shutdown,
    )

    signal.signal(
        signal.SIGTERM,
        _shutdown,
    )

    app.state.runtime = state

    yield

    logger.warning(
        "Stopping realtime server"
    )

    for task in (
        state.background_tasks
    ):
        task.cancel()

    await state.subscriptions.shutdown()


"""
=========================================================
Application
=========================================================
"""


app = FastAPI(
    title=(
        "AutoCTO "
        "Realtime Server"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


"""
=========================================================
Health
=========================================================
"""


@app.get(
    "/health"
)
async def health(
) -> dict[str, Any]:
    """
    Realtime health endpoint.
    """

    return {
        "status": "healthy",
        "service": (
            "realtime-server"
        ),
        "connections": (
            state.subscriptions.active_connections()
        ),
        "rooms": (
            state.project_rooms.snapshot()
        ),
        "agents": (
            state.agent_channels.snapshot()
        ),
    }


"""
=========================================================
Diagnostics
=========================================================
"""


@app.get(
    "/v1/diagnostics"
)
async def diagnostics(
) -> dict[str, Any]:
    """
    Runtime diagnostics endpoint.
    """

    return {
        "subscriptions": (
            state.subscriptions.snapshot()
        ),
        "acks": (
            state.acks.snapshot()
        ),
        "pings": (
            state.pings.snapshot()
        ),
        "rooms": (
            state.project_rooms.snapshot()
        ),
        "agents": (
            state.agent_channels.snapshot()
        ),
        "fanout": (
            state.broadcaster.snapshot()
        ),
    }


"""
=========================================================
Project Rooms
=========================================================
"""


@app.post(
    "/v1/projects/{project_id}/events"
)
async def publish_project_event(
    project_id: str,
    payload: dict[
        str,
        Any,
    ],
) -> JSONResponse:
    """
    Publish project room event.
    """

    event = ProjectEventType(
        payload[
            "event"
        ]
    )

    delivered = (
        await state.project_rooms.publish_event(
            project_id=project_id,
            event=event,
            payload=(
                payload.get(
                    "payload",
                    {},
                )
            ),
        )
    )

    return JSONResponse(
        status_code=(
            status.HTTP_200_OK
        ),
        content={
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


"""
=========================================================
Agent Events
=========================================================
"""


@app.post(
    (
        "/v1/agents/"
        "{agent_id}/"
        "{execution_id}/events"
    )
)
async def publish_agent_event(
    agent_id: str,
    execution_id: str,
    payload: dict[
        str,
        Any,
    ],
) -> JSONResponse:
    """
    Publish realtime agent event.
    """

    event = AgentEventType(
        payload[
            "event"
        ]
    )

    delivered = (
        await state.agent_channels.publish(
            agent_id=agent_id,
            execution_id=(
                execution_id
            ),
            event=event,
            payload=(
                payload.get(
                    "payload",
                    {},
                )
            ),
        )
    )

    return JSONResponse(
        status_code=(
            status.HTTP_200_OK
        ),
        content={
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


"""
=========================================================
Fanout Broadcast
=========================================================
"""


@app.post(
    "/v1/broadcast"
)
async def broadcast(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Execute realtime fanout broadcast.
    """

    event_id = (
        payload.get(
            "event_id"
        )
        or str(
            uuid.uuid4()
        )
    )

    strategy = (
        FanoutStrategy(
            payload.get(
                "strategy",
                "ALL",
            )
        )
    )

    result = (
        await state.broadcaster.broadcast(
            event_id=event_id,
            channel=(
                payload[
                    "channel"
                ]
            ),
            event=(
                payload[
                    "event"
                ]
            ),
            payload=(
                payload.get(
                    "payload",
                    {},
                )
            ),
            strategy=strategy,
            metadata=(
                payload.get(
                    "metadata",
                    {},
                )
            ),
        )
    )

    return (
        state.broadcaster.serialize_result(
            result
        )
    )


"""
=========================================================
Websocket Endpoint
=========================================================
"""


@app.websocket(
    "/ws/{channel}"
)
async def websocket_endpoint(
    websocket: WebSocket,
    channel: str,
) -> None:
    """
    Main realtime websocket endpoint.
    """

    connection_id = str(
        uuid.uuid4()
    )

    user_id = (
        websocket.query_params.get(
            "user_id",
            "anonymous",
        )
    )

    logger.info(
        "Realtime websocket connecting",
        extra={
            "connection_id": (
                connection_id
            ),
            "channel": channel,
        },
    )

    try:
        await state.subscriptions.connect(
            connection_id=(
                connection_id
            ),
            channel=channel,
            websocket=websocket,
            metadata={
                "user_id": (
                    user_id
                )
            },
        )

        await state.pings.register(
            connection_id=(
                connection_id
            ),
            metadata={
                "channel": (
                    channel
                ),
                "user_id": (
                    user_id
                ),
            },
        )

        if channel.startswith(
            "project:"
        ):
            project_id = (
                channel.replace(
                    "project:",
                    "",
                    1,
                )
            )

            await (
                state.project_rooms.join(
                    project_id=(
                        project_id
                    ),
                    connection_id=(
                        connection_id
                    ),
                    user_id=user_id,
                )
            )

        await websocket.send_json(
            {
                "event": (
                    "connected"
                ),
                "connection_id": (
                    connection_id
                ),
                "channel": channel,
            }
        )

        await state.subscriptions.receive_loop(
            connection_id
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
            "Realtime websocket failed",
            exc_info=error,
            extra={
                "connection_id": (
                    connection_id
                )
            },
        )

    finally:
        if channel.startswith(
            "project:"
        ):
            project_id = (
                channel.replace(
                    "project:",
                    "",
                    1,
                )
            )

            await (
                state.project_rooms.leave(
                    project_id=(
                        project_id
                    ),
                    connection_id=(
                        connection_id
                    ),
                )
            )

        await state.pings.remove(
            connection_id
        )

        await state.subscriptions.disconnect(
            connection_id
        )


"""
=========================================================
Main
=========================================================
"""


def run(
) -> None:
    """
    Launch realtime server.
    """

    uvicorn.run(
        (
            "autocto_realtime_server.main:app"
        ),
        host="0.0.0.0",
        port=8090,
        reload=False,
    )


if __name__ == "__main__":
    run()