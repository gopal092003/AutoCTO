"""
=========================================================
Internal Admin Router
=========================================================
"""

from __future__ import annotations

import asyncio
import platform
import sys
from datetime import UTC
from datetime import datetime
from typing import Any

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Query
from fastapi import Request
from fastapi import status
from pydantic import BaseModel
from pydantic import Field

from autocto_api_gateway.config import (
    Settings,
)
from autocto_api_gateway.src.infrastructure.cache.redis_adapter import (
    RedisAdapter,
)
from autocto_api_gateway.src.infrastructure.messaging.kafka_publisher import (
    KafkaPublisher,
)
from autocto_api_gateway.src.interfaces.middleware.auth import (
    AuthenticatedUser,
)
from autocto_api_gateway.src.interfaces.middleware.auth import (
    get_authenticated_user,
)
from autocto_api_gateway.src.interfaces.middleware.auth import (
    require_permission,
)
from autocto_api_gateway.src.interfaces.middleware.request_id import (
    get_correlation_id,
)


router = APIRouter(
    prefix="/internal/admin",
    tags=["internal-admin"],
)


"""
=========================================================
Request Models
=========================================================
"""


class FeatureFlagRequest(
    BaseModel
):
    """
    Feature flag payload.
    """

    key: str = Field(
        min_length=2,
        max_length=120,
    )

    enabled: bool

    description: (
        str | None
    ) = None

    metadata: (
        dict[str, Any]
        | None
    ) = None


class CacheFlushRequest(
    BaseModel
):
    """
    Cache flush payload.
    """

    namespace: (
        str | None
    ) = None

    pattern: str = "*"


class BroadcastEventRequest(
    BaseModel
):
    """
    Internal event broadcast payload.
    """

    topic: str = Field(
        min_length=2,
        max_length=255,
    )

    event_name: str = Field(
        min_length=2,
        max_length=255,
    )

    payload: dict[
        str,
        Any,
    ] = Field(
        default_factory=dict
    )

    metadata: (
        dict[str, Any]
        | None
    ) = None


"""
=========================================================
Dependencies
=========================================================
"""


def get_settings() -> Settings:
    """
    Resolve settings dependency.
    """

    return Settings()


def get_cache() -> RedisAdapter:
    """
    Resolve Redis dependency.
    """

    raise NotImplementedError(
        "Redis dependency not configured"
    )


def get_kafka() -> KafkaPublisher:
    """
    Resolve Kafka dependency.
    """

    raise NotImplementedError(
        "Kafka dependency not configured"
    )


"""
=========================================================
System Status
=========================================================
"""


