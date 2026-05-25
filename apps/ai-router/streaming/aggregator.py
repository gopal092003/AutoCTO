from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from collections import defaultdict
from collections.abc import AsyncGenerator
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any

from streaming.handler import StreamingEvent
from streaming.handler import StreamingEventType

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class AggregationStrategy(StrEnum):
    CONCAT = "concat"

    BUFFERED = "buffered"

    WINDOWED = "windowed"

    TOKEN_BATCH = "token_batch"


=====================================================
# AGGREGATION SESSION
=====================================================


@dataclass(slots=True)
class AggregationSession:
    session_id: str
    strategy: AggregationStrategy
    token_count: int
    event_count: int
    started_at: datetime
    updated_at: datetime
    completed: bool = False

    def serialize_session(
        self,
    ) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "strategy": (
                self.strategy.value
            ),
            "token_count": (
                self.token_count
            ),
            "event_count": (
                self.event_count
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "completed": self.completed,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_session()


=====================================================
# AGGREGATED RESPONSE
=====================================================


@dataclass(slots=True)
class AggregatedResponse:
    session_id: str
    content: str
    token_count: int
    event_count: int
    completed: bool
    created_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "session_id": (
                self.session_id
            ),
            "content": self.content,
            "token_count": (
                self.token_count
            ),
            "event_count": (
                self.event_count
            ),
            "completed": self.completed,
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "session_id": (
                self.session_id
            ),
            "content_length": len(
                self.content,
            ),
            "token_count": (
                self.token_count
            ),
            "event_count": (
                self.event_count
            ),
            "completed": self.completed,
            "created_at": (
                self.created_at.isoformat()
            ),
        }


=====================================================
# STREAM AGGREGATOR
=====================================================


