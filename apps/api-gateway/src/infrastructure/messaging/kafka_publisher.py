"""
=========================================================
Kafka Event Publisher
=========================================================
"""

from __future__ import annotations

import json
import logging
from collections.abc import Mapping
from datetime import UTC
from datetime import datetime
from typing import Any
from uuid import uuid4

from aiokafka import AIOKafkaProducer


logger = logging.getLogger(
    __name__
)


class KafkaPublisher:
    """
    =====================================================
    Async Kafka Publisher
    =====================================================
    """

    def __init__(
        self,
        *,
        bootstrap_servers: str,
        client_id: str = (
            "autocto-api-gateway"
        ),
        compression_type: str = (
            "gzip"
        ),
        acks: str = "all",
        enable_idempotence: bool = True,
        max_batch_size: int = 16384,
    ) -> None:
        self._bootstrap_servers = (
            bootstrap_servers
        )

        self._client_id = client_id

        self._compression_type = (
            compression_type
        )

        self._acks = acks

        self._enable_idempotence = (
            enable_idempotence
        )

        self._max_batch_size = (
            max_batch_size
        )

        self._producer: (
            AIOKafkaProducer
            | None
        ) = None

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    async def start(
        self,
    ) -> None:
        """
        Initialize Kafka producer.
        """

        if self._producer:
            return

        self._producer = (
            AIOKafkaProducer(
                bootstrap_servers=(
                    self._bootstrap_servers
                ),
                client_id=(
                    self._client_id
                ),
                compression_type=(
                    self._compression_type
                ),
                acks=self._acks,
                enable_idempotence=(
                    self._enable_idempotence
                ),
                max_batch_size=(
                    self._max_batch_size
                ),
                value_serializer=(
                    self._serialize_value
                ),
                key_serializer=(
                    self._serialize_key
                ),
            )
        )

        await self._producer.start()

        logger.info(
            "Kafka producer started"
        )

    async def stop(
        self,
    ) -> None:
        """
        Shutdown Kafka producer.
        """

        if not self._producer:
            return

        await self._producer.stop()

        self._producer = None

        logger.info(
            "Kafka producer stopped"
        )

    """
    =====================================================
    Publish
    =====================================================
    """

    async def publish(
        self,
        *,
        topic: str,
        payload: (
            dict[str, Any]
        ),
        key: str | None = None,
        headers: (
            Mapping[
                str,
                str,
            ]
            | None
        ) = None,
    ) -> dict[str, Any]:
        """
        Publish event to Kafka topic.
        """

        producer = (
            self._ensure_producer()
        )

        normalized_headers = (
            self._normalize_headers(
                headers
            )
        )

        metadata = (
            await producer.send_and_wait(
                topic=topic,
                key=key,
                value=payload,
                headers=normalized_headers,
            )
        )

        logger.info(
            "Kafka event published",
            extra={
                "topic": topic,
                "partition": (
                    metadata.partition
                ),
                "offset": (
                    metadata.offset
                ),
            },
        )

        return {
            "topic": topic,
            "partition": (
                metadata.partition
            ),
            "offset": (
                metadata.offset
            ),
            "timestamp": (
                metadata.timestamp
            ),
        }

    async def publish_event(
        self,
        *,
        topic: str,
        event_name: str,
        data: dict[str, Any],
        aggregate_id: (
            str | None
        ) = None,
        correlation_id: (
            str | None
        ) = None,
        caused_by_id: (
            str | None
        ) = None,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> dict[str, Any]:
        """
        Publish standardized domain event.
        """

        event_payload = {
            "event_id": str(
                uuid4()
            ),
            "event_name": (
                event_name
            ),
            "aggregate_id": (
                aggregate_id
            ),
            "correlation_id": (
                correlation_id
                or str(uuid4())
            ),
            "caused_by_id": (
                caused_by_id
            ),
            "occurred_at": (
                datetime.now(
                    UTC
                ).isoformat()
            ),
            "data": data,
            "metadata": (
                metadata or {}
            ),
        }

        return await self.publish(
            topic=topic,
            key=aggregate_id,
            payload=event_payload,
            headers={
                "event_name": (
                    event_name
                ),
                "correlation_id": (
                    event_payload[
                        "correlation_id"
                    ]
                ),
            },
        )

    """
    =====================================================
    Batch Publishing
    =====================================================
    """

    async def publish_batch(
        self,
        *,
        topic: str,
        messages: list[
            dict[str, Any]
        ],
    ) -> list[dict[str, Any]]:
        """
        Publish batch of messages.
        """

        producer = (
            self._ensure_producer()
        )

        tasks = []

        for message in messages:
            payload = message.get(
                "payload",
                {},
            )

            key = message.get(
                "key"
            )

            headers = (
                self._normalize_headers(
                    message.get(
                        "headers"
                    )
                )
            )

            tasks.append(
                producer.send(
                    topic=topic,
                    key=key,
                    value=payload,
                    headers=headers,
                )
            )

        results = []

        for task in tasks:
            metadata = await task

            results.append(
                {
                    "partition": (
                        metadata.partition
                    ),
                    "offset": (
                        metadata.offset
                    ),
                    "timestamp": (
                        metadata.timestamp
                    ),
                }
            )

        logger.info(
            "Kafka batch published",
            extra={
                "topic": topic,
                "message_count": (
                    len(messages)
                ),
            },
        )

        return results

    """
    =====================================================
    Health
    =====================================================
    """

    async def healthcheck(
        self,
    ) -> dict[str, Any]:
        """
        Kafka producer healthcheck.
        """

        healthy = (
            self._producer
            is not None
        )

        return {
            "healthy": healthy,
            "client_id": (
                self._client_id
            ),
            "bootstrap_servers": (
                self._bootstrap_servers
            ),
        }

    """
    =====================================================
    Serialization
    =====================================================
    """

    def _serialize_value(
        self,
        value: Any,
    ) -> bytes:
        """
        Serialize Kafka payload.
        """

        return json.dumps(
            value,
            default=str,
            separators=(
                ",",
                ":",
            ),
        ).encode("utf-8")

    def _serialize_key(
        self,
        key: str | None,
    ) -> bytes | None:
        """
        Serialize Kafka message key.
        """

        if key is None:
            return None

        return key.encode(
            "utf-8"
        )

    def _normalize_headers(
        self,
        headers: (
            Mapping[
                str,
                str,
            ]
            | None
        ),
    ) -> list[
        tuple[str, bytes]
    ]:
        """
        Normalize Kafka headers.
        """

        if not headers:
            return []

        return [
            (
                key,
                value.encode(
                    "utf-8"
                ),
            )
            for (
                key,
                value,
            ) in headers.items()
        ]

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _ensure_producer(
        self,
    ) -> AIOKafkaProducer:
        """
        Ensure producer initialized.
        """

        if not self._producer:
            raise RuntimeError(
                "Kafka producer is not started"
            )

        return self._producer

    async def __aenter__(
        self,
    ) -> "KafkaPublisher":
        await self.start()

        return self

    async def __aexit__(
        self,
        exc_type: Any,
        exc: Any,
        traceback: Any,
    ) -> None:
        await self.stop()