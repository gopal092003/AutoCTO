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
class UsageStoreMetrics:

    total_records: int

    completed_records: int

    failed_records: int

    pending_records: int

    processing_records: int

    rejected_records: int

    total_cost: Decimal

    total_tokens: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_records": self.total_records,
            "completed_records": self.completed_records,
            "failed_records": self.failed_records,
            "pending_records": self.pending_records,
            "processing_records": self.processing_records,
            "rejected_records": self.rejected_records,
            "total_cost": str(self.total_cost),
            "total_tokens": self.total_tokens,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class UsageStore:

    usage_records: dict[str, TokenUsage]

    usage_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def store_usage(
        self,
        token_usage: TokenUsage,
    ) -> None:

        async with self.usage_lock:

            self.usage_records[
                token_usage.usage_id
            ] = token_usage

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Token usage stored",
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
                    "provider": (
                        token_usage.provider.value
                    ),
                    "model_name": (
                        token_usage.model_name
                    ),
                    "total_tokens": (
                        token_usage.total_tokens
                    ),
                    "total_cost": str(
                        token_usage.total_cost
                    ),
                },
            )

    async def get_usage(
        self,
        usage_id: str,
    ) -> TokenUsage | None:

        async with self.usage_lock:

            token_usage = (
                self.usage_records.get(
                    usage_id,
                )
            )

            logger.info(
                "Token usage retrieved",
                extra={
                    "usage_id": usage_id,
                    "found": (
                        token_usage is not None
                    ),
                },
            )

            return token_usage

    async def delete_usage(
        self,
        usage_id: str,
    ) -> bool:

        async with self.usage_lock:

            existing_usage = (
                self.usage_records.get(
                    usage_id,
                )
            )

            if existing_usage is None:

                logger.info(
                    "Token usage deletion skipped",
                    extra={
                        "usage_id": usage_id,
                        "reason": "usage_not_found",
                    },
                )

                return False

            del self.usage_records[
                usage_id
            ]

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Token usage deleted",
                extra={
                    "usage_id": usage_id,
                    "organization_id": (
                        existing_usage.organization_id
                    ),
                },
            )

            return True

    async def list_usage_by_organization(
        self,
        organization_id: str,
    ) -> list[TokenUsage]:

        async with self.usage_lock:

            matching_records = [
                usage
                for usage in (
                    self.usage_records.values()
                )
                if (
                    usage.organization_id
                    == organization_id
                )
            ]

            logger.info(
                "Organization usage records listed",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "record_count": len(
                        matching_records
                    ),
                },
            )

            return matching_records

    async def list_usage_by_project(
        self,
        project_id: str,
    ) -> list[TokenUsage]:

        async with self.usage_lock:

            matching_records = [
                usage
                for usage in (
                    self.usage_records.values()
                )
                if (
                    usage.project_id
                    == project_id
                )
            ]

            logger.info(
                "Project usage records listed",
                extra={
                    "project_id": project_id,
                    "record_count": len(
                        matching_records
                    ),
                },
            )

            return matching_records

    async def list_usage_by_tenant(
        self,
        tenant_id: str,
    ) -> list[TokenUsage]:

        async with self.usage_lock:

            matching_records = [
                usage
                for usage in (
                    self.usage_records.values()
                )
                if (
                    usage.tenant_id
                    == tenant_id
                )
            ]

            logger.info(
                "Tenant usage records listed",
                extra={
                    "tenant_id": tenant_id,
                    "record_count": len(
                        matching_records
                    ),
                },
            )

            return matching_records

    async def list_usage_by_status(
        self,
        status: TokenUsageStatus,
    ) -> list[TokenUsage]:

        async with self.usage_lock:

            matching_records = [
                usage
                for usage in (
                    self.usage_records.values()
                )
                if (
                    usage.status
                    == status
                )
            ]

            logger.info(
                "Usage records filtered by status",
                extra={
                    "status": status.value,
                    "record_count": len(
                        matching_records
                    ),
                },
            )

            return matching_records

    async def update_usage(
        self,
        token_usage: TokenUsage,
    ) -> None:

        async with self.usage_lock:

            existing_usage = (
                self.usage_records.get(
                    token_usage.usage_id,
                )
            )

            if existing_usage is None:

                raise ValueError(
                    "Token usage record does not exist"
                )

            self.usage_records[
                token_usage.usage_id
            ] = token_usage

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Token usage updated",
                extra={
                    "usage_id": (
                        token_usage.usage_id
                    ),
                    "status": (
                        token_usage.status.value
                    ),
                    "updated_at": (
                        self.updated_at.isoformat()
                    ),
                },
            )

    def metrics(self) -> UsageStoreMetrics:

        completed_records = 0

        failed_records = 0

        pending_records = 0

        processing_records = 0

        rejected_records = 0

        total_cost = Decimal("0")

        total_tokens = 0

        for usage in self.usage_records.values():

            total_cost += usage.total_cost

            total_tokens += usage.total_tokens

            if (
                usage.status
                == TokenUsageStatus.COMPLETED
            ):

                completed_records += 1

            elif (
                usage.status
                == TokenUsageStatus.FAILED
            ):

                failed_records += 1

            elif (
                usage.status
                == TokenUsageStatus.PENDING
            ):

                pending_records += 1

            elif (
                usage.status
                == TokenUsageStatus.PROCESSING
            ):

                processing_records += 1

            elif (
                usage.status
                == TokenUsageStatus.REJECTED
            ):

                rejected_records += 1

        return UsageStoreMetrics(
            total_records=len(
                self.usage_records
            ),
            completed_records=(
                completed_records
            ),
            failed_records=(
                failed_records
            ),
            pending_records=(
                pending_records
            ),
            processing_records=(
                processing_records
            ),
            rejected_records=(
                rejected_records
            ),
            total_cost=total_cost,
            total_tokens=total_tokens,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "usage_records": {
                usage_id: usage.snapshot()
                for usage_id, usage in (
                    self.usage_records.items()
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


def create_usage_store() -> UsageStore:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    usage_store = UsageStore(
        usage_records={},
        usage_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Usage store created",
        extra={
            "created_at": (
                current_timestamp.isoformat()
            ),
        },
    )

    return usage_store