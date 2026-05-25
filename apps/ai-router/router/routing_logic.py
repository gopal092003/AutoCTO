from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any

from providers.anthropic import AnthropicModel
from providers.anthropic import AnthropicProvider
from providers.anthropic import AnthropicRequest
from providers.google import GoogleModel
from providers.google import GoogleProvider
from providers.google import GoogleRequest
from providers.openai import OpenAIModel
from providers.openai import OpenAIProvider
from providers.openai import OpenAIRequest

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


class RoutingStrategy(StrEnum):
    COST_OPTIMIZED = "cost_optimized"

    LATENCY_OPTIMIZED = "latency_optimized"

    QUALITY_OPTIMIZED = "quality_optimized"

    BALANCED = "balanced"

    FAILOVER = "failover"


=====================================================
# REQUEST MODELS
=====================================================


@dataclass(slots=True)
class RoutingRequest:
    task_type: str
    prompt: str
    strategy: RoutingStrategy = (
        RoutingStrategy.BALANCED
    )
    preferred_provider: (
        ProviderType | None
    ) = None
    max_cost_usd: float | None = None
    requires_streaming: bool = False
    requires_reasoning: bool = False
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "task_type": self.task_type,
            "prompt_length": len(
                self.prompt,
            ),
            "strategy": (
                self.strategy.value
            ),
            "preferred_provider": (
                self.preferred_provider.value
                if self.preferred_provider
                else None
            ),
            "max_cost_usd": (
                self.max_cost_usd
            ),
            "requires_streaming": (
                self.requires_streaming
            ),
            "requires_reasoning": (
                self.requires_reasoning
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
# ROUTING DECISION
=====================================================


@dataclass(slots=True)
class RoutingDecision:
    provider: ProviderType
    model: str
    reason: str
    estimated_cost_usd: float
    estimated_latency_ms: int
    created_at: datetime

    def serialize_decision(
        self,
    ) -> dict[str, Any]:
        return {
            "provider": (
                self.provider.value
            ),
            "model": self.model,
            "reason": self.reason,
            "estimated_cost_usd": (
                self.estimated_cost_usd
            ),
            "estimated_latency_ms": (
                self.estimated_latency_ms
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_decision()


=====================================================
# ROUTING RESULT
=====================================================


@dataclass(slots=True)
class RoutingResult:
    decision: RoutingDecision
    provider_response: dict[str, Any]
    completed_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "decision": (
                self.decision.serialize_decision()
            ),
            "provider_response": (
                self.provider_response
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "decision": (
                self.decision.snapshot()
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }


=====================================================
# ROUTING ENGINE
=====================================================


@dataclass(slots=True)
class AIRoutingEngine:
    openai_provider: OpenAIProvider
    anthropic_provider: AnthropicProvider
    google_provider: GoogleProvider

    async def route_request(
        self,
        request: RoutingRequest,
    ) -> RoutingResult:
        logger.info(
            "ai_routing_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        decision = await self._select_provider(
            request=request,
        )

        logger.info(
            "ai_routing_decision_created",
            extra={
                "decision": (
                    decision.snapshot()
                ),
            },
        )

        provider_response = (
            await self._execute_provider_request(
                request=request,
                decision=decision,
            )
        )

        result = RoutingResult(
            decision=decision,
            provider_response=(
                provider_response
            ),
            completed_at=datetime.now(
                UTC,
            ),
        )

        logger.info(
            "ai_routing_completed",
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
            "routing_engine": (
                "active"
            ),
            "providers": {
                "openai": (
                    await self.openai_provider.snapshot()
                ),
                "anthropic": (
                    await self.anthropic_provider.snapshot()
                ),
                "google": (
                    await self.google_provider.snapshot()
                ),
            },
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _select_provider(
        self,
        request: RoutingRequest,
    ) -> RoutingDecision:
        if (
            request.preferred_provider
            is not None
        ):
            return await self._build_preferred_decision(
                request=request,
            )

        if (
            request.strategy ==
            RoutingStrategy.COST_OPTIMIZED
        ):
            return (
                self._build_cost_optimized_decision()
            )

        if (
            request.strategy ==
            RoutingStrategy.LATENCY_OPTIMIZED
        ):
            return (
                self._build_latency_optimized_decision()
            )

        if (
            request.strategy ==
            RoutingStrategy.QUALITY_OPTIMIZED
        ):
            return (
                self._build_quality_optimized_decision()
            )

        if (
            request.requires_reasoning
        ):
            return (
                self._build_reasoning_decision()
            )

        return (
            self._build_balanced_decision()
        )

    async def _execute_provider_request(
        self,
        request: RoutingRequest,
        decision: RoutingDecision,
    ) -> dict[str, Any]:
        logger.info(
            "provider_execution_started",
            extra={
                "provider": (
                    decision.provider.value
                ),
                "model": (
                    decision.model
                ),
            },
        )

        if (
            decision.provider ==
            ProviderType.OPENAI
        ):
            openai_request = OpenAIRequest(
                model=OpenAIModel(
                    decision.model,
                ),
                messages=[],
            )

            response = (
                await self.openai_provider.generate(
                    request=openai_request,
                )
            )

            return (
                response.serialize_response()
            )

        if (
            decision.provider ==
            ProviderType.ANTHROPIC
        ):
            anthropic_request = (
                AnthropicRequest(
                    model=AnthropicModel(
                        decision.model,
                    ),
                    system_prompt=(
                        "AutoCTO AI Router"
                    ),
                    messages=[],
                )
            )

            response = (
                await self.anthropic_provider.generate(
                    request=anthropic_request,
                )
            )

            return (
                response.serialize_response()
            )

        google_request = GoogleRequest(
            model=GoogleModel(
                decision.model,
            ),
            messages=[],
        )

        response = (
            await self.google_provider.generate(
                request=google_request,
            )
        )

        return response.serialize_response()

    async def _build_preferred_decision(
        self,
        request: RoutingRequest,
    ) -> RoutingDecision:
        provider = (
            request.preferred_provider
        )

        if provider == ProviderType.OPENAI:
            return RoutingDecision(
                provider=provider,
                model=(
                    OpenAIModel.GPT_4O.value
                ),
                reason=(
                    "preferred_provider_selected"
                ),
                estimated_cost_usd=0.02,
                estimated_latency_ms=1200,
                created_at=datetime.now(
                    UTC,
                ),
            )

        if (
            provider ==
            ProviderType.ANTHROPIC
        ):
            return RoutingDecision(
                provider=provider,
                model=(
                    AnthropicModel.CLAUDE_3_SONNET.value
                ),
                reason=(
                    "preferred_provider_selected"
                ),
                estimated_cost_usd=0.018,
                estimated_latency_ms=1500,
                created_at=datetime.now(
                    UTC,
                ),
            )

        return RoutingDecision(
            provider=ProviderType.GOOGLE,
            model=(
                GoogleModel.GEMINI_1_5_FLASH.value
            ),
            reason=(
                "preferred_provider_selected"
            ),
            estimated_cost_usd=0.008,
            estimated_latency_ms=800,
            created_at=datetime.now(
                UTC,
            ),
        )

    def _build_cost_optimized_decision(
        self,
    ) -> RoutingDecision:
        return RoutingDecision(
            provider=ProviderType.GOOGLE,
            model=(
                GoogleModel.GEMINI_1_5_FLASH.value
            ),
            reason="lowest_cost_provider",
            estimated_cost_usd=0.004,
            estimated_latency_ms=700,
            created_at=datetime.now(
                UTC,
            ),
        )

    def _build_latency_optimized_decision(
        self,
    ) -> RoutingDecision:
        return RoutingDecision(
            provider=ProviderType.OPENAI,
            model=(
                OpenAIModel.GPT_4O_MINI.value
            ),
            reason=(
                "lowest_latency_provider"
            ),
            estimated_cost_usd=0.006,
            estimated_latency_ms=500,
            created_at=datetime.now(
                UTC,
            ),
        )

    def _build_quality_optimized_decision(
        self,
    ) -> RoutingDecision:
        return RoutingDecision(
            provider=ProviderType.ANTHROPIC,
            model=(
                AnthropicModel.CLAUDE_3_OPUS.value
            ),
            reason=(
                "highest_reasoning_quality"
            ),
            estimated_cost_usd=0.05,
            estimated_latency_ms=2200,
            created_at=datetime.now(
                UTC,
            ),
        )

    def _build_reasoning_decision(
        self,
    ) -> RoutingDecision:
        return RoutingDecision(
            provider=ProviderType.ANTHROPIC,
            model=(
                AnthropicModel.CLAUDE_3_SONNET.value
            ),
            reason=(
                "reasoning_optimized_selection"
            ),
            estimated_cost_usd=0.02,
            estimated_latency_ms=1700,
            created_at=datetime.now(
                UTC,
            ),
        )

    def _build_balanced_decision(
        self,
    ) -> RoutingDecision:
        return RoutingDecision(
            provider=ProviderType.OPENAI,
            model=(
                OpenAIModel.GPT_4O.value
            ),
            reason=(
                "balanced_default_selection"
            ),
            estimated_cost_usd=0.012,
            estimated_latency_ms=1100,
            created_at=datetime.now(
                UTC,
            ),
        )


=====================================================
# FACTORY
=====================================================


def create_ai_routing_engine(
    openai_provider: OpenAIProvider,
    anthropic_provider: AnthropicProvider,
    google_provider: GoogleProvider,
) -> AIRoutingEngine:
    return AIRoutingEngine(
        openai_provider=openai_provider,
        anthropic_provider=(
            anthropic_provider
        ),
        google_provider=google_provider,
    )