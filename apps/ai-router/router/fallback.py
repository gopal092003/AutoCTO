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

from providers.anthropic import AnthropicProviderError
from providers.google import GoogleProviderError
from providers.openai import OpenAIProviderError
from router.routing_logic import AIRoutingEngine
from router.routing_logic import ProviderType
from router.routing_logic import RoutingRequest
from router.routing_logic import RoutingResult

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class FallbackReason(StrEnum):
    RATE_LIMIT = "rate_limit"

    PROVIDER_FAILURE = "provider_failure"

    TIMEOUT = "timeout"

    BUDGET_EXCEEDED = "budget_exceeded"

    POLICY_BLOCKED = "policy_blocked"

    UNKNOWN = "unknown"


=====================================================
# FALLBACK ATTEMPT
=====================================================


@dataclass(slots=True)
class FallbackAttempt:
    provider: ProviderType
    success: bool
    reason: str
    attempted_at: datetime

    def serialize_attempt(
        self,
    ) -> dict[str, Any]:
        return {
            "provider": self.provider.value,
            "success": self.success,
            "reason": self.reason,
            "attempted_at": (
                self.attempted_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_attempt()


=====================================================
# FALLBACK RESULT
=====================================================


@dataclass(slots=True)
class FallbackResult:
    successful_provider: (
        ProviderType | None
    )
    attempts: list[FallbackAttempt]
    result: RoutingResult | None
    failed: bool
    created_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "successful_provider": (
                self.successful_provider.value
                if self.successful_provider
                else None
            ),
            "attempts": [
                attempt.serialize_attempt()
                for attempt in self.attempts
            ],
            "result": (
                self.result.serialize_result()
                if self.result
                else None
            ),
            "failed": self.failed,
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "successful_provider": (
                self.successful_provider.value
                if self.successful_provider
                else None
            ),
            "attempt_count": len(
                self.attempts,
            ),
            "failed": self.failed,
            "created_at": (
                self.created_at.isoformat()
            ),
        }


=====================================================
# FALLBACK ENGINE
=====================================================


@dataclass(slots=True)
class FallbackEngine:
    routing_engine: AIRoutingEngine

    async def execute_with_fallback(
        self,
        request: RoutingRequest,
    ) -> FallbackResult:
        logger.info(
            "fallback_execution_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        attempts: list[
            FallbackAttempt
        ] = []

        provider_order = (
            self._build_provider_order(
                request=request,
            )
        )

        for provider in provider_order:
            try:
                logger.info(
                    "fallback_provider_attempt_started",
                    extra={
                        "provider": (
                            provider.value
                        ),
                    },
                )

                fallback_request = (
                    self._clone_request_with_provider(
                        request=request,
                        provider=provider,
                    )
                )

                result = (
                    await self.routing_engine.route_request(
                        request=fallback_request,
                    )
                )

                attempts.append(
                    FallbackAttempt(
                        provider=provider,
                        success=True,
                        reason="success",
                        attempted_at=datetime.now(
                            UTC,
                        ),
                    ),
                )

                logger.info(
                    "fallback_provider_attempt_succeeded",
                    extra={
                        "provider": (
                            provider.value
                        ),
                    },
                )

                return FallbackResult(
                    successful_provider=(
                        provider
                    ),
                    attempts=attempts,
                    result=result,
                    failed=False,
                    created_at=datetime.now(
                        UTC,
                    ),
                )

            except (
                OpenAIProviderError,
                AnthropicProviderError,
                GoogleProviderError,
                TimeoutError,
            ) as error:
                fallback_reason = (
                    self._resolve_fallback_reason(
                        error=error,
                    )
                )

                logger.exception(
                    "fallback_provider_attempt_failed",
                    extra={
                        "provider": (
                            provider.value
                        ),
                        "fallback_reason": (
                            fallback_reason.value
                        ),
                    },
                )

                attempts.append(
                    FallbackAttempt(
                        provider=provider,
                        success=False,
                        reason=(
                            fallback_reason.value
                        ),
                        attempted_at=datetime.now(
                            UTC,
                        ),
                    ),
                )

        logger.error(
            "fallback_execution_failed",
            extra={
                "attempts": [
                    attempt.snapshot()
                    for attempt in attempts
                ],
            },
        )

        return FallbackResult(
            successful_provider=None,
            attempts=attempts,
            result=None,
            failed=True,
            created_at=datetime.now(
                UTC,
            ),
        )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "fallback_engine": "active",
            "routing_engine": (
                await self.routing_engine.snapshot()
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _build_provider_order(
        self,
        request: RoutingRequest,
    ) -> list[ProviderType]:
        if (
            request.preferred_provider
            is not None
        ):
            remaining = [
                provider
                for provider in ProviderType
                if provider != (
                    request.preferred_provider
                )
            ]

            return [
                request.preferred_provider,
                *remaining,
            ]

        return [
            ProviderType.OPENAI,
            ProviderType.ANTHROPIC,
            ProviderType.GOOGLE,
        ]

    def _clone_request_with_provider(
        self,
        request: RoutingRequest,
        provider: ProviderType,
    ) -> RoutingRequest:
        return RoutingRequest(
            task_type=request.task_type,
            prompt=request.prompt,
            strategy=request.strategy,
            preferred_provider=provider,
            max_cost_usd=(
                request.max_cost_usd
            ),
            requires_streaming=(
                request.requires_streaming
            ),
            requires_reasoning=(
                request.requires_reasoning
            ),
            metadata=(
                request.metadata or {}
            ),
        )

    def _resolve_fallback_reason(
        self,
        error: Exception,
    ) -> FallbackReason:
        error_message = str(
            error,
        ).lower()

        if "rate limit" in error_message:
            return (
                FallbackReason.RATE_LIMIT
            )

        if "timeout" in error_message:
            return (
                FallbackReason.TIMEOUT
            )

        if "budget" in error_message:
            return (
                FallbackReason.BUDGET_EXCEEDED
            )

        if "policy" in error_message:
            return (
                FallbackReason.POLICY_BLOCKED
            )

        if isinstance(
            error,
            (
                OpenAIProviderError,
                AnthropicProviderError,
                GoogleProviderError,
            ),
        ):
            return (
                FallbackReason.PROVIDER_FAILURE
            )

        return FallbackReason.UNKNOWN


=====================================================
# FACTORY
=====================================================


def create_fallback_engine(
    routing_engine: AIRoutingEngine,
) -> FallbackEngine:
    return FallbackEngine(
        routing_engine=routing_engine,
    )