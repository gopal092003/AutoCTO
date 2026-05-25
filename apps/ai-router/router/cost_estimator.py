from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class ProviderType(StrEnum):
    OPENAI = "openai"

    ANTHROPIC = "anthropic"

    GOOGLE = "google"


=====================================================
# TOKEN PRICING MODELS
=====================================================


@dataclass(slots=True)
class ModelPricing:
    provider: ProviderType
    model: str
    input_cost_per_1k_tokens: Decimal
    output_cost_per_1k_tokens: Decimal
    context_window: int
    supports_streaming: bool

    def serialize_pricing(
        self,
    ) -> dict[str, Any]:
        return {
            "provider": self.provider.value,
            "model": self.model,
            "input_cost_per_1k_tokens": str(
                self.input_cost_per_1k_tokens,
            ),
            "output_cost_per_1k_tokens": str(
                self.output_cost_per_1k_tokens,
            ),
            "context_window": (
                self.context_window
            ),
            "supports_streaming": (
                self.supports_streaming
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_pricing()


=====================================================
# COST ESTIMATION REQUEST
=====================================================


@dataclass(slots=True)
class CostEstimationRequest:
    provider: ProviderType
    model: str
    estimated_input_tokens: int
    estimated_output_tokens: int
    requires_streaming: bool = False
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "provider": self.provider.value,
            "model": self.model,
            "estimated_input_tokens": (
                self.estimated_input_tokens
            ),
            "estimated_output_tokens": (
                self.estimated_output_tokens
            ),
            "requires_streaming": (
                self.requires_streaming
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_request()


=====================================================
# COST ESTIMATION RESULT
=====================================================


@dataclass(slots=True)
class CostEstimationResult:
    provider: ProviderType
    model: str
    estimated_input_cost_usd: Decimal
    estimated_output_cost_usd: Decimal
    estimated_total_cost_usd: Decimal
    estimated_input_tokens: int
    estimated_output_tokens: int
    created_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "provider": self.provider.value,
            "model": self.model,
            "estimated_input_cost_usd": str(
                self.estimated_input_cost_usd,
            ),
            "estimated_output_cost_usd": str(
                self.estimated_output_cost_usd,
            ),
            "estimated_total_cost_usd": str(
                self.estimated_total_cost_usd,
            ),
            "estimated_input_tokens": (
                self.estimated_input_tokens
            ),
            "estimated_output_tokens": (
                self.estimated_output_tokens
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_result()


=====================================================
# COST ESTIMATOR
=====================================================


@dataclass(slots=True)
class CostEstimator:
    pricing_table: dict[
        str,
        ModelPricing
    ]

    async def estimate_cost(
        self,
        request: CostEstimationRequest,
    ) -> CostEstimationResult:
        logger.info(
            "cost_estimation_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        pricing = self._resolve_pricing(
            provider=request.provider,
            model=request.model,
        )

        input_cost = (
            Decimal(
                request.estimated_input_tokens,
            )
            / Decimal(1000)
        ) * pricing.input_cost_per_1k_tokens

        output_cost = (
            Decimal(
                request.estimated_output_tokens,
            )
            / Decimal(1000)
        ) * pricing.output_cost_per_1k_tokens

        total_cost = (
            input_cost +
            output_cost
        )

        result = CostEstimationResult(
            provider=request.provider,
            model=request.model,
            estimated_input_cost_usd=(
                input_cost.quantize(
                    Decimal("0.000001"),
                )
            ),
            estimated_output_cost_usd=(
                output_cost.quantize(
                    Decimal("0.000001"),
                )
            ),
            estimated_total_cost_usd=(
                total_cost.quantize(
                    Decimal("0.000001"),
                )
            ),
            estimated_input_tokens=(
                request.estimated_input_tokens
            ),
            estimated_output_tokens=(
                request.estimated_output_tokens
            ),
            created_at=datetime.now(
                UTC,
            ),
        )

        logger.info(
            "cost_estimation_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "pricing_models": list(
                self.pricing_table.keys(),
            ),
            "pricing_model_count": len(
                self.pricing_table,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _resolve_pricing(
        self,
        provider: ProviderType,
        model: str,
    ) -> ModelPricing:
        pricing_key = (
            f"{provider.value}:{model}"
        )

        pricing = self.pricing_table.get(
            pricing_key,
        )

        if pricing is None:
            logger.error(
                "model_pricing_not_found",
                extra={
                    "provider": (
                        provider.value
                    ),
                    "model": model,
                },
            )

            raise ValueError(
                (
                    "Pricing configuration "
                    f"not found for {pricing_key}"
                ),
            )

        return pricing


=====================================================
# DEFAULT PRICING TABLE
=====================================================


def create_default_pricing_table(
) -> dict[str, ModelPricing]:
    pricing_models = [
        ModelPricing(
            provider=ProviderType.OPENAI,
            model="gpt-4o",
            input_cost_per_1k_tokens=(
                Decimal("0.005")
            ),
            output_cost_per_1k_tokens=(
                Decimal("0.015")
            ),
            context_window=128000,
            supports_streaming=True,
        ),
        ModelPricing(
            provider=ProviderType.OPENAI,
            model="gpt-4o-mini",
            input_cost_per_1k_tokens=(
                Decimal("0.00015")
            ),
            output_cost_per_1k_tokens=(
                Decimal("0.0006")
            ),
            context_window=128000,
            supports_streaming=True,
        ),
        ModelPricing(
            provider=ProviderType.ANTHROPIC,
            model="claude-3-7-sonnet-20250219",
            input_cost_per_1k_tokens=(
                Decimal("0.003")
            ),
            output_cost_per_1k_tokens=(
                Decimal("0.015")
            ),
            context_window=200000,
            supports_streaming=True,
        ),
        ModelPricing(
            provider=ProviderType.ANTHROPIC,
            model="claude-3-haiku-20240307",
            input_cost_per_1k_tokens=(
                Decimal("0.00025")
            ),
            output_cost_per_1k_tokens=(
                Decimal("0.00125")
            ),
            context_window=200000,
            supports_streaming=True,
        ),
        ModelPricing(
            provider=ProviderType.GOOGLE,
            model="gemini-1.5-flash",
            input_cost_per_1k_tokens=(
                Decimal("0.000075")
            ),
            output_cost_per_1k_tokens=(
                Decimal("0.0003")
            ),
            context_window=1000000,
            supports_streaming=True,
        ),
        ModelPricing(
            provider=ProviderType.GOOGLE,
            model="gemini-2.0-flash",
            input_cost_per_1k_tokens=(
                Decimal("0.0001")
            ),
            output_cost_per_1k_tokens=(
                Decimal("0.0004")
            ),
            context_window=1000000,
            supports_streaming=True,
        ),
    ]

    return {
        (
            f"{pricing.provider.value}:"
            f"{pricing.model}"
        ): pricing
        for pricing in pricing_models
    }


=====================================================
# FACTORY
=====================================================


def create_cost_estimator(
) -> CostEstimator:
    return CostEstimator(
        pricing_table=(
            create_default_pricing_table()
        ),
    )