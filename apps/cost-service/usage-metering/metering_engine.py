from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from typing import Any

import structlog

from src.domain.Budget import Budget
from src.domain.CostAlert import AlertScope
from src.domain.CostAlert import CostAlert
from src.domain.CostAlert import CostAlertSeverity
from src.domain.CostAlert import CostAlertType
from src.domain.CostAlert import create_cost_alert
from src.domain.TokenUsage import TokenUsage
from usage_metering.metering_store import MeteringStore
from usage_metering.metering_store import MeteringWindow


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class MeteringEvaluation:

    organization_id: str

    total_requests: int

    total_tokens: int

    total_cost: Decimal

    average_cost_per_request: Decimal

    average_tokens_per_request: float

    budget_utilization_percentage: float

    exceeded_budget: bool

    generated_alerts: list[dict[str, Any]]

    evaluated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "organization_id": (
                self.organization_id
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
            "average_cost_per_request": str(
                self.average_cost_per_request
            ),
            "average_tokens_per_request": (
                self.average_tokens_per_request
            ),
            "budget_utilization_percentage": (
                self.budget_utilization_percentage
            ),
            "exceeded_budget": (
                self.exceeded_budget
            ),
            "generated_alerts": (
                self.generated_alerts
            ),
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class MeteringEngineMetrics:

    evaluated_organizations: int

    generated_alerts: int

    exceeded_budgets: int

    total_metered_cost: Decimal

    total_metered_tokens: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "evaluated_organizations": (
                self.evaluated_organizations
            ),
            "generated_alerts": (
                self.generated_alerts
            ),
            "exceeded_budgets": (
                self.exceeded_budgets
            ),
            "total_metered_cost": str(
                self.total_metered_cost
            ),
            "total_metered_tokens": (
                self.total_metered_tokens
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class MeteringEngine:

    engine_lock: asyncio.Lock

    evaluated_organizations: int = 0

    generated_alerts: int = 0

    exceeded_budgets: int = 0

    total_metered_cost: Decimal = Decimal("0")

    total_metered_tokens: int = 0

    async def evaluate_usage_window(
        self,
        organization_id: str,
        metering_store: MeteringStore,
        budget: Budget,
    ) -> MeteringEvaluation:

        async with self.engine_lock:

            logger.info(
                "Evaluating metering window",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "budget_id": (
                        budget.budget_id
                    ),
                },
            )

            metering_window = (
                await metering_store
                .get_organization_window(
                    organization_id=(
                        organization_id
                    ),
                )
            )

            if metering_window is None:

                raise ValueError(
                    "Metering window not found"
                )

            organization_usage = (
                await metering_store
                .list_organization_usage(
                    organization_id=(
                        organization_id
                    ),
                )
            )

            generated_alerts: list[
                CostAlert
            ] = []

            average_cost_per_request = (
                Decimal("0")
            )

            average_tokens_per_request = (
                0.0
            )

            if (
                metering_window.total_requests
                > 0
            ):

                average_cost_per_request = (
                    metering_window.total_cost
                    / Decimal(
                        metering_window
                        .total_requests
                    )
                )

                average_tokens_per_request = (
                    metering_window
                    .total_tokens
                    / metering_window
                    .total_requests
                )

            budget_metrics = (
                budget.metrics()
            )

            if (
                budget_metrics.warning_triggered
            ):

                warning_alert = (
                    create_cost_alert(
                        organization_id=(
                            organization_id
                        ),
                        scope=(
                            AlertScope
                            .ORGANIZATION
                        ),
                        alert_type=(
                            CostAlertType
                            .BUDGET_THRESHOLD
                        ),
                        severity=(
                            CostAlertSeverity
                            .WARNING
                        ),
                        title=(
                            "Budget warning threshold reached"
                        ),
                        message=(
                            "Organization budget utilization exceeded warning threshold"
                        ),
                        currency=(
                            budget.currency
                        ),
                        threshold_value=(
                            budget
                            .allocated_budget
                        ),
                        observed_value=(
                            budget
                            .consumed_budget
                        ),
                        estimated_monthly_projection=(
                            metering_window
                            .total_cost
                        ),
                        metadata={
                            "budget_id": (
                                budget
                                .budget_id
                            ),
                        },
                    )
                )

                generated_alerts.append(
                    warning_alert
                )

            if (
                budget_metrics.exceeded
            ):

                exceeded_alert = (
                    create_cost_alert(
                        organization_id=(
                            organization_id
                        ),
                        scope=(
                            AlertScope
                            .ORGANIZATION
                        ),
                        alert_type=(
                            CostAlertType
                            .BUDGET_EXCEEDED
                        ),
                        severity=(
                            CostAlertSeverity
                            .CRITICAL
                        ),
                        title=(
                            "Budget exceeded"
                        ),
                        message=(
                            "Organization budget has been exceeded"
                        ),
                        currency=(
                            budget.currency
                        ),
                        threshold_value=(
                            budget
                            .allocated_budget
                        ),
                        observed_value=(
                            budget
                            .consumed_budget
                        ),
                        estimated_monthly_projection=(
                            metering_window
                            .total_cost
                        ),
                        metadata={
                            "budget_id": (
                                budget
                                .budget_id
                            ),
                        },
                    )
                )

                generated_alerts.append(
                    exceeded_alert
                )

                self.exceeded_budgets += 1

            total_tokens = sum(
                usage.total_tokens
                for usage in (
                    organization_usage
                )
            )

            evaluation = (
                MeteringEvaluation(
                    organization_id=(
                        organization_id
                    ),
                    total_requests=(
                        metering_window
                        .total_requests
                    ),
                    total_tokens=(
                        total_tokens
                    ),
                    total_cost=(
                        metering_window
                        .total_cost
                    ),
                    average_cost_per_request=(
                        average_cost_per_request
                    ),
                    average_tokens_per_request=(
                        average_tokens_per_request
                    ),
                    budget_utilization_percentage=(
                        budget_metrics
                        .utilization_percentage
                    ),
                    exceeded_budget=(
                        budget_metrics
                        .exceeded
                    ),
                    generated_alerts=[
                        alert.snapshot()
                        for alert in (
                            generated_alerts
                        )
                    ],
                    evaluated_at=datetime.now(
                        tz=UTC,
                    ),
                    metadata={
                        "budget_id": (
                            budget
                            .budget_id
                        ),
                        "budget_scope": (
                            budget.scope
                            .value
                        ),
                    },
                )
            )

            self.evaluated_organizations += 1

            self.generated_alerts += len(
                generated_alerts
            )

            self.total_metered_cost += (
                metering_window.total_cost
            )

            self.total_metered_tokens += (
                total_tokens
            )

            logger.info(
                "Metering window evaluated",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "total_requests": (
                        evaluation
                        .total_requests
                    ),
                    "total_tokens": (
                        evaluation
                        .total_tokens
                    ),
                    "total_cost": str(
                        evaluation
                        .total_cost
                    ),
                    "generated_alerts": len(
                        generated_alerts
                    ),
                },
            )

            return evaluation

    async def process_usage(
        self,
        token_usage: TokenUsage,
        metering_store: MeteringStore,
    ) -> None:

        async with self.engine_lock:

            logger.info(
                "Processing metered usage",
                extra={
                    "usage_id": (
                        token_usage.usage_id
                    ),
                    "organization_id": (
                        token_usage
                        .organization_id
                    ),
                    "provider": (
                        token_usage
                        .provider
                        .value
                    ),
                    "model_name": (
                        token_usage
                        .model_name
                    ),
                },
            )

            await metering_store.record_usage(
                token_usage=token_usage,
            )

            self.total_metered_cost += (
                token_usage.total_cost
            )

            self.total_metered_tokens += (
                token_usage.total_tokens
            )

            logger.info(
                "Metered usage processed",
                extra={
                    "usage_id": (
                        token_usage.usage_id
                    ),
                    "total_tokens": (
                        token_usage.total_tokens
                    ),
                    "total_cost": str(
                        token_usage.total_cost
                    ),
                },
            )

    async def finalize_window(
        self,
        organization_id: str,
        metering_store: MeteringStore,
    ) -> MeteringWindow | None:

        async with self.engine_lock:

            logger.info(
                "Finalizing metering window",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                },
            )

            metering_window = (
                await metering_store
                .close_metering_window(
                    organization_id=(
                        organization_id
                    ),
                )
            )

            logger.info(
                "Metering window finalized",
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

    def metrics(
        self,
    ) -> MeteringEngineMetrics:

        return MeteringEngineMetrics(
            evaluated_organizations=(
                self.evaluated_organizations
            ),
            generated_alerts=(
                self.generated_alerts
            ),
            exceeded_budgets=(
                self.exceeded_budgets
            ),
            total_metered_cost=(
                self.total_metered_cost
            ),
            total_metered_tokens=(
                self.total_metered_tokens
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "evaluated_organizations": (
                self.evaluated_organizations
            ),
            "generated_alerts": (
                self.generated_alerts
            ),
            "exceeded_budgets": (
                self.exceeded_budgets
            ),
            "total_metered_cost": str(
                self.total_metered_cost
            ),
            "total_metered_tokens": (
                self.total_metered_tokens
            ),
            "metrics": (
                self.metrics().snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_metering_engine(
) -> MeteringEngine:

    metering_engine = MeteringEngine(
        engine_lock=asyncio.Lock(),
    )

    logger.info(
        "Metering engine created",
        extra={},
    )

    return metering_engine