@dataclass(slots=True)
class StreamAggregator:
    aggregation_strategy: (
        AggregationStrategy
    ) = AggregationStrategy.CONCAT

    _token_buffers: dict[
        str,
        list[str]
    ] | None = None

    _sessions: dict[
        str,
        AggregationSession
    ] | None = None

    async def startup(
        self,
    ) -> None:
        logger.info(
            "stream_aggregator_startup",
            extra={
                "aggregation_strategy": (
                    self.aggregation_strategy.value
                ),
            },
        )

        self._token_buffers = (
            defaultdict(
                list,
            )
        )

        self._sessions = {}

    async def shutdown(
        self,
    ) -> None:
        logger.info(
            "stream_aggregator_shutdown",
        )

        if self._token_buffers is not None:
            self._token_buffers.clear()

        if self._sessions is not None:
            self._sessions.clear()

    async def aggregate_stream(
        self,
        session_id: str,
        stream: AsyncGenerator[
            StreamingEvent,
            None,
        ],
    ) -> AggregatedResponse:
        logger.info(
            "stream_aggregation_started",
            extra={
                "session_id": (
                    session_id
                ),
            },
        )

        session = (
            self._create_session(
                session_id=session_id,
            )
        )

        aggregated_content = ""

        async for event in stream:
            await self._process_event(
                session=session,
                event=event,
            )

            if (
                event.event_type ==
                StreamingEventType.TOKEN
            ):
                token = (
                    event.payload.get(
                        "token",
                        "",
                    )
                )

                aggregated_content += (
                    f"{token} "
                )

            if (
                event.event_type ==
                StreamingEventType.COMPLETED
            ):
                session.completed = True

        response = AggregatedResponse(
            session_id=session_id,
            content=(
                aggregated_content.strip()
            ),
            token_count=(
                session.token_count
            ),
            event_count=(
                session.event_count
            ),
            completed=session.completed,
            created_at=datetime.now(
                UTC,
            ),
        )

        logger.info(
            "stream_aggregation_completed",
            extra={
                "response": (
                    response.snapshot()
                ),
            },
        )

        return response

    async def aggregate_token(
        self,
        session_id: str,
        token: str,
    ) -> str | None:
        if self._token_buffers is None:
            raise RuntimeError(
                (
                    "StreamAggregator "
                    "not initialized"
                ),
            )

        buffer = self._token_buffers[
            session_id
        ]

        buffer.append(
            token,
        )

        if (
            self.aggregation_strategy ==
            AggregationStrategy.TOKEN_BATCH
        ):
            if len(buffer) >= 10:
                aggregated = (
                    " ".join(buffer)
                )

                buffer.clear()

                return aggregated

            return None

        if (
            self.aggregation_strategy ==
            AggregationStrategy.WINDOWED
        ):
            if len(buffer) >= 25:
                aggregated = (
                    " ".join(buffer)
                )

                buffer.clear()

                return aggregated

            return None

        aggregated = " ".join(
            buffer,
        )

        buffer.clear()

        return aggregated

    async def flush_session(
        self,
        session_id: str,
    ) -> str:
        if self._token_buffers is None:
            raise RuntimeError(
                (
                    "StreamAggregator "
                    "not initialized"
                ),
            )

        buffer = self._token_buffers.get(
            session_id,
            [],
        )

        aggregated = " ".join(
            buffer,
        )

        self._token_buffers[
            session_id
        ] = []

        logger.info(
            "stream_session_flushed",
            extra={
                "session_id": (
                    session_id
                ),
                "remaining_tokens": (
                    len(buffer)
                ),
            },
        )

        return aggregated

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        sessions = (
            self._sessions
            if self._sessions is not None
            else {}
        )

        buffers = (
            self._token_buffers
            if self._token_buffers
            is not None
            else {}
        )

        return {
            "aggregation_strategy": (
                self.aggregation_strategy.value
            ),
            "active_sessions": len(
                sessions,
            ),
            "buffered_streams": len(
                buffers,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _process_event(
        self,
        session: AggregationSession,
        event: StreamingEvent,
    ) -> None:
        session.event_count += 1

        session.updated_at = (
            datetime.now(
                UTC,
            )
        )

        if (
            event.event_type ==
            StreamingEventType.TOKEN
        ):
            session.token_count += 1

        logger.debug(
            "stream_event_processed",
            extra={
                "session_id": (
                    session.session_id
                ),
                "event": (
                    event.snapshot()
                ),
            },
        )

    def _create_session(
        self,
        session_id: str,
    ) -> AggregationSession:
        if self._sessions is None:
            raise RuntimeError(
                (
                    "StreamAggregator "
                    "not initialized"
                ),
            )

        session = AggregationSession(
            session_id=session_id,
            strategy=(
                self.aggregation_strategy
            ),
            token_count=0,
            event_count=0,
            started_at=datetime.now(
                UTC,
            ),
            updated_at=datetime.now(
                UTC,
            ),
        )

        self._sessions[
            session_id
        ] = session

        logger.info(
            "aggregation_session_created",
            extra={
                "session": (
                    session.snapshot()
                ),
            },
        )

        return session


=====================================================
# FACTORY
=====================================================


def create_stream_aggregator(
    aggregation_strategy: (
        AggregationStrategy
    ) = AggregationStrategy.CONCAT,
) -> StreamAggregator:
    return StreamAggregator(
        aggregation_strategy=(
            aggregation_strategy
        ),
    )


=====================================================
# DEVELOPMENT EXAMPLE
=====================================================


async def _example() -> None:
    aggregator = (
        create_stream_aggregator(
            aggregation_strategy=(
                AggregationStrategy.TOKEN_BATCH
            ),
        )
    )

    await aggregator.startup()

    aggregated = (
        await aggregator.aggregate_token(
            session_id="demo-session",
            token="AutoCTO",
        )
    )

    print(
        aggregated,
    )

    await aggregator.shutdown()


if __name__ == "__main__":
    asyncio.run(
        _example(),
    )