from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

from fastapi import APIRouter
from fastapi import HTTPException
from pydantic import BaseModel
from pydantic import Field

=====================================================
# DOMAIN IMPORTS
=====================================================

from domain.Deployment import (
    DeploymentStrategy,
)
from domain.Deployment import (
    DeploymentTarget,
)
from domain.Deployment import (
    create_deployment,
)
from domain.DeploymentPlan import (
    DeploymentStepType,
)
from domain.DeploymentPlan import (
    create_deployment_plan,
)
from domain.DeploymentPlan import (
    create_deployment_step,
)

=====================================================
# APPLICATION IMPORTS
=====================================================

from application.deploy_project import (
    DeployProjectRequest,
)
from application.deploy_project import (
    DeploymentOrchestrator,
)
from application.rollback_deployment import (
    RollbackDeploymentRequest,
)
from application.rollback_deployment import (
    RollbackDeploymentOrchestrator,
)

=====================================================
# INFRASTRUCTURE IMPORTS
=====================================================

from infrastructure.render_adapter import (
    RenderAdapter,
)
from infrastructure.render_adapter import (
    RenderDeploymentRequest,
)
from infrastructure.supabase_adapter import (
    SupabaseAdapter,
)
from infrastructure.supabase_adapter import (
    SupabaseDeploymentRequest,
)
from infrastructure.vercel_adapter import (
    VercelAdapter,
)
from infrastructure.vercel_adapter import (
    VercelDeploymentRequest,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ROUTER
=====================================================

router = APIRouter(
    prefix="/v1/deployments",
    tags=[
        "deployments",
    ],
)

=====================================================
# REQUEST MODELS
=====================================================


class DeploymentConfigurationModel(
    BaseModel,
):
    duration_seconds: int = 1

    force_failure: bool = False

    environment_variables: (
        dict[str, str]
    ) = Field(
        default_factory=dict,
    )


class DeploymentRequestModel(
    BaseModel,
):
    deployment_name: str

    deployment_version: str

    tenant_id: str

    project_id: str

    target: str

    strategy: str

    environment: str

    artifact_uri: str

    initiated_by: str

    configuration: (
        DeploymentConfigurationModel
    )

    metadata: dict[str, Any] = (
        Field(
            default_factory=dict,
        )
    )


class RollbackRequestModel(
    BaseModel,
):
    deployment_id: str

    deployment_version: str

    rollback_version: str

    tenant_id: str

    project_id: str

    target: str

    strategy: str

    environment: str

    artifact_uri: str

    initiated_by: str

    reason: str

    metadata: dict[str, Any] = (
        Field(
            default_factory=dict,
        )
    )


class ProviderDeploymentRequestModel(
    BaseModel,
):
    deployment_name: str

    deployment_version: str

    tenant_id: str

    project_id: str

    environment: str

    initiated_by: str

    artifact_uri: str

    strategy: str = "rolling"

    metadata: dict[str, Any] = (
        Field(
            default_factory=dict,
        )
    )


class VercelDeploymentModel(
    ProviderDeploymentRequestModel
):
    project_name: str

    access_token: str

    team_id: str | None = None

    environment_variables: (
        dict[str, str]
    ) = Field(
        default_factory=dict,
    )


class RenderDeploymentModel(
    ProviderDeploymentRequestModel
):
    service_id: str

    api_key: str

    clear_cache: bool = False

    environment_variables: (
        dict[str, str]
    ) = Field(
        default_factory=dict,
    )


class SupabaseDeploymentModel(
    ProviderDeploymentRequestModel
):
    project_ref: str

    access_token: str

    database_migrations: (
        list[str]
    ) = Field(
        default_factory=list,
    )

    edge_functions: (
        list[str]
    ) = Field(
        default_factory=list,
    )


=====================================================
# RUNTIME
=====================================================


@dataclass(slots=True)
class DeploymentAPIRuntime:
    orchestrator: (
        DeploymentOrchestrator
    )

    rollback_orchestrator: (
        RollbackDeploymentOrchestrator
    )

    vercel_adapter: (
        VercelAdapter
    )

    render_adapter: (
        RenderAdapter
    )

    supabase_adapter: (
        SupabaseAdapter
    )

    started_at: datetime

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "deployment-api"
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "providers": [
                "vercel",
                "render",
                "supabase",
            ],
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# GLOBAL RUNTIME
=====================================================

runtime: (
    DeploymentAPIRuntime
    | None
) = None

=====================================================
# CONFIGURATION
=====================================================


def configure_deployment_api(
    api_runtime: (
        DeploymentAPIRuntime
    ),
) -> None:
    global runtime

    runtime = api_runtime

    logger.info(
        "deployment_api_configured",
    )


def create_deployment_api_runtime(
    orchestrator: (
        DeploymentOrchestrator
    ),
    rollback_orchestrator: (
        RollbackDeploymentOrchestrator
    ),
    vercel_adapter: (
        VercelAdapter
    ),
    render_adapter: (
        RenderAdapter
    ),
    supabase_adapter: (
        SupabaseAdapter
    ),
) -> DeploymentAPIRuntime:
    return DeploymentAPIRuntime(
        orchestrator=orchestrator,
        rollback_orchestrator=(
            rollback_orchestrator
        ),
        vercel_adapter=(
            vercel_adapter
        ),
        render_adapter=(
            render_adapter
        ),
        supabase_adapter=(
            supabase_adapter
        ),
        started_at=(
            datetime.now(
                UTC,
            )
        ),
    )


=====================================================
# DEPLOY PROJECT ENDPOINT
=====================================================


@router.post(
    "/deploy",
)
async def deploy_project_endpoint(
    request: (
        DeploymentRequestModel
    ),
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "deployment_runtime_unavailable"
            ),
        )

    deployment = (
        create_deployment(
            deployment_name=(
                request.deployment_name
            ),
            deployment_version=(
                request.deployment_version
            ),
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            target=DeploymentTarget(
                request.target,
            ),
            strategy=(
                DeploymentStrategy(
                    request.strategy,
                )
            ),
            environment=(
                request.environment
            ),
            artifact_uri=(
                request.artifact_uri
            ),
            initiated_by=(
                request.initiated_by
            ),
            configuration=(
                request.configuration.model_dump()
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    steps = [
        create_deployment_step(
            step_name=(
                "Validate Deployment"
            ),
            step_type=(
                DeploymentStepType.VALIDATION
            ),
            order_index=1,
            configuration={
                "duration_seconds": 1,
            },
        ),
        create_deployment_step(
            step_name=(
                "Policy Enforcement"
            ),
            step_type=(
                DeploymentStepType.POLICY_CHECK
            ),
            order_index=2,
            configuration={
                "duration_seconds": 1,
            },
        ),
        create_deployment_step(
            step_name=(
                "Deploy Artifact"
            ),
            step_type=(
                DeploymentStepType.DEPLOYMENT
            ),
            order_index=3,
            configuration={
                "duration_seconds": (
                    request.configuration.duration_seconds
                ),
                "force_failure": (
                    request.configuration.force_failure
                ),
            },
        ),
        create_deployment_step(
            step_name=(
                "Healthcheck"
            ),
            step_type=(
                DeploymentStepType.HEALTHCHECK
            ),
            order_index=4,
            configuration={
                "duration_seconds": 1,
            },
        ),
    ]

    deployment_plan = (
        create_deployment_plan(
            deployment_id=(
                deployment.deployment_id
            ),
            tenant_id=(
                deployment.tenant_id
            ),
            project_id=(
                deployment.project_id
            ),
            environment=(
                deployment.environment
            ),
            strategy=(
                deployment.strategy.value
            ),
            created_by=(
                request.initiated_by
            ),
            steps=steps,
            metadata=(
                request.metadata
            ),
        )
    )

    deploy_request = (
        DeployProjectRequest(
            deployment=deployment,
            deployment_plan=(
                deployment_plan
            ),
            initiated_by=(
                request.initiated_by
            ),
            trace_id=(
                deployment.deployment_id
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    response = (
        await runtime.orchestrator.deploy(
            request=deploy_request,
        )
    )

    return response.serialize_response()


=====================================================
# ROLLBACK ENDPOINT
=====================================================


@router.post(
    "/rollback",
)
async def rollback_deployment_endpoint(
    request: (
        RollbackRequestModel
    ),
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "deployment_runtime_unavailable"
            ),
        )

    deployment = (
        create_deployment(
            deployment_name=(
                request.deployment_id
            ),
            deployment_version=(
                request.deployment_version
            ),
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            target=DeploymentTarget(
                request.target,
            ),
            strategy=(
                DeploymentStrategy(
                    request.strategy,
                )
            ),
            environment=(
                request.environment
            ),
            artifact_uri=(
                request.artifact_uri
            ),
            initiated_by=(
                request.initiated_by
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    rollback_request = (
        RollbackDeploymentRequest(
            deployment=deployment,
            rollback_version=(
                request.rollback_version
            ),
            initiated_by=(
                request.initiated_by
            ),
            reason=request.reason,
            trace_id=(
                deployment.deployment_id
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    response = (
        await runtime.rollback_orchestrator.rollback(
            request=rollback_request,
        )
    )

    return response.serialize_response()


=====================================================
# VERCEL DEPLOYMENT ENDPOINT
=====================================================


@router.post(
    "/providers/vercel",
)
async def deploy_to_vercel_endpoint(
    request: (
        VercelDeploymentModel
    ),
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "deployment_runtime_unavailable"
            ),
        )

    deployment = (
        create_deployment(
            deployment_name=(
                request.deployment_name
            ),
            deployment_version=(
                request.deployment_version
            ),
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            target=(
                DeploymentTarget.DOCKER
            ),
            strategy=(
                DeploymentStrategy(
                    request.strategy,
                )
            ),
            environment=(
                request.environment
            ),
            artifact_uri=(
                request.artifact_uri
            ),
            initiated_by=(
                request.initiated_by
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    provider_request = (
        VercelDeploymentRequest(
            deployment=deployment,
            project_name=(
                request.project_name
            ),
            access_token=(
                request.access_token
            ),
            team_id=(
                request.team_id
            ),
            environment_variables=(
                request.environment_variables
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    response = (
        await runtime.vercel_adapter.deploy(
            request=provider_request,
        )
    )

    return response.serialize_response()


=====================================================
# RENDER DEPLOYMENT ENDPOINT
=====================================================


@router.post(
    "/providers/render",
)
async def deploy_to_render_endpoint(
    request: (
        RenderDeploymentModel
    ),
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "deployment_runtime_unavailable"
            ),
        )

    deployment = (
        create_deployment(
            deployment_name=(
                request.deployment_name
            ),
            deployment_version=(
                request.deployment_version
            ),
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            target=(
                DeploymentTarget.DOCKER
            ),
            strategy=(
                DeploymentStrategy(
                    request.strategy,
                )
            ),
            environment=(
                request.environment
            ),
            artifact_uri=(
                request.artifact_uri
            ),
            initiated_by=(
                request.initiated_by
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    provider_request = (
        RenderDeploymentRequest(
            deployment=deployment,
            service_id=(
                request.service_id
            ),
            api_key=(
                request.api_key
            ),
            clear_cache=(
                request.clear_cache
            ),
            environment_variables=(
                request.environment_variables
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    response = (
        await runtime.render_adapter.deploy(
            request=provider_request,
        )
    )

    return response.serialize_response()


=====================================================
# SUPABASE DEPLOYMENT ENDPOINT
=====================================================


@router.post(
    "/providers/supabase",
)
async def deploy_to_supabase_endpoint(
    request: (
        SupabaseDeploymentModel
    ),
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "deployment_runtime_unavailable"
            ),
        )

    deployment = (
        create_deployment(
            deployment_name=(
                request.deployment_name
            ),
            deployment_version=(
                request.deployment_version
            ),
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            target=(
                DeploymentTarget.DOCKER
            ),
            strategy=(
                DeploymentStrategy(
                    request.strategy,
                )
            ),
            environment=(
                request.environment
            ),
            artifact_uri=(
                request.artifact_uri
            ),
            initiated_by=(
                request.initiated_by
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    provider_request = (
        SupabaseDeploymentRequest(
            deployment=deployment,
            project_ref=(
                request.project_ref
            ),
            access_token=(
                request.access_token
            ),
            database_migrations=(
                request.database_migrations
            ),
            edge_functions=(
                request.edge_functions
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    response = (
        await runtime.supabase_adapter.deploy(
            request=provider_request,
        )
    )

    return response.serialize_response()


=====================================================
# DIAGNOSTICS ENDPOINT
=====================================================


@router.get(
    "/diagnostics",
)
async def deployment_diagnostics_endpoint(
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "deployment_runtime_unavailable"
            ),
        )

    return await runtime.snapshot()