@router.get(
    "/status",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "admin:read"
            )
        )
    ],
)
async def system_status(
    request: Request,
    settings: Settings = Depends(
        get_settings
    ),
    cache: RedisAdapter = Depends(
        get_cache
    ),
    kafka: KafkaPublisher = Depends(
        get_kafka
    ),
) -> dict[str, Any]:
    """
    Retrieve internal system status.
    """

    redis_health = (
        await cache.healthcheck()
    )

    kafka_health = (
        await kafka.healthcheck()
    )

    return {
        "data": {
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
                "executable": (
                    sys.executable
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
            "timestamp": (
                datetime.now(
                    UTC
                ).isoformat()
            ),
        },
        "meta": {
            "correlation_id": (
                get_correlation_id(
                    request
                )
            )
        },
    }


"""
=========================================================
Feature Flags
=========================================================
"""


@router.post(
    "/feature-flags",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "admin:update"
            )
        )
    ],
)
async def set_feature_flag(
    payload: FeatureFlagRequest,
    request: Request,
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Create or update feature flag.
    """

    cache_key = (
        f"feature_flag:{payload.key}"
    )

    flag_data = {
        "key": payload.key,
        "enabled": (
            payload.enabled
        ),
        "description": (
            payload.description
        ),
        "metadata": (
            payload.metadata
            or {}
        ),
        "updated_by": (
            user.id
        ),
        "updated_at": (
            datetime.now(
                UTC
            ).isoformat()
        ),
    }

    await cache.set(
        cache_key,
        flag_data,
    )

    return {
        "data": flag_data,
        "meta": {
            "correlation_id": (
                get_correlation_id(
                    request
                )
            )
        },
    }


@router.get(
    "/feature-flags",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "admin:read"
            )
        )
    ],
)
async def list_feature_flags(
    request: Request,
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    List feature flags.
    """

    keys = await cache.keys(
        "feature_flag:*"
    )

    flags = []

    for key in keys:
        value = await cache.get(
            key
        )

        if value:
            flags.append(value)

    return {
        "data": flags,
        "meta": {
            "count": len(
                flags
            ),
            "correlation_id": (
                get_correlation_id(
                    request
                )
            ),
        },
    }


"""
=========================================================
Cache Operations
=========================================================
"""


@router.post(
    "/cache/flush",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "admin:update"
            )
        )
    ],
)
async def flush_cache(
    payload: CacheFlushRequest,
    request: Request,
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Flush cache namespace or pattern.
    """

    deleted = 0

    if (
        payload.pattern == "*"
        and not payload.namespace
    ):
        deleted = (
            await cache.flush_namespace()
        )

    else:
        keys = await cache.keys(
            payload.pattern
        )

        for key in keys:
            deleted += int(
                await cache.delete(
                    key
                )
            )

    return {
        "data": {
            "deleted_keys": (
                deleted
            ),
            "pattern": (
                payload.pattern
            ),
        },
        "meta": {
            "correlation_id": (
                get_correlation_id(
                    request
                )
            )
        },
    }


"""
=========================================================
Kafka Broadcast
=========================================================
"""


@router.post(
    "/broadcast",
    status_code=(
        status.HTTP_202_ACCEPTED
    ),
    dependencies=[
        Depends(
            require_permission(
                "admin:update"
            )
        )
    ],
)
async def broadcast_event(
    payload: (
        BroadcastEventRequest
    ),
    request: Request,
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    kafka: KafkaPublisher = Depends(
        get_kafka
    ),
) -> dict[str, Any]:
    """
    Broadcast internal system event.
    """

    result = (
        await kafka.publish_event(
            topic=payload.topic,
            event_name=(
                payload.event_name
            ),
            data=payload.payload,
            aggregate_id=user.id,
            metadata={
                "triggered_by": (
                    user.id
                ),
                **(
                    payload.metadata
                    or {}
                ),
            },
        )
    )

    return {
        "data": result,
        "meta": {
            "correlation_id": (
                get_correlation_id(
                    request
                )
            )
        },
    }


"""
=========================================================
Background Tasks
=========================================================
"""


@router.get(
    "/tasks",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "admin:read"
            )
        )
    ],
)
async def list_background_tasks(
    request: Request,
) -> dict[str, Any]:
    """
    Inspect running asyncio tasks.
    """

    tasks = []

    for task in asyncio.all_tasks():
        tasks.append(
            {
                "name": (
                    task.get_name()
                ),
                "done": (
                    task.done()
                ),
                "cancelled": (
                    task.cancelled()
                ),
                "coroutine": str(
                    task.get_coro()
                ),
            }
        )

    return {
        "data": tasks,
        "meta": {
            "count": len(
                tasks
            ),
            "correlation_id": (
                get_correlation_id(
                    request
                )
            ),
        },
    }


"""
=========================================================
Runtime Config
=========================================================
"""


@router.get(
    "/config",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "admin:read"
            )
        )
    ],
)
async def runtime_config(
    request: Request,
    settings: Settings = Depends(
        get_settings
    ),
    reveal_sensitive: bool = Query(
        default=False
    ),
) -> dict[str, Any]:
    """
    Retrieve runtime configuration.
    """

    config = {
        "app_name": (
            settings.APP_NAME
        ),
        "environment": (
            settings.ENVIRONMENT
        ),
        "debug": (
            settings.DEBUG
        ),
    }

    if reveal_sensitive:
        config["sensitive"] = {
            "warning": (
                "Sensitive values hidden"
            )
        }

    return {
        "data": config,
        "meta": {
            "correlation_id": (
                get_correlation_id(
                    request
                )
            )
        },
    }


"""
=========================================================
Shutdown Hook
=========================================================
"""


@router.post(
    "/shutdown",
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[
        Depends(
            require_permission(
                "admin:shutdown"
            )
        )
    ],
)
async def shutdown_signal(
    request: Request,
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
) -> dict[str, Any]:
    """
    Emit graceful shutdown signal.

    Placeholder implementation.
    """

    return {
        "data": {
            "accepted": True,
            "requested_by": (
                user.id
            ),
            "requested_at": (
                datetime.now(
                    UTC
                ).isoformat()
            ),
        },
        "meta": {
            "correlation_id": (
                get_correlation_id(
                    request
                )
            )
        },
    }