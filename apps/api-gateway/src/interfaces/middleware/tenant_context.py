"""
=========================================================
Tenant Context Middleware
=========================================================
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from fastapi import HTTPException
from fastapi import Request
from fastapi import status
from starlette.middleware.base import (
    BaseHTTPMiddleware,
)
from starlette.responses import Response


logger = logging.getLogger(
    __name__
)


@dataclass(slots=True)
class TenantContext:
    """
    =====================================================
    Tenant Request Context
    =====================================================
    """

    tenant_id: str

    organization_id: str

    slug: str | None = None

    name: str | None = None

    plan: str | None = None

    region: str | None = None

    metadata: dict[str, Any] | None = None


class TenantResolver:
    """
    =====================================================
    Tenant Resolution Service
    =====================================================
    """

    def __init__(
        self,
        *,
        default_header: str = (
            "X-Tenant-ID"
        ),
        fallback_header: str = (
            "X-Organization-ID"
        ),
    ) -> None:
        self._default_header = (
            default_header
        )

        self._fallback_header = (
            fallback_header
        )

    """
    =====================================================
    Resolve
    =====================================================
    """

    async def resolve(
        self,
        request: Request,
    ) -> TenantContext:
        """
        Resolve tenant context from request.
        """

        tenant_id = (
            request.headers.get(
                self._default_header
            )
        )

        organization_id = (
            request.headers.get(
                self._fallback_header
            )
        )

        authenticated_user = getattr(
            request.state,
            "user",
            None,
        )

        if (
            not organization_id
            and authenticated_user
        ):
            organization_id = (
                authenticated_user.organization_id
            )

        if (
            not tenant_id
            and organization_id
        ):
            tenant_id = (
                organization_id
            )

        if not tenant_id:
            raise HTTPException(
                status_code=(
                    status.HTTP_400_BAD_REQUEST
                ),
                detail=(
                    "Missing tenant context"
                ),
            )

        return TenantContext(
            tenant_id=tenant_id,
            organization_id=(
                organization_id
                or tenant_id
            ),
            slug=request.headers.get(
                "X-Tenant-Slug"
            ),
            plan=request.headers.get(
                "X-Tenant-Plan"
            ),
            region=request.headers.get(
                "X-Tenant-Region"
            ),
            metadata={
                "source": (
                    "header"
                ),
            },
        )


class TenantContextMiddleware(
    BaseHTTPMiddleware
):
    """
    =====================================================
    Multi-Tenant Context Middleware
    =====================================================
    """

    EXCLUDED_PATHS = {
        "/health",
        "/metrics",
        "/docs",
        "/openapi.json",
        "/redoc",
    }

    def __init__(
        self,
        app: Any,
        *,
        resolver: (
            TenantResolver
            | None
        ) = None,
        enforce_tenant: bool = True,
    ) -> None:
        super().__init__(app)

        self._resolver = (
            resolver
            or TenantResolver()
        )

        self._enforce_tenant = (
            enforce_tenant
        )

    """
    =====================================================
    Middleware Entry
    =====================================================
    """

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[
            [Request],
            Any,
        ],
    ) -> Response:
        """
        Attach tenant context to request.
        """

        if self._is_excluded(
            request.url.path
        ):
            return await call_next(
                request
            )

        try:
            tenant_context = (
                await self._resolver.resolve(
                    request
                )
            )

            request.state.tenant = (
                tenant_context
            )

            logger.debug(
                "Tenant context resolved",
                extra={
                    "tenant_id": (
                        tenant_context.tenant_id
                    ),
                    "organization_id": (
                        tenant_context.organization_id
                    ),
                    "path": (
                        request.url.path
                    ),
                },
            )

        except HTTPException:
            if (
                self._enforce_tenant
            ):
                raise

        except Exception as error:
            logger.exception(
                "Tenant resolution failure",
                exc_info=error,
            )

            if (
                self._enforce_tenant
            ):
                raise HTTPException(
                    status_code=(
                        status.HTTP_400_BAD_REQUEST
                    ),
                    detail=(
                        "Failed to resolve tenant context"
                    ),
                ) from error

        return await call_next(
            request
        )

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _is_excluded(
        self,
        path: str,
    ) -> bool:
        """
        Check excluded endpoint.
        """

        if path in (
            self.EXCLUDED_PATHS
        ):
            return True

        return any(
            path.startswith(
                excluded
            )
            for excluded in (
                self.EXCLUDED_PATHS
            )
        )


def get_tenant_context(
    request: Request,
) -> TenantContext:
    """
    =====================================================
    Retrieve Tenant Context
    =====================================================
    """

    tenant = getattr(
        request.state,
        "tenant",
        None,
    )

    if not tenant:
        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=(
                "Tenant context missing"
            ),
        )

    return tenant


def require_tenant_match(
    tenant_id: str,
) -> Callable[..., Any]:
    """
    =====================================================
    Tenant Access Dependency
    =====================================================
    """

    async def dependency(
        request: Request,
    ) -> TenantContext:
        tenant = (
            get_tenant_context(
                request
            )
        )

        if (
            tenant.tenant_id
            != tenant_id
        ):
            raise HTTPException(
                status_code=(
                    status.HTTP_403_FORBIDDEN
                ),
                detail=(
                    "Tenant access denied"
                ),
            )

        return tenant

    return dependency


def inject_tenant_metadata(
    payload: dict[str, Any],
    tenant: TenantContext,
) -> dict[str, Any]:
    """
    =====================================================
    Inject Tenant Metadata
    =====================================================
    """

    enriched = dict(payload)

    enriched["tenant_id"] = (
        tenant.tenant_id
    )

    enriched["organization_id"] = (
        tenant.organization_id
    )

    if tenant.slug:
        enriched["tenant_slug"] = (
            tenant.slug
        )

    if tenant.plan:
        enriched["tenant_plan"] = (
            tenant.plan
        )

    if tenant.region:
        enriched["tenant_region"] = (
            tenant.region
        )

    return enriched