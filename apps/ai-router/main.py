from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from providers.anthropic import AnthropicProvider
from providers.anthropic import create_anthropic_provider
from providers.google import GoogleProvider
from providers.google import create_google_provider
from providers.openai import OpenAIProvider
from providers.openai import create_openai_provider
from router.cost_estimator import CostEstimator
from router.cost_estimator import create_cost_estimator
from router.fallback import FallbackEngine
from router.fallback import create_fallback_engine
from router.routing_logic import AIRoutingEngine
from router.routing_logic import create_ai_routing_engine
from streaming.aggregator import StreamAggregator
from streaming.aggregator import create_stream_aggregator
from streaming.handler import StreamingHandler
from streaming.handler import create_streaming_handler

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
)

=====================================================
# SETTINGS
=====================================================


@dataclass(slots=True)
class AIRouterSettings:
    openai_api_key: str
    anthropic_api_key: str
    google_api_key: str
    host: str = "0.0.0.0"
    port: int = 8093
    service_name: str = "ai-router"

    def serialize_settings(
        self,
    ) -> dict[str, Any]:
        return {
            "host": self.host,
            "port": self.port,
            "service_name": (
                self.service_name
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_settings()


=====================================================
# RUNTIME
=====================================================


@dataclass(slots=True)
class AIRouterRuntime:
    settings: AIRouterSettings

    openai_provider: OpenAIProvider
    anthropic_provider: AnthropicProvider
    google_provider: GoogleProvider

    routing_engine: AIRoutingEngine
    fallback_engine: FallbackEngine
    cost_estimator: CostEstimator

    streaming_handler: StreamingHandler
    stream_aggregator: StreamAggregator

    started_at: datetime

    async def startup(
        self,
    ) -> None:
        logger.info(
            "ai_router_runtime_startup",
            extra={
                "settings": (
                    self.settings.snapshot()
                ),
            },
        )

        await self.openai_provider.startup()

        await self.anthropic_provider.startup()

        await self.google_provider.startup()

        await self.stream_aggregator.startup()

        logger.info(
            "ai_router_runtime_started",
        )

    async def shutdown(
        self,
    ) -> None:
        logger.info(
            "ai_router_runtime_shutdown",
        )

        await self.openai_provider.shutdown()

        await self.anthropic_provider.shutdown()

        await self.google_provider.shutdown()

        await self.stream_aggregator.shutdown()

        logger.info(
            "ai_router_runtime_stopped",
        )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                self.settings.service_name
            ),
            "started_at": (
                self.started_at.isoformat()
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
            "routing_engine": (
                await self.routing_engine.snapshot()
            ),
            "fallback_engine": (
                await self.fallback_engine.snapshot()
            ),
            "cost_estimator": (
                await self.cost_estimator.snapshot()
            ),
            "streaming_handler": (
                await self.streaming_handler.snapshot()
            ),
            "stream_aggregator": (
                await self.stream_aggregator.snapshot()
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# GLOBAL RUNTIME
=====================================================

runtime: AIRouterRuntime | None = None

=====================================================
# FACTORY
=====================================================


def create_settings(
) -> AIRouterSettings:
    return AIRouterSettings(
        openai_api_key="replace-me",
        anthropic_api_key="replace-me",
        google_api_key="replace-me",
    )


def create_runtime(
    settings: AIRouterSettings,
) -> AIRouterRuntime:
    openai_provider = (
        create_openai_provider(
            api_key=(
                settings.openai_api_key
            ),
        )
    )

    anthropic_provider = (
        create_anthropic_provider(
            api_key=(
                settings.anthropic_api_key
            ),
        )
    )

    google_provider = (
        create_google_provider(
            api_key=(
                settings.google_api_key
            ),
        )
    )

    routing_engine = (
        create_ai_routing_engine(
            openai_provider=(
                openai_provider
            ),
            anthropic_provider=(
                anthropic_provider
            ),
            google_provider=(
                google_provider
            ),
        )
    )

    fallback_engine = (
        create_fallback_engine(
            routing_engine=(
                routing_engine
            ),
        )
    )

    cost_estimator = (
        create_cost_estimator()
    )

    streaming_handler = (
        create_streaming_handler(
            routing_engine=(
                routing_engine
            ),
        )
    )

    stream_aggregator = (
        create_stream_aggregator()
    )

    return AIRouterRuntime(
        settings=settings,
        openai_provider=(
            openai_provider
        ),
        anthropic_provider=(
            anthropic_provider
        ),
        google_provider=(
            google_provider
        ),
        routing_engine=(
            routing_engine
        ),
        fallback_engine=(
            fallback_engine
        ),
        cost_estimator=(
            cost_estimator
        ),
        streaming_handler=(
            streaming_handler
        ),
        stream_aggregator=(
            stream_aggregator
        ),
        started_at=datetime.now(
            UTC,
        ),
    )


=====================================================
# FASTAPI LIFESPAN
=====================================================


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    global runtime

    settings = create_settings()

    runtime = create_runtime(
        settings=settings,
    )

    await runtime.startup()

    yield

    if runtime is not None:
        await runtime.shutdown()


=====================================================
# FASTAPI APPLICATION
=====================================================

app = FastAPI(
    title="AutoCTO AI Router",
    version="0.1.0",
    lifespan=lifespan,
    default_response_class=(
        ORJSONResponse
    ),
)

=====================================================
# HEALTH ENDPOINT
=====================================================


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "status": "unavailable",
        }

    openai_healthy = (
        await runtime.openai_provider.healthcheck()
    )

    anthropic_healthy = (
        await runtime.anthropic_provider.healthcheck()
    )

    google_healthy = (
        await runtime.google_provider.healthcheck()
    )

    all_healthy = all(
        [
            openai_healthy,
            anthropic_healthy,
            google_healthy,
        ],
    )

    return {
        "service": "ai-router",
        "status": (
            "healthy"
            if all_healthy
            else "degraded"
        ),
        "providers": {
            "openai": (
                openai_healthy
            ),
            "anthropic": (
                anthropic_healthy
            ),
            "google": (
                google_healthy
            ),
        },
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# DIAGNOSTICS ENDPOINT
=====================================================


@app.get(
    "/v1/diagnostics",
)
async def diagnostics(
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "status": "runtime_unavailable",
        }

    return await runtime.snapshot()


=====================================================
# ROOT ENDPOINT
=====================================================


@app.get(
    "/",
)
async def root(
) -> dict[str, Any]:
    return {
        "service": "autocto-ai-router",
        "status": "running",
        "version": "0.1.0",
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# MAIN ENTRYPOINT
=====================================================


def main(
) -> None:
    import uvicorn

    settings = create_settings()

    logger.info(
        "starting_ai_router_service",
        extra={
            "settings": (
                settings.snapshot()
            ),
        },
    )

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


if __name__ == "__main__":
    main()