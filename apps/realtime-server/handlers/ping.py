"""
=========================================================
Realtime Ping Handler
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


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Ping Status
=========================================================
"""


class PingStatus(
    str,
    Enum,
):
    """
    Ping lifecycle state.
    """

    HEALTHY = "HEALTHY"

    DEGRADED = "DEGRADED"

    DISCONNECTED = (
        "DISCONNECTED"
    )

    TIMEOUT = "TIMEOUT"


"""
=========================================================
Ping Record
=========================================================
"""


@dataclass(slots=True)
class PingRecord:
    """
    Connection heartbeat record.
    """

    connection_id: str

    last_ping_at: datetime

    latency_ms: float

    status: PingStatus

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Ping Manager
=========================================================
"""


class PingManager:
    """
    Realtime websocket heartbeat manager.
    """

    def __init__(
        self,
        *,
        timeout_seconds: int = 30,
        degraded_threshold_ms: int = 1000,
    ) -> None:
        self._records: dict[
            str,
            PingRecord,
        ] = {}

        self._timeout_seconds = (
            timeout_seconds
        )

        self._degraded_threshold_ms = (
            degraded_threshold_ms
        )

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Registration
    =====================================================
    """

    async def register(
        self,
        *,
        connection_id: str,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> PingRecord:
        """
        Register realtime connection heartbeat.
        """

        record = PingRecord(
            connection_id=(
                connection_id
            ),
            last_ping_at=(
                datetime.now(
                    UTC
                )
            ),
            latency_ms=0.0,
            status=(
                PingStatus.HEALTHY
            ),
            metadata=(
                metadata
                or {}
            ),
        )

        async with self._lock:
            self._records[
                connection_id
            ] = record

        logger.info(
            "Realtime heartbeat registered",
            extra={
                "connection_id": (
                    connection_id
                )
            },
        )

        return record

    """
    =====================================================
    Heartbeat Updates
    =====================================================
    """

    async def heartbeat(
        self,
        *,
        connection_id: str,
        latency_ms: float,
    ) -> bool:
        """
        Update connection heartbeat.
        """

        async with self._lock:
            record = (
                self._records.get(
                    connection_id
                )
            )

            if not record:
                return False

            record.last_ping_at = (
                datetime.now(
                    UTC
                )
            )

            record.latency_ms = (
                latency_ms
            )

            if (
                latency_ms
                >= self._degraded_threshold_ms
            ):
                record.status = (
                    PingStatus.DEGRADED
                )

            else:
                record.status = (
                    PingStatus.HEALTHY
                )

        logger.debug(
            "Realtime heartbeat updated",
            extra={
                "connection_id": (
                    connection_id
                ),
                "latency_ms": (
                    latency_ms
                ),
                "status": (
                    record.status.value
                ),
            },
        )

        return True

    """
    =====================================================
    Timeout Detection
    =====================================================
    """

    async def detect_timeouts(
        self,
    ) -> list[
        PingRecord
    ]:
        """
        Detect stale realtime connections.
        """

        now = datetime.now(
            UTC
        )

        timed_out: list[
            PingRecord
        ] = []

        async with self._lock:
            for record in (
                self._records.values()
            ):
                elapsed = (
                    now
                    - record.last_ping_at
                ).total_seconds()

                if (
                    elapsed
                    > self._timeout_seconds
                ):
                    record.status = (
                        PingStatus.TIMEOUT
                    )

                    timed_out.append(
                        record
                    )

        if timed_out:
            logger.warning(
                "Realtime heartbeat timeouts detected",
                extra={
                    "count": (
                        len(
                            timed_out
                        )
                    )
                },
            )

        return timed_out

    """
    =====================================================
    Queries
    =====================================================
    """

    def get(
        self,
        connection_id: str,
    ) -> (
        PingRecord
        | None
    ):
        """
        Retrieve heartbeat record.
        """

        return self._records.get(
            connection_id
        )

    def healthy_connections(
        self,
    ) -> list[
        PingRecord
    ]:
        """
        Retrieve healthy connections.
        """

        return [
            record
            for record in (
                self._records.values()
            )
            if (
                record.status
                == PingStatus.HEALTHY
            )
        ]

    def degraded_connections(
        self,
    ) -> list[
        PingRecord
    ]:
        """
        Retrieve degraded connections.
        """

        return [
            record
            for record in (
                self._records.values()
            )
            if (
                record.status
                == PingStatus.DEGRADED
            )
        ]

    def timeout_connections(
        self,
    ) -> list[
        PingRecord
    ]:
        """
        Retrieve timeout connections.
        """

        return [
            record
            for record in (
                self._records.values()
            )
            if (
                record.status
                == PingStatus.TIMEOUT
            )
        ]

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def remove(
        self,
        connection_id: str,
    ) -> bool:
        """
        Remove connection heartbeat.
        """

        async with self._lock:
            removed = (
                self._records.pop(
                    connection_id,
                    None,
                )
            )

        if removed:
            logger.info(
                "Realtime heartbeat removed",
                extra={
                    "connection_id": (
                        connection_id
                    )
                },
            )

        return removed is not None

    async def cleanup_timeouts(
        self,
    ) -> int:
        """
        Remove timed out connections.
        """

        timed_out = (
            self.timeout_connections()
        )

        for record in (
            timed_out
        ):
            await self.remove(
                record.connection_id
            )

        logger.warning(
            "Realtime timeout cleanup completed",
            extra={
                "removed": (
                    len(
                        timed_out
                    )
                )
            },
        )

        return len(
            timed_out
        )

    """
    =====================================================
    Monitoring Loop
    =====================================================
    """

    async def monitor_loop(
        self,
        *,
        interval_seconds: int = 5,
    ) -> None:
        """
        Background heartbeat monitoring loop.
        """

        logger.info(
            "Realtime heartbeat monitor started"
        )

        while True:
            try:
                await self.detect_timeouts()

                await asyncio.sleep(
                    interval_seconds
                )

            except asyncio.CancelledError:
                logger.warning(
                    "Realtime heartbeat monitor cancelled"
                )

                break

            except Exception as error:
                logger.exception(
                    "Realtime heartbeat monitor failed",
                    exc_info=error,
                )

                await asyncio.sleep(
                    interval_seconds
                )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
        record: PingRecord,
    ) -> dict[str, Any]:
        """
        Serialize heartbeat record.
        """

        return {
            "connection_id": (
                record.connection_id
            ),
            "last_ping_at": (
                record.last_ping_at.isoformat()
            ),
            "latency_ms": (
                record.latency_ms
            ),
            "status": (
                record.status.value
            ),
            "metadata": (
                record.metadata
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
            "connections": (
                len(
                    self._records
                )
            ),
            "healthy": (
                len(
                    self.healthy_connections()
                )
            ),
            "degraded": (
                len(
                    self.degraded_connections()
                )
            ),
            "timeouts": (
                len(
                    self.timeout_connections()
                )
            ),
            "timeout_seconds": (
                self._timeout_seconds
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_ping_manager(
) -> PingManager:
    """
    Build realtime ping manager.
    """

    return PingManager()