from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from collections.abc import AsyncGenerator
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any

from router.routing_logic import AIRoutingEngine
from router.routing_logic import ProviderType
from router.routing_logic import RoutingRequest

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class StreamingEventType(StrEnum):
    STARTED = "started"

    TOKEN = "token"

    HEARTBEAT = "heartbeat"

    COMPLETED = "completed"

    ERROR = "error"


=====================================================
# STREAM EVENT
=====================================================


@dataclass(slots=True)
class StreamingEvent:
    event_type: StreamingEventType
    provider: ProviderType
    sequence_id: int
    payload: dict[str, Any]
    created_at: datetime

    def serialize_event(
        self,
    ) -> dict[str, Any]:
        return {
            "event_type": (
                self.event_type.value
            ),
            "provider": (
                self.provider.value
            ),
            "sequence_id": (
                self.sequence_id
            ),
            "payload": self.payload,
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def to_sse(
        self,
    ) -> str:
        serialized = (
            self.serialize_event()
        )

        return (
            f"event: {self.event_type.value}\n"
            f"data: {serialized}\n\n"
        )

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "event_type": (
                self.event_type.value
            ),
            "provider": (
                self.provider.value
            ),
            "sequence_id": (
                self.sequence_id
            ),
            "payload_keys": list(
                self.payload.keys(),
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }


=====================================================
# STREAM SESSION
=====================================================


@dataclass(slots=True)
class StreamSession:
    session_id: str
    provider: ProviderType
    started_at: datetime
    last_event_at: datetime
    emitted_events: int = 0
    completed: bool = False

    def serialize_session(
        self,
    ) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "provider": (
                self.provider.value
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "last_event_at": (
                self.last_event_at.isoformat()
            ),
            "emitted_events": (
                self.emitted_events
            ),
            "completed": self.completed,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_session()


=====================================================
# STREAMING HANDLER
=====================================================


@dataclass(slots=True)
class StreamingHandler:
    routing_engine: AIRoutingEngine

    async def stream_request(
        self,
        request: RoutingRequest,
    ) -> AsyncGenerator[str, None]:
        logger.info(
            "streaming_request_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        routing_result = (
            await self.routing_engine.route_request(
                request=request,
            )
        )

        provider = (
            routing_result.decision.provider
        )

        session = StreamSession(
            session_id=(
                self._generate_session_id()
            ),
            provider=provider,
            started_at=datetime.now(
                UTC,
            ),
            last_event_at=datetime.now(
                UTC,
            ),
        )

        logger.info(
            "streaming_session_created",
            extra={
                "session": (
                    session.snapshot()
                ),
            },
        )

        started_event = StreamingEvent(
            event_type=(
                StreamingEventType.STARTED
            ),
            provider=provider,
            sequence_id=1,
            payload={
                "session_id": (
                    session.session_id
                ),
                "provider": (
                    provider.value
                ),
            },
            created_at=datetime.now(
                UTC,
            ),
        )

        yield started_event.to_sse()

        response_content = (
            routing_result.provider_response.get(
                "content",
                "",
            )
        )

        sequence_id = 2

        for token in (
            self._tokenize_response(
                response_content,
            )
        ):
            token_event = StreamingEvent(
                event_type=(
                    StreamingEventType.TOKEN
                ),
                provider=provider,
                sequence_id=sequence_id,
                payload={
                    "token": token,
                },
                created_at=datetime.now(
                    UTC,
                ),
            )

            yield token_event.to_sse()

            session.last_event_at = (
                datetime.now(
                    UTC,
                )
            )

            session.emitted_events += 1

            sequence_id += 1

            await asyncio.sleep(
                0.01,
            )

        completed_event = StreamingEvent(
            event_type=(
                StreamingEventType.COMPLETED
            ),
            provider=provider,
            sequence_id=sequence_id,
            payload={
                "session_id": (
                    session.session_id
                ),
                "emitted_events": (
                    session.emitted_events
                ),
            },
            created_at=datetime.now(
                UTC,
            ),
        )

        session.completed = True

        logger.info(
            "streaming_session_completed",
            extra={
                "session": (
                    session.snapshot()
                ),
            },
        )

        yield completed_event.to_sse()

    async def heartbeat_stream(
        self,
        provider: ProviderType,
    ) -> AsyncGenerator[str, None]:
        sequence_id = 1

        while True:
            heartbeat_event = StreamingEvent(
                event_type=(
                    StreamingEventType.HEARTBEAT
                ),
                provider=provider,
                sequence_id=sequence_id,
                payload={
                    "alive": True,
                },
                created_at=datetime.now(
                    UTC,
                ),
            )

            yield heartbeat_event.to_sse()

            sequence_id += 1

            await asyncio.sleep(
                15,
            )

    async def stream_error(
        self,
        provider: ProviderType,
        error: Exception,
    ) -> str:
        logger.exception(
            "streaming_error_occurred",
            extra={
                "provider": (
                    provider.value
                ),
            },
        )

        error_event = StreamingEvent(
            event_type=(
                StreamingEventType.ERROR
            ),
            provider=provider,
            sequence_id=0,
            payload={
                "error": str(
                    error,
                ),
            },
            created_at=datetime.now(
                UTC,
            ),
        )

        return error_event.to_sse()

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "streaming_handler": (
                "active"
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _tokenize_response(
        self,
        content: str,
    ) -> list[str]:
        if not content.strip():
            return []

        return content.split()

    def _generate_session_id(
        self,
    ) -> str:
        timestamp = int(
            datetime.now(
                UTC,
            ).timestamp(),
        )

        return (
            f"stream-{timestamp}"
        )


=====================================================
# FACTORY
=====================================================


def create_streaming_handler(
    routing_engine: AIRoutingEngine,
) -> StreamingHandler:
    return StreamingHandler(
        routing_engine=routing_engine,
    )