from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import structlog
import yaml

from src.domain.TokenUsage import ModelProvider
from src.domain.TokenUsage import TokenUsage


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class ModelPricing:

    provider: str

    model: str

    prompt_per_1k_tokens: Decimal

    completion_per_1k_tokens: Decimal

    cached_prompt_per_1k_tokens: Decimal

    max_context_tokens: int

    max_output_tokens: int

    capabilities: list[str]

    regions: list[str]

    status: str

    def snapshot(self) -> dict[str, Any]:

        return {
            "provider": self.provider,
            "model": self.model,
            "prompt_per_1k_tokens": str(
                self.prompt_per_1k_tokens
            ),
            "completion_per_1k_tokens": str(
                self.completion_per_1k_tokens
            ),
            "cached_prompt_per_1k_tokens": str(
                self.cached_prompt_per_1k_tokens
            ),
            "max_context_tokens": (
                self.max_context_tokens
            ),
            "max_output_tokens": (
                self.max_output_tokens
            ),
            "capabilities": self.capabilities,
            "regions": self.regions,
            "status": self.status,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class TrackingEstimate:

    estimated_prompt_cost: Decimal

    estimated_completion_cost: Decimal

    estimated_cached_cost: Decimal

    estimated_total_cost: Decimal

    total_tokens: int

    billable_tokens: int

    model_name: str

    provider: str

    def snapshot(self) -> dict[str, Any]:

        return {
            "estimated_prompt_cost": str(
                self.estimated_prompt_cost
            ),
            "estimated_completion_cost": str(
                self.estimated_completion_cost
            ),
            "estimated_cached_cost": str(
                self.estimated_cached_cost
            ),
            "estimated_total_cost": str(
                self.estimated_total_cost
            ),
            "total_tokens": self.total_tokens,
            "billable_tokens": (
                self.billable_tokens
            ),
            "model_name": self.model_name,
            "provider": self.provider,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class TokenTracker:

    pricing_config_path: Path

    pricing_models: dict[str, ModelPricing]

    tracker_lock: asyncio.Lock

    loaded_at: datetime

    tracked_requests: int = 0

    total_estimated_cost: Decimal = Decimal("0")

    async def load_pricing_models(
        self,
    ) -> None:

        async with self.tracker_lock:

            logger.info(
                "Loading model pricing configuration",
                extra={
                    "pricing_config_path": str(
                        self.pricing_config_path
                    ),
                },
            )

            with self.pricing_config_path.open(
                mode="r",
                encoding="utf-8",
            ) as pricing_file:

                pricing_config = yaml.safe_load(
                    pricing_file,
                )

            loaded_models: dict[
                str,
                ModelPricing,
            ] = {}

            for (
                provider_name,
                provider_models,
            ) in pricing_config.items():

                if (
                    provider_name
                    == "routing_profiles"
                ):

                    continue

                for (
                    model_name,
                    model_configuration,
                ) in provider_models.items():

                    pricing = (
                        model_configuration[
                            "pricing"
                        ]
                    )

                    limits = (
                        model_configuration[
                            "limits"
                        ]
                    )

                    pricing_model = (
                        ModelPricing(
                            provider=(
                                model_configuration[
                                    "provider"
                                ]
                            ),
                            model=(
                                model_configuration[
                                    "model"
                                ]
                            ),
                            prompt_per_1k_tokens=Decimal(
                                str(
                                    pricing[
                                        "prompt_per_1k_tokens"
                                    ]
                                )
                            ),
                            completion_per_1k_tokens=Decimal(
                                str(
                                    pricing[
                                        "completion_per_1k_tokens"
                                    ]
                                )
                            ),
                            cached_prompt_per_1k_tokens=Decimal(
                                str(
                                    pricing[
                                        "cached_prompt_per_1k_tokens"
                                    ]
                                )
                            ),
                            max_context_tokens=(
                                limits[
                                    "max_context_tokens"
                                ]
                            ),
                            max_output_tokens=(
                                limits[
                                    "max_output_tokens"
                                ]
                            ),
                            capabilities=(
                                model_configuration[
                                    "capabilities"
                                ]
                            ),
                            regions=(
                                model_configuration[
                                    "regions"
                                ]
                            ),
                            status=(
                                model_configuration[
                                    "status"
                                ]
                            ),
                        )
                    )

                    loaded_models[
                        model_name
                    ] = pricing_model

            self.pricing_models = (
                loaded_models
            )

            self.loaded_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Model pricing configuration loaded",
                extra={
                    "loaded_models": len(
                        loaded_models
                    ),
                    "loaded_at": (
                        self.loaded_at.isoformat()
                    ),
                },
            )

    async def estimate_usage_cost(
        self,
        provider: ModelProvider,
        model_name: str,
        prompt_tokens: int,
        completion_tokens: int,
        cached_tokens: int = 0,
    ) -> TrackingEstimate:

        async with self.tracker_lock:

            pricing_model = (
                self.pricing_models.get(
                    model_name,
                )
            )

            if pricing_model is None:

                raise ValueError(
                    f"Pricing model not found for model: {model_name}"
                )

            if (
                pricing_model.provider
                != provider.value
            ):

                raise ValueError(
                    "Provider mismatch for pricing model"
                )

            prompt_cost = (
                Decimal(prompt_tokens)
                / Decimal("1000")
            ) * (
                pricing_model
                .prompt_per_1k_tokens
            )

            completion_cost = (
                Decimal(completion_tokens)
                / Decimal("1000")
            ) * (
                pricing_model
                .completion_per_1k_tokens
            )

            cached_cost = (
                Decimal(cached_tokens)
                / Decimal("1000")
            ) * (
                pricing_model
                .cached_prompt_per_1k_tokens
            )

            total_cost = (
                prompt_cost
                + completion_cost
                + cached_cost
            )

            total_tokens = (
                prompt_tokens
                + completion_tokens
            )

            billable_tokens = (
                total_tokens
                - cached_tokens
            )

            self.tracked_requests += 1

            self.total_estimated_cost += (
                total_cost
            )

            estimate = TrackingEstimate(
                estimated_prompt_cost=(
                    prompt_cost
                ),
                estimated_completion_cost=(
                    completion_cost
                ),
                estimated_cached_cost=(
                    cached_cost
                ),
                estimated_total_cost=(
                    total_cost
                ),
                total_tokens=total_tokens,
                billable_tokens=(
                    billable_tokens
                ),
                model_name=model_name,
                provider=provider.value,
            )

            logger.info(
                "Token usage cost estimated",
                extra={
                    "provider": provider.value,
                    "model_name": model_name,
                    "prompt_tokens": (
                        prompt_tokens
                    ),
                    "completion_tokens": (
                        completion_tokens
                    ),
                    "cached_tokens": (
                        cached_tokens
                    ),
                    "estimated_total_cost": str(
                        total_cost
                    ),
                },
            )

            return estimate

    async def validate_usage_limits(
        self,
        token_usage: TokenUsage,
    ) -> bool:

        async with self.tracker_lock:

            pricing_model = (
                self.pricing_models.get(
                    token_usage.model_name,
                )
            )

            if pricing_model is None:

                logger.info(
                    "Usage limit validation failed",
                    extra={
                        "usage_id": (
                            token_usage.usage_id
                        ),
                        "reason": (
                            "pricing_model_not_found"
                        ),
                    },
                )

                return False

            context_limit_exceeded = (
                token_usage.total_tokens
                > pricing_model
                .max_context_tokens
            )

            output_limit_exceeded = (
                token_usage.completion_tokens
                > pricing_model
                .max_output_tokens
            )

            valid_usage = not (
                context_limit_exceeded
                or output_limit_exceeded
            )

            logger.info(
                "Usage limits validated",
                extra={
                    "usage_id": (
                        token_usage.usage_id
                    ),
                    "model_name": (
                        token_usage.model_name
                    ),
                    "valid_usage": valid_usage,
                    "context_limit_exceeded": (
                        context_limit_exceeded
                    ),
                    "output_limit_exceeded": (
                        output_limit_exceeded
                    ),
                },
            )

            return valid_usage

    def metrics(self) -> dict[str, Any]:

        return {
            "tracked_requests": (
                self.tracked_requests
            ),
            "total_estimated_cost": str(
                self.total_estimated_cost
            ),
            "loaded_models": len(
                self.pricing_models
            ),
            "loaded_at": (
                self.loaded_at.isoformat()
            ),
        }

    def snapshot(self) -> dict[str, Any]:

        return {
            "pricing_config_path": str(
                self.pricing_config_path
            ),
            "pricing_models": {
                model_name: (
                    pricing_model.snapshot()
                )
                for (
                    model_name,
                    pricing_model
                ) in self.pricing_models.items()
            },
            "tracked_requests": (
                self.tracked_requests
            ),
            "total_estimated_cost": str(
                self.total_estimated_cost
            ),
            "loaded_at": (
                self.loaded_at.isoformat()
            ),
            "metrics": self.metrics(),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


async def create_token_tracker(
    pricing_config_path: Path,
) -> TokenTracker:

    tracker = TokenTracker(
        pricing_config_path=(
            pricing_config_path
        ),
        pricing_models={},
        tracker_lock=asyncio.Lock(),
        loaded_at=datetime.now(
            tz=UTC,
        ),
    )

    await tracker.load_pricing_models()

    logger.info(
        "Token tracker created",
        extra={
            "pricing_config_path": str(
                pricing_config_path
            ),
            "loaded_models": len(
                tracker.pricing_models
            ),
        },
    )

    return tracker