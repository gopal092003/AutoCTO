from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from typing import Any

import structlog

from src.domain.TokenUsage import TokenUsage
from src.domain.TokenUsage import TokenUsageStatus


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class MeteringWindow:

    window_id: str

    organization_id: str

    started_at: datetime

    ended_at: datetime | None

    total_requests: int

    total_tokens: int

    total_cost: Decimal

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "window_id": self.window_id,
            "organization_id": (
                self.organization_id
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "ended_at": (
                self.ended_at.isoformat()
                if self.ended_at is not None
                else None
            ),
            "total_requests": (
                self.total_requests
            ),
            "total_tokens": (
                self.total_tokens
            ),
            "total_cost": str(
                self.total_cost
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class MeteringStoreMetrics:

    total_usage_records: int

    completed_usage_records: int

    failed_usage_records: int

    active_metering_windows: int

    total_metered_tokens: int

    total_metered_cost: Decimal

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_usage_records": (
                self.total_usage_records
            ),
            "completed_usage_records": (
                self.completed_usage_records
            ),
            "failed_usage_records": (
                self.failed_usage_records
            ),
            "active_metering_windows": (
                self.active_metering_windows
            ),
            "total_metered_tokens": (
                self.total_metered_tokens
            ),
            "total_metered_cost": str(
                self.total_metered_cost
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class MeteringStore:

    usage_records: dict[
        str,
        TokenUsage
    ]

    organization_windows: dict[
        str,
        MeteringWindow
    ]

    metering_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def record_usage(
        self,
        token_usage: TokenUsage,
    ) -> None:

        async with self.metering_lock:

            self.usage_records[
                token_usage.usage_id
            ] = token_usage

            existing_window = (
                self.organization_windows.get(
                    token_usage.organization_id,
                )
            )

            if existing_window is None:

                existing_window = (
                    MeteringWindow(
                        window_id=(
                            f"window-{token_usage.organization_id}"
                        ),
                        organization_id=(
                            token_usage.organization_id
                        ),
                        started_at=datetime.now(
                            tz=UTC,
                        ),
                        ended_at=None,
                        total_requests=0,
                        total_tokens=0,
                        total_cost=Decimal(
                            "0"
                        ),
                        metadata={
                            "aggregation_strategy": (
                                "rolling"
                            ),
                        },
                    )
                )

                self.organization_windows[
                    token_usage.organization_id
                ] = existing_window

            existing_window.total_requests += 1

            existing_window.total_tokens += (
                token_usage.total_tokens
            )

            existing_window.total_cost += (
                token_usage.total_cost
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Token usage metered",
                extra={
                    "usage_id": (
                        token_usage.usage_id
                    ),
                    "organization_id": (
                        token_usage.organization_id
                    ),
                    "project_id": (
                        token_usage.project_id
                    ),
                    "tenant_id": (
                        token_usage.tenant_id
                    ),
                    "total_tokens": (
                        token_usage.total_tokens
                    ),
                    "total_cost": str(
                        token_usage.total_cost
                    ),
                },
            )

    async def get_usage_record(
        self,
        usage_id: str,
    ) -> TokenUsage | None:

        async with self.metering_lock:

            usage_record = (
                self.usage_records.get(
                    usage_id,
                )
            )

            logger.info(
                "Metered usage record retrieved",
                extra={
                    "usage_id": usage_id,
                    "record_found": (
                        usage_record
                        is not None
                    ),
                },
            )

            return usage_record

    async def get_organization_window(
        self,
        organization_id: str,
    ) -> MeteringWindow | None:

        async with self.metering_lock:

            metering_window = (
                self.organization_windows.get(
                    organization_id,
                )
            )

            logger.info(
                "Organization metering window retrieved",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "window_found": (
                        metering_window
                        is not None
                    ),
                },
            )

            return metering_window

    async def close_metering_window(
        self,
        organization_id: str,
    ) -> MeteringWindow | None:

        async with self.metering_lock:

            metering_window = (
                self.organization_windows.get(
                    organization_id,
                )
            )

            if metering_window is None:

                logger.info(
                    "Metering window close skipped",
                    extra={
                        "organization_id": (
                            organization_id
                        ),
                        "reason": (
                            "window_not_found"
                        ),
                    },
                )

                return None

            metering_window.ended_at = (
                datetime.now(
                    tz=UTC,
                )
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Metering window closed",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "window_id": (
                        metering_window.window_id
                    ),
                    "total_requests": (
                        metering_window
                        .total_requests
                    ),
                    "total_cost": str(
                        metering_window
                        .total_cost
                    ),
                },
            )

            return metering_window

    async def list_usage_by_status(
        self,
        status: TokenUsageStatus,
    ) -> list[TokenUsage]:

        async with self.metering_lock:

            matching_records = [
                usage_record
                for usage_record in (
                    self.usage_records.values()
                )
                if (
                    usage_record.status
                    == status
                )
            ]

            logger.info(
                "Metered usage records filtered",
                extra={
                    "status": status.value,
                    "record_count": len(
                        matching_records
                    ),
                },
            )

            return matching_records

    async def list_organization_usage(
        self,
        organization_id: str,
    ) -> list[TokenUsage]:

        async with self.metering_lock:

            organization_records = [
                usage_record
                for usage_record in (
                    self.usage_records.values()
                )
                if (
                    usage_record.organization_id
                    == organization_id
                )
            ]

            logger.info(
                "Organization metered usage listed",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "record_count": len(
                        organization_records
                    ),
                },
            )

            return organization_records

    def metrics(
        self,
    ) -> MeteringStoreMetrics:

        completed_usage_records = 0

        failed_usage_records = 0

        total_metered_tokens = 0

        total_metered_cost = Decimal(
            "0"
        )

        for (
            usage_record
        ) in self.usage_records.values():

            total_metered_tokens += (
                usage_record.total_tokens
            )

            total_metered_cost += (
                usage_record.total_cost
            )

            if (
                usage_record.status
                == TokenUsageStatus.COMPLETED
            ):

                completed_usage_records += 1

            elif (
                usage_record.status
                == TokenUsageStatus.FAILED
            ):

                failed_usage_records += 1

        return MeteringStoreMetrics(
            total_usage_records=len(
                self.usage_records
            ),
            completed_usage_records=(
                completed_usage_records
            ),
            failed_usage_records=(
                failed_usage_records
            ),
            active_metering_windows=len(
                self.organization_windows
            ),
            total_metered_tokens=(
                total_metered_tokens
            ),
            total_metered_cost=(
                total_metered_cost
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "usage_records": {
                usage_id: (
                    usage.snapshot()
                )
                for (
                    usage_id,
                    usage
                ) in self.usage_records.items()
            },
            "organization_windows": {
                organization_id: (
                    window.snapshot()
                )
                for (
                    organization_id,
                    window
                ) in (
                    self.organization_windows
                    .items()
                )
            },
            "metrics": (
                self.metrics().snapshot()
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_metering_store(
) -> MeteringStore:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    metering_store = MeteringStore(
        usage_records={},
        organization_windows={},
        metering_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Metering store created",
        extra={
            "created_at": (
                current_timestamp.isoformat()
            ),
        },
    )

    return metering_store