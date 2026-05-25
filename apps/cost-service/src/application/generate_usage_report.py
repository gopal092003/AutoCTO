from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from statistics import mean
from typing import Any

import structlog

from src.domain.Budget import Budget
from src.domain.TokenUsage import TokenUsage
from src.domain.TokenUsage import TokenUsageStatus


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class UsageReport:

    report_id: str

    organization_id: str

    project_id: str | None

    tenant_id: str | None

    generated_at: datetime

    total_requests: int

    successful_requests: int

    failed_requests: int

    total_tokens: int

    prompt_tokens: int

    completion_tokens: int

    cached_tokens: int

    total_cost: Decimal

    average_request_cost: Decimal

    average_request_latency_ms: float

    highest_cost_model: str | None

    highest_cost_value: Decimal

    budget_status: str

    remaining_budget: Decimal

    provider_breakdown: dict[str, dict[str, Any]]

    model_breakdown: dict[str, dict[str, Any]]

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "report_id": self.report_id,
            "organization_id": self.organization_id,
            "project_id": self.project_id,
            "tenant_id": self.tenant_id,
            "generated_at": self.generated_at.isoformat(),
            "total_requests": self.total_requests,
            "successful_requests": self.successful_requests,
            "failed_requests": self.failed_requests,
            "total_tokens": self.total_tokens,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "cached_tokens": self.cached_tokens,
            "total_cost": str(self.total_cost),
            "average_request_cost": str(
                self.average_request_cost
            ),
            "average_request_latency_ms": (
                self.average_request_latency_ms
            ),
            "highest_cost_model": (
                self.highest_cost_model
            ),
            "highest_cost_value": str(
                self.highest_cost_value
            ),
            "budget_status": self.budget_status,
            "remaining_budget": str(
                self.remaining_budget
            ),
            "provider_breakdown": (
                self.provider_breakdown
            ),
            "model_breakdown": (
                self.model_breakdown
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class UsageReportGenerator:

    generation_lock: asyncio.Lock

    generated_report_count: int = 0

    failed_report_count: int = 0

    async def generate_report(
        self,
        organization_id: str,
        token_usages: list[TokenUsage],
        budget: Budget,
        project_id: str | None = None,
        tenant_id: str | None = None,
    ) -> UsageReport:

        async with self.generation_lock:

            logger.info(
                "Generating usage report",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "project_id": project_id,
                    "tenant_id": tenant_id,
                    "usage_count": len(token_usages),
                    "budget_id": budget.budget_id,
                },
            )

            try:

                successful_requests = 0

                failed_requests = 0

                total_tokens = 0

                prompt_tokens = 0

                completion_tokens = 0

                cached_tokens = 0

                total_cost = Decimal("0")

                request_latencies: list[int] = []

                provider_breakdown: dict[
                    str,
                    dict[str, Any],
                ] = {}

                model_breakdown: dict[
                    str,
                    dict[str, Any],
                ] = {}

                highest_cost_model: str | None = None

                highest_cost_value = Decimal("0")

                for token_usage in token_usages:

                    if (
                        token_usage.status
                        == TokenUsageStatus.COMPLETED
                    ):

                        successful_requests += 1

                    else:

                        failed_requests += 1

                    total_tokens += (
                        token_usage.total_tokens
                    )

                    prompt_tokens += (
                        token_usage.prompt_tokens
                    )

                    completion_tokens += (
                        token_usage.completion_tokens
                    )

                    cached_tokens += (
                        token_usage.cached_tokens
                    )

                    total_cost += (
                        token_usage.total_cost
                    )

                    request_latencies.append(
                        token_usage.request_latency_ms
                    )

                    provider_name = (
                        token_usage.provider.value
                    )

                    if (
                        provider_name
                        not in provider_breakdown
                    ):

                        provider_breakdown[
                            provider_name
                        ] = {
                            "requests": 0,
                            "tokens": 0,
                            "cost": "0",
                        }

                    provider_breakdown[
                        provider_name
                    ]["requests"] += 1

                    provider_breakdown[
                        provider_name
                    ]["tokens"] += (
                        token_usage.total_tokens
                    )

                    provider_cost = Decimal(
                        provider_breakdown[
                            provider_name
                        ]["cost"]
                    )

                    provider_cost += (
                        token_usage.total_cost
                    )

                    provider_breakdown[
                        provider_name
                    ]["cost"] = str(
                        provider_cost
                    )

                    model_name = (
                        token_usage.model_name
                    )

                    if (
                        model_name
                        not in model_breakdown
                    ):

                        model_breakdown[
                            model_name
                        ] = {
                            "requests": 0,
                            "tokens": 0,
                            "cost": "0",
                        }

                    model_breakdown[
                        model_name
                    ]["requests"] += 1

                    model_breakdown[
                        model_name
                    ]["tokens"] += (
                        token_usage.total_tokens
                    )

                    model_cost = Decimal(
                        model_breakdown[
                            model_name
                        ]["cost"]
                    )

                    model_cost += (
                        token_usage.total_cost
                    )

                    model_breakdown[
                        model_name
                    ]["cost"] = str(
                        model_cost
                    )

                    if (
                        model_cost
                        > highest_cost_value
                    ):

                        highest_cost_value = (
                            model_cost
                        )

                        highest_cost_model = (
                            model_name
                        )

                average_request_cost = Decimal("0")

                if token_usages:

                    average_request_cost = (
                        total_cost
                        / Decimal(
                            len(token_usages)
                        )
                    )

                average_request_latency_ms = 0.0

                if request_latencies:

                    average_request_latency_ms = mean(
                        request_latencies
                    )

                budget_metrics = budget.metrics()

                usage_report = UsageReport(
                    report_id=(
                        f"usage-report-{int(datetime.now(tz=UTC).timestamp())}"
                    ),
                    organization_id=organization_id,
                    project_id=project_id,
                    tenant_id=tenant_id,
                    generated_at=datetime.now(
                        tz=UTC,
                    ),
                    total_requests=len(
                        token_usages
                    ),
                    successful_requests=(
                        successful_requests
                    ),
                    failed_requests=(
                        failed_requests
                    ),
                    total_tokens=total_tokens,
                    prompt_tokens=prompt_tokens,
                    completion_tokens=(
                        completion_tokens
                    ),
                    cached_tokens=cached_tokens,
                    total_cost=total_cost,
                    average_request_cost=(
                        average_request_cost
                    ),
                    average_request_latency_ms=(
                        average_request_latency_ms
                    ),
                    highest_cost_model=(
                        highest_cost_model
                    ),
                    highest_cost_value=(
                        highest_cost_value
                    ),
                    budget_status=(
                        budget.status.value
                    ),
                    remaining_budget=(
                        budget_metrics.remaining_budget
                    ),
                    provider_breakdown=(
                        provider_breakdown
                    ),
                    model_breakdown=(
                        model_breakdown
                    ),
                    metadata={
                        "budget_id": (
                            budget.budget_id
                        ),
                        "budget_scope": (
                            budget.scope.value
                        ),
                        "budget_period": (
                            budget.period.value
                        ),
                    },
                )

                self.generated_report_count += 1

                logger.info(
                    "Usage report generated",
                    extra={
                        "report_id": (
                            usage_report.report_id
                        ),
                        "organization_id": (
                            organization_id
                        ),
                        "total_requests": (
                            usage_report.total_requests
                        ),
                        "total_tokens": (
                            usage_report.total_tokens
                        ),
                        "total_cost": str(
                            usage_report.total_cost
                        ),
                    },
                )

                return usage_report

            except Exception as error:

                self.failed_report_count += 1

                logger.info(
                    "Usage report generation failed",
                    extra={
                        "organization_id": (
                            organization_id
                        ),
                        "error": str(error),
                        "failed_report_count": (
                            self.failed_report_count
                        ),
                    },
                )

                raise

    def metrics(self) -> dict[str, Any]:

        return {
            "generated_report_count": (
                self.generated_report_count
            ),
            "failed_report_count": (
                self.failed_report_count
            ),
        }

    def snapshot(self) -> dict[str, Any]:

        return {
            "generated_report_count": (
                self.generated_report_count
            ),
            "failed_report_count": (
                self.failed_report_count
            ),
            "metrics": self.metrics(),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_usage_report_generator(
) -> UsageReportGenerator:

    usage_report_generator = (
        UsageReportGenerator(
            generation_lock=asyncio.Lock(),
        )
    )

    logger.info(
        "Usage report generator created",
        extra={
            "generated_report_count": (
                usage_report_generator.generated_report_count
            ),
            "failed_report_count": (
                usage_report_generator.failed_report_count
            ),
        },
    )

    return usage_report_generator