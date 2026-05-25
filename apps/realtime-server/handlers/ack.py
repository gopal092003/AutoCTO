"""
=========================================================
Realtime Acknowledgement Handler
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
Acknowledgement Status
=========================================================
"""


class AckStatus(
    str,
    Enum,
):
    """
    Acknowledgement lifecycle state.
    """

    PENDING = "PENDING"

    ACKNOWLEDGED = (
        "ACKNOWLEDGED"
    )

    TIMEOUT = "TIMEOUT"

    FAILED = "FAILED"


"""
=========================================================
Acknowledgement Record
=========================================================
"""


@dataclass(slots=True)
class AckRecord:
    """
    Realtime acknowledgement record.
    """

    ack_id: str

    connection_id: str

    event: str

    payload: dict[
        str,
        Any,
    ]

    created_at: datetime

    timeout_seconds: int

    acknowledged_at: (
        datetime | None
    ) = None

    status: AckStatus = (
        AckStatus.PENDING
    )

    response: (
        dict[str, Any]
        | None
    ) = None

    error: (
        str | None
    ) = None


"""
=========================================================
Acknowledgement Manager
=========================================================
"""


class AckManager:
    """
    Async acknowledgement tracking manager.
    """

    def __init__(
        self,
    ) -> None:
        self._records: dict[
            str,
            AckRecord,
        ] = {}

        self._waiters: dict[
            str,
            asyncio.Future[
                AckRecord
            ],
        ] = {}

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
        ack_id: str,
        connection_id: str,
        event: str,
        payload: dict[
            str,
            Any,
        ],
        timeout_seconds: int = 30,
    ) -> AckRecord:
        """
        Register acknowledgement request.
        """

        record = AckRecord(
            ack_id=ack_id,
            connection_id=(
                connection_id
            ),
            event=event,
            payload=payload,
            created_at=(
                datetime.now(
                    UTC
                )
            ),
            timeout_seconds=(
                timeout_seconds
            ),
        )

        async with self._lock:
            self._records[
                ack_id
            ] = record

            self._waiters[
                ack_id
            ] = (
                asyncio.get_running_loop().create_future()
            )

        logger.info(
            "Realtime acknowledgement registered",
            extra={
                "ack_id": ack_id,
                "connection_id": (
                    connection_id
                ),
                "event": event,
            },
        )

        return record

    """
    =====================================================
    Await Acknowledgement
    =====================================================
    """

    async def wait_for_ack(
        self,
        ack_id: str,
    ) -> AckRecord:
        """
        Await acknowledgement completion.
        """

        waiter = (
            self._waiters.get(
                ack_id
            )
        )

        record = (
            self._records.get(
                ack_id
            )
        )

        if not waiter or not record:
            raise ValueError(
                (
                    "Acknowledgement "
                    "not found"
                )
            )

        try:
            return (
                await asyncio.wait_for(
                    waiter,
                    timeout=(
                        record.timeout_seconds
                    ),
                )
            )

        except asyncio.TimeoutError:
            logger.warning(
                "Realtime acknowledgement timeout",
                extra={
                    "ack_id": ack_id
                },
            )

            await self.fail(
                ack_id=ack_id,
                error=(
                    "Acknowledgement timeout"
                ),
                status=AckStatus.TIMEOUT,
            )

            return self._records[
                ack_id
            ]

    """
    =====================================================
    Acknowledge
    =====================================================
    """

    async def acknowledge(
        self,
        *,
        ack_id: str,
        response: (
            dict[str, Any]
            | None
        ) = None,
    ) -> bool:
        """
        Mark acknowledgement as completed.
        """

        async with self._lock:
            record = (
                self._records.get(
                    ack_id
                )
            )

            if not record:
                return False

            record.status = (
                AckStatus.ACKNOWLEDGED
            )

            record.acknowledged_at = (
                datetime.now(
                    UTC
                )
            )

            record.response = (
                response
                or {}
            )

            waiter = (
                self._waiters.get(
                    ack_id
                )
            )

            if (
                waiter
                and not waiter.done()
            ):
                waiter.set_result(
                    record
                )

        logger.info(
            "Realtime acknowledgement received",
            extra={
                "ack_id": ack_id
            },
        )

        return True

    """
    =====================================================
    Failure Handling
    =====================================================
    """

    async def fail(
        self,
        *,
        ack_id: str,
        error: str,
        status: AckStatus = (
            AckStatus.FAILED
        ),
    ) -> bool:
        """
        Mark acknowledgement as failed.
        """

        async with self._lock:
            record = (
                self._records.get(
                    ack_id
                )
            )

            if not record:
                return False

            record.status = status

            record.error = error

            record.acknowledged_at = (
                datetime.now(
                    UTC
                )
            )

            waiter = (
                self._waiters.get(
                    ack_id
                )
            )

            if (
                waiter
                and not waiter.done()
            ):
                waiter.set_result(
                    record
                )

        logger.warning(
            "Realtime acknowledgement failed",
            extra={
                "ack_id": ack_id,
                "status": (
                    status.value
                ),
            },
        )

        return True

    """
    =====================================================
    Queries
    =====================================================
    """

    def get(
        self,
        ack_id: str,
    ) -> (
        AckRecord
        | None
    ):
        """
        Retrieve acknowledgement record.
        """

        return self._records.get(
            ack_id
        )

    def pending(
        self,
    ) -> list[
        AckRecord
    ]:
        """
        Retrieve pending acknowledgements.
        """

        return [
            record
            for record in (
                self._records.values()
            )
            if (
                record.status
                == AckStatus.PENDING
            )
        ]

    def completed(
        self,
    ) -> list[
        AckRecord
    ]:
        """
        Retrieve acknowledged records.
        """

        return [
            record
            for record in (
                self._records.values()
            )
            if (
                record.status
                == AckStatus.ACKNOWLEDGED
            )
        ]

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def remove(
        self,
        ack_id: str,
    ) -> bool:
        """
        Remove acknowledgement record.
        """

        async with self._lock:
            removed = (
                self._records.pop(
                    ack_id,
                    None,
                )
            )

            waiter = (
                self._waiters.pop(
                    ack_id,
                    None,
                )
            )

            if (
                waiter
                and not waiter.done()
            ):
                waiter.cancel()

        return removed is not None

    async def cleanup_expired(
        self,
    ) -> int:
        """
        Cleanup expired acknowledgements.
        """

        now = datetime.now(
            UTC
        )

        expired: list[
            str
        ] = []

        for (
            ack_id,
            record,
        ) in self._records.items():
            if (
                record.status
                != AckStatus.PENDING
            ):
                continue

            elapsed = (
                now
                - record.created_at
            ).total_seconds()

            if (
                elapsed
                > record.timeout_seconds
            ):
                expired.append(
                    ack_id
                )

        for ack_id in (
            expired
        ):
            await self.fail(
                ack_id=ack_id,
                error=(
                    "Acknowledgement expired"
                ),
                status=AckStatus.TIMEOUT,
            )

        logger.info(
            "Expired acknowledgements cleaned",
            extra={
                "expired": (
                    len(
                        expired
                    )
                )
            },
        )

        return len(
            expired
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
        record: AckRecord,
    ) -> dict[str, Any]:
        """
        Serialize acknowledgement record.
        """

        return {
            "ack_id": (
                record.ack_id
            ),
            "connection_id": (
                record.connection_id
            ),
            "event": (
                record.event
            ),
            "payload": (
                record.payload
            ),
            "status": (
                record.status.value
            ),
            "created_at": (
                record.created_at.isoformat()
            ),
            "acknowledged_at": (
                record.acknowledged_at.isoformat()
                if (
                    record.acknowledged_at
                )
                else None
            ),
            "timeout_seconds": (
                record.timeout_seconds
            ),
            "response": (
                record.response
            ),
            "error": (
                record.error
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
        Build acknowledgement diagnostics.
        """

        return {
            "records": (
                len(
                    self._records
                )
            ),
            "pending": (
                len(
                    self.pending()
                )
            ),
            "completed": (
                len(
                    self.completed()
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_ack_manager(
) -> AckManager:
    """
    Build acknowledgement manager.
    """

    return AckManager()