from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from typing import Any

import structlog

from src.domain.Budget import Budget
from src.domain.Budget import BudgetStatus
from src.domain.TokenUsage import TokenUsage
from src.domain.TokenUsage import TokenUsageStatus


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class TokenUsageTrackingResult:

    usage_id: str

    budget_id: str

    organization_id: str

    project_id: str

    tenant_id: str

    total_tokens: int

    total_cost: Decimal

    budget_status: BudgetStatus

    usage_status: TokenUsageStatus

    processed_at: datetime

    exceeded_budget: bool

    remaining_budget: Decimal

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "usage_id": self.usage_id,
            "budget_id": self.budget_id,
            "organization_id": self.organization_id,
            "project_id": self.project_id,
            "tenant_id": self.tenant_id,
            "total_tokens": self.total_tokens,
            "total_cost": str(self.total_cost),
            "budget_status": self.budget_status.value,
            "usage_status": self.usage_status.value,
            "processed_at": self.processed_at.isoformat(),
            "exceeded_budget": self.exceeded_budget,
            "remaining_budget": str(self.remaining_budget),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class TokenUsageTracker:

    tracking_lock: asyncio.Lock

    processed_usage_count: int = 0

    failed_usage_count: int = 0

    total_tracked_tokens: int = 0

    total_tracked_cost: Decimal = Decimal("0")

    async def track_usage(
        self,
        token_usage: TokenUsage,
        budget: Budget,
    ) -> TokenUsageTrackingResult:

        async with self.tracking_lock:

            logger.info(
                "Tracking token usage",
                extra={
                    "usage_id": token_usage.usage_id,
                    "budget_id": budget.budget_id,
                    "organization_id": token_usage.organization_id,
                    "project_id": token_usage.project_id,
                    "tenant_id": token_usage.tenant_id,
                    "provider": token_usage.provider.value,
                    "model_name": token_usage.model_name,
                },
            )

            try:

                token_usage.start_processing()

                budget.add_consumption(
                    amount=token_usage.total_cost,
                )

                token_usage.complete()

                self.processed_usage_count += 1

                self.total_tracked_tokens += (
                    token_usage.total_tokens
                )

                self.total_tracked_cost += (
                    token_usage.total_cost
                )

                budget_metrics = budget.metrics()

                tracking_result = TokenUsageTrackingResult(
                    usage_id=token_usage.usage_id,
                    budget_id=budget.budget_id,
                    organization_id=token_usage.organization_id,
                    project_id=token_usage.project_id,
                    tenant_id=token_usage.tenant_id,
                    total_tokens=token_usage.total_tokens,
                    total_cost=token_usage.total_cost,
                    budget_status=budget.status,
                    usage_status=token_usage.status,
                    processed_at=datetime.now(tz=UTC),
                    exceeded_budget=budget_metrics.exceeded,
                    remaining_budget=(
                        budget_metrics.remaining_budget
                    ),
                    metadata={
                        "provider": token_usage.provider.value,
                        "model_name": token_usage.model_name,
                        "usage_type": (
                            token_usage.usage_type.value
                        ),
                    },
                )

                logger.info(
                    "Token usage tracked successfully",
                    extra={
                        "usage_id": token_usage.usage_id,
                        "budget_id": budget.budget_id,
                        "total_tokens": (
                            token_usage.total_tokens
                        ),
                        "total_cost": str(
                            token_usage.total_cost
                        ),
                        "budget_status": (
                            budget.status.value
                        ),
                        "remaining_budget": str(
                            budget_metrics.remaining_budget
                        ),
                    },
                )

                return tracking_result

            except Exception as error:

                self.failed_usage_count += 1

                token_usage.fail(
                    reason=str(error),
                )

                logger.info(
                    "Token usage tracking failed",
                    extra={
                        "usage_id": token_usage.usage_id,
                        "budget_id": budget.budget_id,
                        "error": str(error),
                        "failed_usage_count": (
                            self.failed_usage_count
                        ),
                    },
                )

                raise

    def metrics(self) -> dict[str, Any]:

        return {
            "processed_usage_count": (
                self.processed_usage_count
            ),
            "failed_usage_count": (
                self.failed_usage_count
            ),
            "total_tracked_tokens": (
                self.total_tracked_tokens
            ),
            "total_tracked_cost": str(
                self.total_tracked_cost
            ),
        }

    def snapshot(self) -> dict[str, Any]:

        return {
            "processed_usage_count": (
                self.processed_usage_count
            ),
            "failed_usage_count": (
                self.failed_usage_count
            ),
            "total_tracked_tokens": (
                self.total_tracked_tokens
            ),
            "total_tracked_cost": str(
                self.total_tracked_cost
            ),
            "metrics": self.metrics(),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_token_usage_tracker() -> TokenUsageTracker:

    tracker = TokenUsageTracker(
        tracking_lock=asyncio.Lock(),
    )

    logger.info(
        "Token usage tracker created",
        extra={
            "processed_usage_count": (
                tracker.processed_usage_count
            ),
            "failed_usage_count": (
                tracker.failed_usage_count
            ),
        },
    )

    return tracker