"""
=========================================================
Health Router
=========================================================
"""

from __future__ import annotations

import platform
import time
from datetime import UTC
from datetime import datetime
from typing import Any

from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from autocto_api_gateway.config import (
    Settings,
)
from autocto_api_gateway.src.infrastructure.cache.redis_adapter import (
    RedisAdapter,
)
from autocto_api_gateway.src.infrastructure.messaging.kafka_publisher import (
    KafkaPublisher,
)


router = APIRouter(
    prefix="/health",
    tags=["health"],
)


START_TIME = time.time()


def get_settings() -> Settings:
    """
    =====================================================
    Settings Dependency
    =====================================================
    """

    return Settings()


def get_redis() -> RedisAdapter:
    """
    =====================================================
    Redis Dependency
    =====================================================
    """

    raise NotImplementedError(
        "Redis dependency not configured"
    )


def get_kafka() -> KafkaPublisher:
    """
    =====================================================
    Kafka Dependency
    =====================================================
    """

    raise NotImplementedError(
        "Kafka dependency not configured"
    )


@router.get(
    "",
    status_code=status.HTTP_200_OK,
)
async def healthcheck() -> dict[str, Any]:
    """
    =====================================================
    Basic Healthcheck
    =====================================================
    """

    return {
        "status": "ok",
        "timestamp": (
            datetime.now(
                UTC
            ).isoformat()
        ),
    }


@router.get(
    "/live",
    status_code=status.HTTP_200_OK,
)
async def liveness_probe() -> dict[str, Any]:
    """
    =====================================================
    Kubernetes Liveness Probe
    =====================================================
    """

    uptime_seconds = int(
        time.time()
        - START_TIME
    )

    return {
        "status": "alive",
        "uptime_seconds": (
            uptime_seconds
        ),
    }


@router.get(
    "/ready",
    status_code=status.HTTP_200_OK,
)
async def readiness_probe(
    redis: RedisAdapter = Depends(
        get_redis
    ),
    kafka: KafkaPublisher = Depends(
        get_kafka
    ),
) -> dict[str, Any]:
    """
    =====================================================
    Kubernetes Readiness Probe
    =====================================================
    """

    redis_health = (
        await redis.healthcheck()
    )

    kafka_health = (
        await kafka.healthcheck()
    )

    healthy = all(
        [
            redis_health.get(
                "healthy",
                False,
            ),
            kafka_health.get(
                "healthy",
                False,
            ),
        ]
    )

    return {
        "status": (
            "ready"
            if healthy
            else "degraded"
        ),
        "services": {
            "redis": (
                redis_health
            ),
            "kafka": (
                kafka_health
            ),
        },
    }


@router.get(
    "/detailed",
    status_code=status.HTTP_200_OK,
)
async def detailed_healthcheck(
    settings: Settings = Depends(
        get_settings
    ),
    redis: RedisAdapter = Depends(
        get_redis
    ),
    kafka: KafkaPublisher = Depends(
        get_kafka
    ),
) -> dict[str, Any]:
    """
    =====================================================
    Detailed System Healthcheck
    =====================================================
    """

    redis_health = (
        await redis.healthcheck()
    )

    kafka_health = (
        await kafka.healthcheck()
    )

    uptime_seconds = int(
        time.time()
        - START_TIME
    )

    overall_status = (
        "healthy"
    )

    if not all(
        [
            redis_health.get(
                "healthy",
                False,
            ),
            kafka_health.get(
                "healthy",
                False,
            ),
        ]
    ):
        overall_status = (
            "degraded"
        )

    return {
        "status": overall_status,
        "timestamp": (
            datetime.now(
                UTC
            ).isoformat()
        ),
        "uptime_seconds": (
            uptime_seconds
        ),
        "application": {
            "name": (
                settings.APP_NAME
            ),
            "environment": (
                settings.ENVIRONMENT
            ),
            "debug": (
                settings.DEBUG
            ),
        },
        "runtime": {
            "python_version": (
                platform.python_version()
            ),
            "platform": (
                platform.platform()
            ),
        },
        "services": {
            "redis": (
                redis_health
            ),
            "kafka": (
                kafka_health
            ),
        },
    }


@router.get(
    "/metrics",
    status_code=status.HTTP_200_OK,
)
async def metrics(
    redis: RedisAdapter = Depends(
        get_redis
    ),
) -> dict[str, Any]:
    """
    =====================================================
    Lightweight Metrics Endpoint
    =====================================================
    """

    redis_health = (
        await redis.healthcheck()
    )

    uptime_seconds = int(
        time.time()
        - START_TIME
    )

    return {
        "uptime_seconds": (
            uptime_seconds
        ),
        "timestamp": (
            datetime.now(
                UTC
            ).isoformat()
        ),
        "cache_latency_ms": (
            redis_health.get(
                "latency_ms"
            )
        ),
        "cache_healthy": (
            redis_health.get(
                "healthy"
            )
        ),
    }