"""
=========================================================
Operations Router
=========================================================
"""

from __future__ import annotations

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
    prefix="/internal/ops",
    tags=["internal-ops"],
)


"""
=========================================================
Request Models
=========================================================
"""


class ReplayEventRequest(
    BaseModel
):
    """
    Replay Kafka event payload.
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

    key: str | None = None

    metadata: (
        dict[str, Any]
        | None
    ) = None


class WarmCacheRequest(
    BaseModel
):
    """
    Cache warming payload.
    """

    namespace: str = Field(
        min_length=1,
        max_length=120,
    )

    entries: dict[
        str,
        Any,
    ] = Field(
        default_factory=dict
    )

    ttl: int | None = Field(
        default=3600,
        gt=0,
    )


class ToggleMaintenanceRequest(
    BaseModel
):
    """
    Maintenance mode payload.
    """

    enabled: bool

    message: str | None = None


"""
=========================================================
Dependencies
=========================================================
"""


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
Operational Status
=========================================================
"""


@router.get(
    "/status",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "ops:read"
            )
        )
    ],
)
async def operational_status(
    request: Request,
    cache: RedisAdapter = Depends(
        get_cache
    ),
    kafka: KafkaPublisher = Depends(
        get_kafka
    ),
) -> dict[str, Any]:
    """
    Retrieve operational system status.
    """

    redis_health = (
        await cache.healthcheck()
    )

    kafka_health = (
        await kafka.healthcheck()
    )

    maintenance = await cache.get(
        "system:maintenance"
    )

    return {
        "data": {
            "redis": (
                redis_health
            ),
            "kafka": (
                kafka_health
            ),
            "maintenance_mode": (
                maintenance
                or {
                    "enabled": False
                }
            ),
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
Replay Events
=========================================================
"""


@router.post(
    "/events/replay",
    status_code=(
        status.HTTP_202_ACCEPTED
    ),
    dependencies=[
        Depends(
            require_permission(
                "ops:update"
            )
        )
    ],
)
async def replay_event(
    payload: ReplayEventRequest,
    request: Request,
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    kafka: KafkaPublisher = Depends(
        get_kafka
    ),
) -> dict[str, Any]:
    """
    Replay event into Kafka topic.
    """

    result = (
        await kafka.publish_event(
            topic=payload.topic,
            event_name=(
                payload.event_name
            ),
            aggregate_id=(
                payload.key
            ),
            data=payload.payload,
            metadata={
                "replayed_by": (
                    user.id
                ),
                "replayed_at": (
                    datetime.now(
                        UTC
                    ).isoformat()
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
Warm Cache
=========================================================
"""


@router.post(
    "/cache/warm",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "ops:update"
            )
        )
    ],
)
async def warm_cache(
    payload: WarmCacheRequest,
    request: Request,
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Preload Redis cache entries.
    """

    inserted = 0

    for (
        key,
        value,
    ) in payload.entries.items():
        cache_key = (
            f"{payload.namespace}:{key}"
        )

        success = await cache.set(
            cache_key,
            value,
            ttl=payload.ttl,
        )

        inserted += int(success)

    return {
        "data": {
            "namespace": (
                payload.namespace
            ),
            "inserted": inserted,
            "ttl": payload.ttl,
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
Inspect Cache
=========================================================
"""


@router.get(
    "/cache/keys",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "ops:read"
            )
        )
    ],
)
async def inspect_cache_keys(
    request: Request,
    cache: RedisAdapter = Depends(
        get_cache
    ),
    pattern: str = Query(
        default="*"
    ),
    limit: int = Query(
        default=100,
        ge=1,
        le=1000,
    ),
) -> dict[str, Any]:
    """
    Inspect Redis keys.
    """

    keys = await cache.keys(
        pattern
    )

    return {
        "data": keys[:limit],
        "meta": {
            "count": min(
                len(keys),
                limit,
            ),
            "pattern": pattern,
            "correlation_id": (
                get_correlation_id(
                    request
                )
            ),
        },
    }


"""
=========================================================
Maintenance Mode
=========================================================
"""


@router.post(
    "/maintenance",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "ops:update"
            )
        )
    ],
)
async def toggle_maintenance_mode(
    payload: (
        ToggleMaintenanceRequest
    ),
    request: Request,
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Enable or disable maintenance mode.
    """

    maintenance_state = {
        "enabled": (
            payload.enabled
        ),
        "message": (
            payload.message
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
        "system:maintenance",
        maintenance_state,
    )

    return {
        "data": maintenance_state,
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
Queue Metrics
=========================================================
"""


@router.get(
    "/queues",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "ops:read"
            )
        )
    ],
)
async def queue_metrics(
    request: Request,
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Retrieve queue metrics snapshot.
    """

    queue_keys = await cache.keys(
        "queue:*"
    )

    queues = []

    for key in queue_keys:
        size = len(
            await cache.lrange(
                key,
                0,
                -1,
            )
        )

        queues.append(
            {
                "queue": key,
                "size": size,
            }
        )

    return {
        "data": queues,
        "meta": {
            "count": len(
                queues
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
Dead Letter Queue
=========================================================
"""


@router.get(
    "/dlq",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "ops:read"
            )
        )
    ],
)
async def dead_letter_queue(
    request: Request,
    cache: RedisAdapter = Depends(
        get_cache
    ),
    limit: int = Query(
        default=100,
        ge=1,
        le=1000,
    ),
) -> dict[str, Any]:
    """
    Inspect dead-letter queue entries.
    """

    entries = await cache.lrange(
        "queue:dlq",
        0,
        limit - 1,
    )

    return {
        "data": entries,
        "meta": {
            "count": len(
                entries
            ),
            "limit": limit,
            "correlation_id": (
                get_correlation_id(
                    request
                )
            ),
        },
    }