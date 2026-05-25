from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from typing import Any

import structlog

from src.domain.TokenUsage import ModelProvider
from src.domain.TokenUsage import TokenUsage
from src.infrastructure.usage_store import UsageStore


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class ProviderAggregation:

    provider: str

    request_count: int

    total_tokens: int

    total_cost: Decimal

    average_cost_per_request: Decimal

    average_tokens_per_request: float

    def snapshot(self) -> dict[str, Any]:

        return {
            "provider": self.provider,
            "request_count": self.request_count,
            "total_tokens": self.total_tokens,
            "total_cost": str(
                self.total_cost
            ),
            "average_cost_per_request": str(
                self.average_cost_per_request
            ),
            "average_tokens_per_request": (
                self.average_tokens_per_request
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class ModelAggregation:

    model_name: str

    provider: str

    request_count: int

    total_prompt_tokens: int

    total_completion_tokens: int

    total_cached_tokens: int

    total_cost: Decimal

    average_latency_ms: float

    def snapshot(self) -> dict[str, Any]:

        return {
            "model_name": self.model_name,
            "provider": self.provider,
            "request_count": self.request_count,
            "total_prompt_tokens": (
                self.total_prompt_tokens
            ),
            "total_completion_tokens": (
                self.total_completion_tokens
            ),
            "total_cached_tokens": (
                self.total_cached_tokens
            ),
            "total_cost": str(
                self.total_cost
            ),
            "average_latency_ms": (
                self.average_latency_ms
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class AggregationResult:

    organization_id: str

    generated_at: datetime

    total_requests: int

    total_tokens: int

    total_cost: Decimal

    provider_aggregations: list[
        ProviderAggregation
    ]

    model_aggregations: list[
        ModelAggregation
    ]

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "organization_id": (
                self.organization_id
            ),
            "generated_at": (
                self.generated_at.isoformat()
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
            "provider_aggregations": [
                aggregation.snapshot()
                for aggregation in (
                    self.provider_aggregations
                )
            ],
            "model_aggregations": [
                aggregation.snapshot()
                for aggregation in (
                    self.model_aggregations
                )
            ],
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class TokenUsageAggregator:

    aggregation_lock: asyncio.Lock

    aggregated_requests: int = 0

    generated_reports: int = 0

    async def aggregate_by_organization(
        self,
        organization_id: str,
        usage_store: UsageStore,
    ) -> AggregationResult:

        async with self.aggregation_lock:

            logger.info(
                "Aggregating token usage by organization",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                },
            )

            token_usages = (
                await usage_store
                .list_usage_by_organization(
                    organization_id=(
                        organization_id
                    ),
                )
            )

            provider_aggregations = (
                self._aggregate_providers(
                    token_usages=(
                        token_usages
                    ),
                )
            )

            model_aggregations = (
                self._aggregate_models(
                    token_usages=(
                        token_usages
                    ),
                )
            )

            total_tokens = sum(
                usage.total_tokens
                for usage in token_usages
            )

            total_cost = sum(
                (
                    usage.total_cost
                    for usage in token_usages
                ),
                start=Decimal("0"),
            )

            aggregation_result = (
                AggregationResult(
                    organization_id=(
                        organization_id
                    ),
                    generated_at=datetime.now(
                        tz=UTC,
                    ),
                    total_requests=len(
                        token_usages
                    ),
                    total_tokens=(
                        total_tokens
                    ),
                    total_cost=(
                        total_cost
                    ),
                    provider_aggregations=(
                        provider_aggregations
                    ),
                    model_aggregations=(
                        model_aggregations
                    ),
                    metadata={
                        "aggregation_strategy": (
                            "organization"
                        ),
                    },
                )
            )

            self.aggregated_requests += len(
                token_usages
            )

            self.generated_reports += 1

            logger.info(
                "Organization token usage aggregated",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "total_requests": (
                        aggregation_result
                        .total_requests
                    ),
                    "total_tokens": (
                        aggregation_result
                        .total_tokens
                    ),
                    "total_cost": str(
                        aggregation_result
                        .total_cost
                    ),
                },
            )

            return aggregation_result

    def _aggregate_providers(
        self,
        token_usages: list[TokenUsage],
    ) -> list[ProviderAggregation]:

        provider_totals: dict[
            str,
            dict[str, Any],
        ] = {}

        for token_usage in token_usages:

            provider_name = (
                token_usage.provider.value
            )

            if (
                provider_name
                not in provider_totals
            ):

                provider_totals[
                    provider_name
                ] = {
                    "request_count": 0,
                    "total_tokens": 0,
                    "total_cost": Decimal("0"),
                }

            provider_totals[
                provider_name
            ]["request_count"] += 1

            provider_totals[
                provider_name
            ]["total_tokens"] += (
                token_usage.total_tokens
            )

            provider_totals[
                provider_name
            ]["total_cost"] += (
                token_usage.total_cost
            )

        aggregations: list[
            ProviderAggregation
        ] = []

        for (
            provider_name,
            provider_data,
        ) in provider_totals.items():

            request_count = provider_data[
                "request_count"
            ]

            total_cost = provider_data[
                "total_cost"
            ]

            average_cost = Decimal("0")

            average_tokens = 0.0

            if request_count > 0:

                average_cost = (
                    total_cost
                    / Decimal(request_count)
                )

                average_tokens = (
                    provider_data[
                        "total_tokens"
                    ]
                    / request_count
                )

            aggregations.append(
                ProviderAggregation(
                    provider=provider_name,
                    request_count=(
                        request_count
                    ),
                    total_tokens=(
                        provider_data[
                            "total_tokens"
                        ]
                    ),
                    total_cost=(
                        total_cost
                    ),
                    average_cost_per_request=(
                        average_cost
                    ),
                    average_tokens_per_request=(
                        average_tokens
                    ),
                )
            )

        return aggregations

    def _aggregate_models(
        self,
        token_usages: list[TokenUsage],
    ) -> list[ModelAggregation]:

        model_totals: dict[
            str,
            dict[str, Any],
        ] = {}

        for token_usage in token_usages:

            model_name = (
                token_usage.model_name
            )

            if (
                model_name
                not in model_totals
            ):

                model_totals[
                    model_name
                ] = {
                    "provider": (
                        token_usage
                        .provider
                        .value
                    ),
                    "request_count": 0,
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "cached_tokens": 0,
                    "total_cost": Decimal(
                        "0"
                    ),
                    "latencies": [],
                }

            model_totals[
                model_name
            ]["request_count"] += 1

            model_totals[
                model_name
            ]["prompt_tokens"] += (
                token_usage.prompt_tokens
            )

            model_totals[
                model_name
            ]["completion_tokens"] += (
                token_usage
                .completion_tokens
            )

            model_totals[
                model_name
            ]["cached_tokens"] += (
                token_usage.cached_tokens
            )

            model_totals[
                model_name
            ]["total_cost"] += (
                token_usage.total_cost
            )

            model_totals[
                model_name
            ]["latencies"].append(
                token_usage.request_latency_ms
            )

        aggregations: list[
            ModelAggregation
        ] = []

        for (
            model_name,
            model_data,
        ) in model_totals.items():

            average_latency = 0.0

            latencies = model_data[
                "latencies"
            ]

            if latencies:

                average_latency = (
                    sum(latencies)
                    / len(latencies)
                )

            aggregations.append(
                ModelAggregation(
                    model_name=model_name,
                    provider=(
                        model_data[
                            "provider"
                        ]
                    ),
                    request_count=(
                        model_data[
                            "request_count"
                        ]
                    ),
                    total_prompt_tokens=(
                        model_data[
                            "prompt_tokens"
                        ]
                    ),
                    total_completion_tokens=(
                        model_data[
                            "completion_tokens"
                        ]
                    ),
                    total_cached_tokens=(
                        model_data[
                            "cached_tokens"
                        ]
                    ),
                    total_cost=(
                        model_data[
                            "total_cost"
                        ]
                    ),
                    average_latency_ms=(
                        average_latency
                    ),
                )
            )

        return aggregations

    async def aggregate_by_provider(
        self,
        provider: ModelProvider,
        usage_store: UsageStore,
    ) -> list[TokenUsage]:

        async with self.aggregation_lock:

            logger.info(
                "Aggregating token usage by provider",
                extra={
                    "provider": (
                        provider.value
                    ),
                },
            )

            matching_records: list[
                TokenUsage
            ] = []

            for (
                token_usage
            ) in (
                usage_store
                .usage_records
                .values()
            ):

                if (
                    token_usage.provider
                    == provider
                ):

                    matching_records.append(
                        token_usage
                    )

            logger.info(
                "Provider aggregation completed",
                extra={
                    "provider": (
                        provider.value
                    ),
                    "matching_records": len(
                        matching_records
                    ),
                },
            )

            return matching_records

    def metrics(self) -> dict[str, Any]:

        return {
            "aggregated_requests": (
                self.aggregated_requests
            ),
            "generated_reports": (
                self.generated_reports
            ),
        }

    def snapshot(self) -> dict[str, Any]:

        return {
            "aggregated_requests": (
                self.aggregated_requests
            ),
            "generated_reports": (
                self.generated_reports
            ),
            "metrics": self.metrics(),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_token_usage_aggregator(
) -> TokenUsageAggregator:

    aggregator = TokenUsageAggregator(
        aggregation_lock=asyncio.Lock(),
    )

    logger.info(
        "Token usage aggregator created",
        extra={},
    )

    return aggregator