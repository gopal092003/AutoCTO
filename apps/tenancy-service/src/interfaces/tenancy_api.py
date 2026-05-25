from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import asdict
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

from fastapi import APIRouter
from fastapi import FastAPI
from fastapi import HTTPException
from pydantic import BaseModel
from pydantic import Field

=====================================================
# APPLICATION IMPORTS
=====================================================

from application.assign_project import (
    AssignProjectRequest,
)
from application.assign_project import (
    ProjectAssignmentService,
)

from application.enforce_quota import (
    QuotaEnforcer,
)

from application.provision_org import (
    OrganizationProvisioner,
)
from application.provision_org import (
    ProvisionOrganizationRequest,
)

=====================================================
# DOMAIN IMPORTS
=====================================================

from domain.Organization import (
    OrganizationPlan,
)

from domain.Tenant import (
    TenantIsolationMode,
)
from domain.Tenant import (
    TenantTier,
)

=====================================================
# INFRASTRUCTURE IMPORTS
=====================================================

from infrastructure.isolation_layer import (
    IsolationLayer,
)

from infrastructure.tenant_db_router import (
    TenantDatabaseRouter,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ROUTER
=====================================================

router = APIRouter(
    prefix="/api/v1/tenancy",
    tags=["tenancy"],
)

=====================================================
# API RUNTIME
=====================================================


class TenancyApiRuntime:
    def __init__(
        self,
        organization_provisioner: (
            OrganizationProvisioner
        ),
        project_assignment_service: (
            ProjectAssignmentService
        ),
        quota_enforcer: (
            QuotaEnforcer
        ),
        isolation_layer: (
            IsolationLayer
        ),
        tenant_db_router: (
            TenantDatabaseRouter
        ),
    ) -> None:
        self.organization_provisioner = (
            organization_provisioner
        )

        self.project_assignment_service = (
            project_assignment_service
        )

        self.quota_enforcer = (
            quota_enforcer
        )

        self.isolation_layer = (
            isolation_layer
        )

        self.tenant_db_router = (
            tenant_db_router
        )

        self.organizations: dict[
            str,
            Any,
        ] = {}

        self.tenants: dict[
            str,
            Any,
        ] = {}

        self.assignments: dict[
            str,
            Any,
        ] = {}


_runtime: (
    TenancyApiRuntime | None
) = None

=====================================================
# REQUEST MODELS
=====================================================


class ProvisionOrganizationPayload(
    BaseModel,
):
    organization_name: str = (
        Field(
            min_length=3,
        )
    )

    organization_slug: str = (
        Field(
            min_length=3,
        )
    )

    owner_user_id: str

    owner_email: str

    region: str

    plan: str = "free"

    tenant_tier: str = "free"

    isolation_mode: str = "shared"

    allowed_domains: list[str] = (
        Field(
            default_factory=list,
        )
    )

    enabled_features: list[str] = (
        Field(
            default_factory=list,
        )
    )

    tags: list[str] = (
        Field(
            default_factory=list,
        )
    )

    metadata: dict[str, Any] = (
        Field(
            default_factory=dict,
        )
    )


class AssignProjectPayload(
    BaseModel,
):
    organization_id: str

    tenant_id: str

    project_id: str

    project_name: str

    assigned_by: str

    environment: str

    region: str

    tags: list[str] = (
        Field(
            default_factory=list,
        )
    )

    metadata: dict[str, Any] = (
        Field(
            default_factory=dict,
        )
    )


class EnforceQuotaPayload(
    BaseModel,
):
    tenant_id: str

    resource: str

    requested_amount: int


=====================================================
# CONFIGURATION
=====================================================


def configure_tenancy_api(
    runtime: TenancyApiRuntime,
) -> None:
    global _runtime

    _runtime = runtime

    logger.info(
        "tenancy_api_configured",
    )


def create_tenancy_api_runtime(
    organization_provisioner: (
        OrganizationProvisioner
    ),
    project_assignment_service: (
        ProjectAssignmentService
    ),
    quota_enforcer: (
        QuotaEnforcer
    ),
    isolation_layer: (
        IsolationLayer
    ),
    tenant_db_router: (
        TenantDatabaseRouter
    ),
) -> TenancyApiRuntime:
    return TenancyApiRuntime(
        organization_provisioner=(
            organization_provisioner
        ),
        project_assignment_service=(
            project_assignment_service
        ),
        quota_enforcer=(
            quota_enforcer
        ),
        isolation_layer=(
            isolation_layer
        ),
        tenant_db_router=(
            tenant_db_router
        ),
    )


=====================================================
# HEALTH ENDPOINT
=====================================================


@router.get(
    "/health",
)
async def tenancy_health(
) -> dict[str, Any]:
    return {
        "service": (
            "tenancy-service"
        ),
        "status": "healthy",
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# ORGANIZATION ENDPOINTS
=====================================================


@router.post(
    "/organizations/provision",
)
async def provision_organization(
    payload: (
        ProvisionOrganizationPayload
    ),
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    request = (
        ProvisionOrganizationRequest(
            organization_name=(
                payload.organization_name
            ),
            organization_slug=(
                payload.organization_slug
            ),
            owner_user_id=(
                payload.owner_user_id
            ),
            owner_email=(
                payload.owner_email
            ),
            region=payload.region,
            plan=OrganizationPlan(
                payload.plan,
            ),
            tenant_tier=TenantTier(
                payload.tenant_tier,
            ),
            isolation_mode=(
                TenantIsolationMode(
                    payload.isolation_mode,
                )
            ),
            allowed_domains=(
                payload.allowed_domains
            ),
            enabled_features=(
                payload.enabled_features
            ),
            tags=payload.tags,
            metadata=payload.metadata,
        )
    )

    validation_result = (
        await _runtime.organization_provisioner.validate_request(
            request,
        )
    )

    if not validation_result[
        "valid"
    ]:
        raise HTTPException(
            status_code=400,
            detail=validation_result,
        )

    response = (
        await _runtime.organization_provisioner.provision(
            request,
        )
    )

    _runtime.organizations[
        response.organization.organization_id
    ] = response.organization

    _runtime.tenants[
        response.tenant.tenant_id
    ] = response.tenant

    await _runtime.isolation_layer.enforce_isolation(
        response.tenant,
    )

    logger.info(
        "organization_provisioned_via_api",
        extra={
            "organization_id": (
                response.organization.organization_id
            ),
            "tenant_id": (
                response.tenant.tenant_id
            ),
        },
    )

    return response.serialize_response()


@router.get(
    "/organizations",
)
async def list_organizations(
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    organizations = [
        organization.serialize()
        for organization in (
            _runtime.organizations.values()
        )
    ]

    return {
        "organizations": (
            organizations
        ),
        "count": len(
            organizations,
        ),
    }


=====================================================
# TENANT ENDPOINTS
=====================================================


@router.get(
    "/tenants",
)
async def list_tenants(
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    tenants = [
        tenant.serialize()
        for tenant in (
            _runtime.tenants.values()
        )
    ]

    return {
        "tenants": tenants,
        "count": len(
            tenants,
        ),
    }


@router.get(
    "/tenants/{tenant_id}",
)
async def get_tenant(
    tenant_id: str,
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    tenant = (
        _runtime.tenants.get(
            tenant_id,
        )
    )

    if tenant is None:
        raise HTTPException(
            status_code=404,
            detail="tenant_not_found",
        )

    return tenant.serialize()


=====================================================
# PROJECT ASSIGNMENT ENDPOINTS
=====================================================


@router.post(
    "/projects/assign",
)
async def assign_project(
    payload: AssignProjectPayload,
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    organization = (
        _runtime.organizations.get(
            payload.organization_id,
        )
    )

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "organization_not_found"
            ),
        )

    tenant = (
        _runtime.tenants.get(
            payload.tenant_id,
        )
    )

    if tenant is None:
        raise HTTPException(
            status_code=404,
            detail="tenant_not_found",
        )

    request = AssignProjectRequest(
        organization=organization,
        tenant=tenant,
        project_id=(
            payload.project_id
        ),
        project_name=(
            payload.project_name
        ),
        assigned_by=(
            payload.assigned_by
        ),
        environment=(
            payload.environment
        ),
        region=payload.region,
        tags=payload.tags,
        metadata=payload.metadata,
    )

    response = (
        await _runtime.project_assignment_service.assign_project(
            request,
        )
    )

    _runtime.assignments[
        response.assignment.assignment_id
    ] = response.assignment

    logger.info(
        "project_assigned_via_api",
        extra={
            "assignment_id": (
                response.assignment.assignment_id
            ),
        },
    )

    return (
        response.serialize_response()
    )


@router.get(
    "/projects/assignments",
)
async def list_assignments(
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    assignments = [
        assignment.serialize()
        for assignment in (
            _runtime.assignments.values()
        )
    ]

    return {
        "assignments": (
            assignments
        ),
        "count": len(
            assignments,
        ),
    }


=====================================================
# QUOTA ENDPOINTS
=====================================================


@router.post(
    "/quotas/enforce",
)
async def enforce_quota(
    payload: EnforceQuotaPayload,
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    tenant = (
        _runtime.tenants.get(
            payload.tenant_id,
        )
    )

    if tenant is None:
        raise HTTPException(
            status_code=404,
            detail="tenant_not_found",
        )

    resource = (
        payload.resource.lower()
    )

    if resource == "projects":
        result = (
            await _runtime.quota_enforcer.enforce_projects(
                tenant=tenant,
                requested_projects=(
                    payload.requested_amount
                ),
            )
        )

    elif resource == "users":
        result = (
            await _runtime.quota_enforcer.enforce_users(
                tenant=tenant,
                requested_users=(
                    payload.requested_amount
                ),
            )
        )

    elif resource == "agents":
        result = (
            await _runtime.quota_enforcer.enforce_agents(
                tenant=tenant,
                requested_agents=(
                    payload.requested_amount
                ),
            )
        )

    elif resource == "tokens":
        result = (
            await _runtime.quota_enforcer.enforce_tokens(
                tenant=tenant,
                requested_tokens=(
                    payload.requested_amount
                ),
            )
        )

    else:
        raise HTTPException(
            status_code=400,
            detail=(
                "unsupported_quota_resource"
            ),
        )

    return result.serialize()


=====================================================
# ISOLATION ENDPOINTS
=====================================================


@router.get(
    "/isolation/boundaries",
)
async def list_isolation_boundaries(
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    boundaries = (
        await _runtime.isolation_layer.list_boundaries()
    )

    return {
        "boundaries": [
            boundary.serialize()
            for boundary in (
                boundaries
            )
        ],
        "count": len(
            boundaries,
        ),
    }


=====================================================
# DATABASE ROUTING ENDPOINTS
=====================================================


@router.get(
    "/routing/{tenant_id}/read",
)
async def route_read_database(
    tenant_id: str,
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    tenant = (
        _runtime.tenants.get(
            tenant_id,
        )
    )

    if tenant is None:
        raise HTTPException(
            status_code=404,
            detail="tenant_not_found",
        )

    decision = (
        await _runtime.tenant_db_router.route_read(
            tenant,
        )
    )

    return decision.serialize()


@router.get(
    "/routing/{tenant_id}/write",
)
async def route_write_database(
    tenant_id: str,
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    tenant = (
        _runtime.tenants.get(
            tenant_id,
        )
    )

    if tenant is None:
        raise HTTPException(
            status_code=404,
            detail="tenant_not_found",
        )

    decision = (
        await _runtime.tenant_db_router.route_write(
            tenant,
        )
    )

    return decision.serialize()


=====================================================
# SNAPSHOT ENDPOINT
=====================================================


@router.get(
    "/snapshot",
)
async def tenancy_snapshot(
) -> dict[str, Any]:
    if _runtime is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "tenancy_api_not_configured"
            ),
        )

    isolation_snapshot = (
        await _runtime.isolation_layer.snapshot()
    )

    router_snapshot = (
        await _runtime.tenant_db_router.snapshot()
    )

    quota_snapshot = (
        await _runtime.quota_enforcer.snapshot()
    )

    return {
        "service": (
            "tenancy-service"
        ),
        "organization_count": len(
            _runtime.organizations,
        ),
        "tenant_count": len(
            _runtime.tenants,
        ),
        "assignment_count": len(
            _runtime.assignments,
        ),
        "isolation_layer": (
            isolation_snapshot
        ),
        "tenant_db_router": (
            router_snapshot
        ),
        "quota_enforcer": (
            quota_snapshot
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# APPLICATION MOUNT
=====================================================


def mount_tenancy_api(
    app: FastAPI,
) -> None:
    app.include_router(
        router,
    )

    logger.info(
        "tenancy_api_router_mounted",
    )