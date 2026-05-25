from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

from fastapi import FastAPI
from fastapi import HTTPException
from fastapi import status
from pydantic import BaseModel

=====================================================
# APPLICATION IMPORTS
=====================================================

from src.application.provision_org import (
    ProvisionOrganizationRequest,
)

=====================================================
# DOMAIN IMPORTS
=====================================================

from src.domain.Organization import (
    OrganizationPlan,
)

from src.domain.Tenant import (
    Tenant,
)

from src.domain.TenantPermission import (
    PermissionAction,
)
from src.domain.TenantPermission import (
    PermissionEffect,
)
from src.domain.TenantPermission import (
    PermissionResource,
)
from src.domain.TenantPermission import (
    TenantPermission,
)
from src.domain.TenantPermission import (
    TenantRole,
)

=====================================================
# ORGS
=====================================================

from orgs.org_manager import (
    OrganizationManager,
)
from orgs.org_manager import (
    create_organization_manager,
)

from orgs.org_provisioner import (
    OrgProvisioner,
)
from orgs.org_provisioner import (
    create_org_provisioner,
)

=====================================================
# PROJECTS
=====================================================

from projects.project_allocator import (
    AllocationStrategy,
)
from projects.project_allocator import (
    ProjectAllocator,
)
from projects.project_allocator import (
    create_project_allocator,
)
from projects.project_allocator import (
    create_project_node,
)

from projects.project_isolation import (
    ProjectIsolationService,
)
from projects.project_isolation import (
    create_project_isolation_service,
)

=====================================================
# PERMISSIONS
=====================================================

from permissions.rbac_engine import (
    RbacEngine,
)
from permissions.rbac_engine import (
    create_rbac_engine,
)

=====================================================
# BILLING
=====================================================

from billing.plan_manager import (
    PlanManager,
)
from billing.plan_manager import (
    create_plan_manager,
)

=====================================================
# QUOTAS
=====================================================

from quotas.quota_manager import (
    QuotaManager,
)
from quotas.quota_manager import (
    create_quota_manager,
)

=====================================================
# ISOLATION
=====================================================

from isolation.namespace_isolator import (
    NamespaceIsolator,
)
from isolation.namespace_isolator import (
    create_namespace_isolator,
)

from isolation.data_fence import (
    DataFenceManager,
)
from isolation.data_fence import (
    create_data_fence_manager,
)

=====================================================
# LOGGER
=====================================================

logging.basicConfig(
    level=logging.INFO,
)

logger = logging.getLogger(
    "tenancy-service",
)

=====================================================
# GLOBAL STATE
=====================================================

organization_manager: (
    OrganizationManager | None
) = None

org_provisioner: (
    OrgProvisioner | None
) = None

project_allocator: (
    ProjectAllocator | None
) = None

project_isolation_service: (
    ProjectIsolationService
    | None
) = None

rbac_engine: (
    RbacEngine | None
) = None

plan_manager: (
    PlanManager | None
) = None

quota_manager: (
    QuotaManager | None
) = None

namespace_isolator: (
    NamespaceIsolator
    | None
) = None

data_fence_manager: (
    DataFenceManager
    | None
) = None

=====================================================
# REQUEST MODELS
=====================================================


class ProvisionOrganizationBody(
    BaseModel,
):
    organization_name: str

    organization_slug: str

    owner_user_id: str

    region: str

    plan: str


class AuthorizationBody(
    BaseModel,
):
    tenant_id: str

    role: str

    resource: str

    action: str


class QuotaEvaluationBody(
    BaseModel,
):
    tenant_id: str

    resource: str

    current_usage: float

    requested_amount: float


=====================================================
# LIFECYCLE
=====================================================


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    global organization_manager
    global org_provisioner
    global project_allocator
    global project_isolation_service
    global rbac_engine
    global plan_manager
    global quota_manager
    global namespace_isolator
    global data_fence_manager

    logger.info(
        "tenancy_service_startup_started",
    )

    organization_manager = (
        create_organization_manager()
    )

    from src.application.provision_org import (
        OrganizationProvisioner,
    )

    org_provisioner = (
        create_org_provisioner(
            organization_manager=(
                organization_manager
            ),
            organization_provisioner=(
                OrganizationProvisioner()
            ),
        )
    )

    project_allocator = (
        create_project_allocator(
            allocation_strategy=(
                AllocationStrategy.LEAST_LOADED
            ),
        )
    )

    await project_allocator.add_project_node(
        create_project_node(
            node_id="node-us-east-1",
            region="us-east",
            environment="production",
            max_projects=250,
            cpu_capacity=32,
            memory_capacity_gb=128,
        )
    )

    await project_allocator.add_project_node(
        create_project_node(
            node_id="node-eu-west-1",
            region="eu-west",
            environment="production",
            max_projects=150,
            cpu_capacity=16,
            memory_capacity_gb=64,
        )
    )

    project_isolation_service = (
        create_project_isolation_service()
    )

    rbac_engine = (
        create_rbac_engine(
            permission_matrix_path=str(
                Path(
                    "permissions"
                )
                / "permission_matrix.yaml"
            ),
        )
    )

    plan_manager = (
        create_plan_manager(
            plan_definition_path=str(
                Path("billing")
                / "plan_definitions.yaml"
            ),
        )
    )

    quota_manager = (
        create_quota_manager(
            quota_config_path=str(
                Path("quotas")
                / "quota_configs.yaml"
            ),
        )
    )

    namespace_isolator = (
        create_namespace_isolator()
    )

    data_fence_manager = (
        create_data_fence_manager()
    )

    logger.info(
        "tenancy_service_startup_completed",
    )

    yield

    logger.info(
        "tenancy_service_shutdown_completed",
    )


