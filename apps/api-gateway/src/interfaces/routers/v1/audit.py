"""
=========================================================
Audit Router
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
from autocto_api_gateway.src.interfaces.middleware.tenant_context import (
    TenantContext,
)
from autocto_api_gateway.src.interfaces.middleware.tenant_context import (
    get_tenant_context,
)


router = APIRouter(
    prefix="/v1/audit",
    tags=["audit"],
)


"""
=========================================================
Request Models
=========================================================
"""


class AuditEventRequest(
    BaseModel
):
    """
    Manual audit event payload.
    """

    action: str = Field(
        min_length=2,
        max_length=120,
    )

    resource_type: str = Field(
        min_length=2,
        max_length=120,
    )

    resource_id: str = Field(
        min_length=1,
        max_length=255,
    )

    status: str = Field(
        default="SUCCESS",
        min_length=2,
        max_length=50,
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


def get_cache() -> RedisAdapter:
    """
    Resolve cache dependency.
    """

    raise NotImplementedError(
        "Redis dependency not configured"
    )


"""
=========================================================
Helpers
=========================================================
"""


async def _store_audit_event(
    *,
    cache: RedisAdapter,
    tenant_id: str,
    event: dict[str, Any],
) -> None:
    """
    Store audit event in Redis.
    """

    cache_key = (
        f"audit:{tenant_id}"
    )

    await cache.lpush(
        cache_key,
        event,
    )

    await cache.expire(
        cache_key,
        86400 * 30,
    )


"""
=========================================================
Create Audit Event
=========================================================
"""


@router.post(
    "/events",
    status_code=(
        status.HTTP_201_CREATED
    ),
    dependencies=[
        Depends(
            require_permission(
                "audit:create"
            )
        )
    ],
)
async def create_audit_event(
    payload: AuditEventRequest,
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Create audit event.
    """

    event = {
        "id": (
            f"audit_{datetime.now(UTC).timestamp()}"
        ),
        "tenant_id": (
            tenant.tenant_id
        ),
        "organization_id": (
            tenant.organization_id
        ),
        "action": (
            payload.action
        ),
        "resource_type": (
            payload.resource_type
        ),
        "resource_id": (
            payload.resource_id
        ),
        "status": (
            payload.status
        ),
        "performed_by": (
            user.id
        ),
        "timestamp": (
            datetime.now(
                UTC
            ).isoformat()
        ),
        "metadata": (
            payload.metadata
            or {}
        ),
    }

    await _store_audit_event(
        cache=cache,
        tenant_id=(
            tenant.tenant_id
        ),
        event=event,
    )

    return {
        "data": event,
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
List Audit Events
=========================================================
"""


@router.get(
    "/events",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "audit:read"
            )
        )
    ],
)
async def list_audit_events(
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    cache: RedisAdapter = Depends(
        get_cache
    ),
    limit: int = Query(
        default=100,
        ge=1,
        le=1000,
    ),
    offset: int = Query(
        default=0,
        ge=0,
    ),
    action: (
        str | None
    ) = Query(
        default=None
    ),
    resource_type: (
        str | None
    ) = Query(
        default=None
    ),
    performed_by: (
        str | None
    ) = Query(
        default=None
    ),
) -> dict[str, Any]:
    """
    Retrieve audit events.
    """

    cache_key = (
        f"audit:{tenant.tenant_id}"
    )

    events = await cache.lrange(
        cache_key,
        offset,
        offset + limit - 1,
    )

    filtered = []

    for event in events:
        if (
            action
            and event.get("action")
            != action
        ):
            continue

        if (
            resource_type
            and event.get(
                "resource_type"
            )
            != resource_type
        ):
            continue

        if (
            performed_by
            and event.get(
                "performed_by"
            )
            != performed_by
        ):
            continue

        filtered.append(
            event
        )

    return {
        "data": filtered,
        "meta": {
            "count": len(
                filtered
            ),
            "limit": limit,
            "offset": offset,
            "correlation_id": (
                get_correlation_id(
                    request
                )
            ),
        },
    }


"""
=========================================================
Get Audit Event
=========================================================
"""


@router.get(
    "/events/{event_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "audit:read"
            )
        )
    ],
)
async def get_audit_event(
    event_id: str,
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Retrieve audit event by ID.
    """

    cache_key = (
        f"audit:{tenant.tenant_id}"
    )

    events = await cache.lrange(
        cache_key,
        0,
        1000,
    )

    for event in events:
        if (
            event.get("id")
            == event_id
        ):
            return {
                "data": event,
                "meta": {
                    "correlation_id": (
                        get_correlation_id(
                            request
                        )
                    )
                },
            }

    raise HTTPException(
        status_code=(
            status.HTTP_404_NOT_FOUND
        ),
        detail="Audit event not found",
    )


"""
=========================================================
Delete Audit Events
=========================================================
"""


@router.delete(
    "/events",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "audit:delete"
            )
        )
    ],
)
async def delete_audit_events(
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Delete tenant audit history.
    """

    cache_key = (
        f"audit:{tenant.tenant_id}"
    )

    deleted = await cache.delete(
        cache_key
    )

    return {
        "data": {
            "deleted": deleted,
            "tenant_id": (
                tenant.tenant_id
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
Audit Summary
=========================================================
"""


@router.get(
    "/summary",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "audit:read"
            )
        )
    ],
)
async def audit_summary(
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    cache: RedisAdapter = Depends(
        get_cache
    ),
) -> dict[str, Any]:
    """
    Retrieve audit statistics summary.
    """

    cache_key = (
        f"audit:{tenant.tenant_id}"
    )

    events = await cache.lrange(
        cache_key,
        0,
        1000,
    )

    action_counts: dict[
        str,
        int,
    ] = {}

    resource_counts: dict[
        str,
        int,
    ] = {}

    status_counts: dict[
        str,
        int,
    ] = {}

    for event in events:
        action = event.get(
            "action",
            "unknown",
        )

        resource = event.get(
            "resource_type",
            "unknown",
        )

        status_name = event.get(
            "status",
            "unknown",
        )

        action_counts[action] = (
            action_counts.get(
                action,
                0,
            )
            + 1
        )

        resource_counts[
            resource
        ] = (
            resource_counts.get(
                resource,
                0,
            )
            + 1
        )

        status_counts[
            status_name
        ] = (
            status_counts.get(
                status_name,
                0,
            )
            + 1
        )

    return {
        "data": {
            "total_events": len(
                events
            ),
            "actions": (
                action_counts
            ),
            "resources": (
                resource_counts
            ),
            "statuses": (
                status_counts
            ),
        },
        "meta": {
            "tenant_id": (
                tenant.tenant_id
            ),
            "correlation_id": (
                get_correlation_id(
                    request
                )
            ),
        },
    }