=====================================================
# FASTAPI APP
=====================================================

app = FastAPI(
    title="AutoCTO Tenancy Service",
    version="1.0.0",
    lifespan=lifespan,
)

=====================================================
# HEALTH
=====================================================


@app.get(
    "/health",
)
async def health(
) -> dict[str, Any]:
    return {
        "service": (
            "tenancy-service"
        ),
        "status": "healthy",
    }


=====================================================
# ORGANIZATION APIs
=====================================================


@app.post(
    "/organizations/provision",
)
async def provision_organization(
    body: (
        ProvisionOrganizationBody
    ),
) -> dict[str, Any]:
    try:
        request = (
            ProvisionOrganizationRequest(
                organization_name=(
                    body.organization_name
                ),
                organization_slug=(
                    body.organization_slug
                ),
                owner_user_id=(
                    body.owner_user_id
                ),
                region=(
                    body.region
                ),
                plan=OrganizationPlan(
                    body.plan,
                ),
            )
        )

        response = (
            await org_provisioner.provision_organization(
                request,
            )
        )

        namespace_result = (
            await namespace_isolator.isolate_tenant(
                response.tenant,
            )
        )

        data_fence = (
            await data_fence_manager.provision_fence(
                response.tenant,
            )
        )

        return {
            "organization": (
                response.organization.serialize()
            ),
            "tenant": (
                response.tenant.serialize()
            ),
            "namespace": (
                namespace_result.serialize()
            ),
            "data_fence": (
                data_fence.serialize()
            ),
        }

    except Exception as exception:
        logger.exception(
            "organization_provision_failed",
        )

        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=str(
                exception,
            ),
        ) from exception


@app.get(
    "/organizations",
)
async def list_organizations(
) -> dict[str, Any]:
    organizations = (
        await organization_manager.list_organizations()
    )

    return {
        "organizations": [
            organization.serialize()
            for organization in (
                organizations
            )
        ],
    }


=====================================================
# AUTHORIZATION APIs
=====================================================


@app.post(
    "/rbac/authorize",
)
async def authorize(
    body: AuthorizationBody,
) -> dict[str, Any]:
    permission = (
        TenantPermission(
            tenant_id=(
                body.tenant_id
            ),
            role=TenantRole(
                body.role,
            ),
            resource=(
                PermissionResource(
                    body.resource,
                )
            ),
            action=(
                PermissionAction(
                    body.action,
                )
            ),
            effect=(
                PermissionEffect.ALLOW
            ),
        )
    )

    decision = (
        await rbac_engine.authorize(
            tenant_id=(
                body.tenant_id
            ),
            role=TenantRole(
                body.role,
            ),
            resource=(
                PermissionResource(
                    body.resource,
                )
            ),
            action=(
                PermissionAction(
                    body.action,
                )
            ),
            permissions=[
                permission,
            ],
        )
    )

    return decision.serialize()


=====================================================
# BILLING APIs
=====================================================


@app.get(
    "/billing/plans",
)
async def list_plans(
) -> dict[str, Any]:
    plans = (
        await plan_manager.list_plans()
    )

    return {
        "plans": [
            plan.serialize()
            for plan in plans
        ],
    }


=====================================================
# QUOTA APIs
=====================================================


@app.post(
    "/quotas/evaluate",
)
async def evaluate_quota(
    body: QuotaEvaluationBody,
) -> dict[str, Any]:
    organizations = (
        await organization_manager.list_organizations()
    )

    organization = (
        organizations[0]
        if organizations
        else None
    )

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "organization_not_found"
            ),
        )

    tenant = Tenant(
        tenant_id=body.tenant_id,
        organization_id=(
            organization.organization_id
        ),
        organization_plan=(
            organization.plan
        ),
        region="us-east",
        slug="default-tenant",
    )

    result = (
        await quota_manager.evaluate_quota(
            tenant=tenant,
            resource=QuotaResource(
                body.resource,
            ),
            current_usage=(
                body.current_usage
            ),
            requested_amount=(
                body.requested_amount
            ),
        )
    )

    return result.serialize()


=====================================================
# SNAPSHOT APIs
=====================================================


@app.get(
    "/snapshot",
)
async def snapshot(
) -> dict[str, Any]:
    return {
        "organization_manager": (
            await organization_manager.snapshot()
        ),
        "org_provisioner": (
            await org_provisioner.snapshot()
        ),
        "project_allocator": (
            await project_allocator.snapshot()
        ),
        "project_isolation_service": (
            await project_isolation_service.snapshot()
        ),
        "rbac_engine": (
            await rbac_engine.snapshot()
        ),
        "plan_manager": (
            await plan_manager.snapshot()
        ),
        "quota_manager": (
            await quota_manager.snapshot()
        ),
        "namespace_isolator": (
            await namespace_isolator.snapshot()
        ),
        "data_fence_manager": (
            await data_fence_manager.snapshot()
        ),
    }


=====================================================
# MAIN
=====================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=False,
    )