"""
=========================================================
Deployments Router
=========================================================
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Query
from fastapi import Request
from fastapi import status
from pydantic import BaseModel
from pydantic import Field

from autocto_api_gateway.src.application.commands.deploy_project import (
    DeployProjectCommand,
)
from autocto_api_gateway.src.application.commands.deploy_project import (
    DeployProjectCommandHandler,
)
from autocto_api_gateway.src.domain.project.ProjectService import (
    ProjectService,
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
    prefix="/v1/deployments",
    tags=["deployments"],
)


"""
=========================================================
Request Models
=========================================================
"""


class CreateDeploymentRequest(
    BaseModel
):
    """
    Deployment creation payload.
    """

    project_id: str

    environment: str = Field(
        min_length=2,
        max_length=50,
    )

    version: str = Field(
        min_length=1,
        max_length=120,
    )

    commit_sha: str = Field(
        min_length=7,
        max_length=120,
    )

    strategy: str = Field(
        default="rolling",
        min_length=2,
        max_length=50,
    )

    build_id: (
        str | None
    ) = None

    variables: (
        dict[str, Any]
        | None
    ) = None

    metadata: (
        dict[str, Any]
        | None
    ) = None


class RollbackDeploymentRequest(
    BaseModel
):
    """
    Deployment rollback payload.
    """

    target_version: str = Field(
        min_length=1,
        max_length=120,
    )

    reason: str | None = Field(
        default=None,
        max_length=500,
    )


"""
=========================================================
Dependencies
=========================================================
"""


def get_project_service(
) -> ProjectService:
    """
    Resolve project service.
    """

    raise NotImplementedError(
        "Project service dependency not configured"
    )


def get_deploy_handler(
    project_service: (
        ProjectService
    ) = Depends(
        get_project_service
    ),
) -> DeployProjectCommandHandler:
    """
    Resolve deployment command handler.
    """

    return (
        DeployProjectCommandHandler(
            project_service
        )
    )


"""
=========================================================
Create Deployment
=========================================================
"""


@router.post(
    "",
    status_code=(
        status.HTTP_202_ACCEPTED
    ),
    dependencies=[
        Depends(
            require_permission(
                "deployments:create"
            )
        )
    ],
)
async def create_deployment(
    payload: CreateDeploymentRequest,
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    handler: (
        DeployProjectCommandHandler
    ) = Depends(
        get_deploy_handler
    ),
) -> dict[str, Any]:
    """
    Trigger deployment execution.
    """

    command = (
        DeployProjectCommand(
            project_id=(
                payload.project_id
            ),
            deployed_by_id=(
                user.id
            ),
            environment=(
                payload.environment
            ),
            version=(
                payload.version
            ),
            commit_sha=(
                payload.commit_sha
            ),
            strategy=(
                payload.strategy
            ),
            build_id=(
                payload.build_id
            ),
            variables=(
                payload.variables
            ),
            metadata=(
                payload.metadata
            ),
        )
    )

    try:
        result = (
            await handler.execute(
                command
            )
        )

    except ValueError as error:
        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=str(error),
        ) from error

    return {
        "data": {
            "deployment_id": (
                result.deployment_id
            ),
            "project_id": (
                result.project_id
            ),
            "environment": (
                result.environment
            ),
            "version": (
                result.version
            ),
            "status": (
                result.status
            ),
            "strategy": (
                result.strategy
            ),
            "started_at": (
                result.started_at.isoformat()
            ),
        },
        "meta": {
            "organization_id": (
                tenant.organization_id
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
Get Deployment
=========================================================
"""


@router.get(
    "/{deployment_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "deployments:read"
            )
        )
    ],
)
async def get_deployment(
    deployment_id: str,
    request: Request,
    project_service: (
        ProjectService
    ) = Depends(
        get_project_service
    ),
) -> dict[str, Any]:
    """
    Retrieve deployment details.

    Placeholder implementation.
    """

    deployment = {
        "id": deployment_id,
        "status": "SUCCESS",
        "environment": (
            "production"
        ),
        "version": "1.0.0",
        "strategy": (
            "rolling"
        ),
    }

    return {
        "data": deployment,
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
List Deployments
=========================================================
"""


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "deployments:read"
            )
        )
    ],
)
async def list_deployments(
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    project_id: (
        str | None
    ) = Query(
        default=None
    ),
    environment: (
        str | None
    ) = Query(
        default=None
    ),
    status_filter: (
        str | None
    ) = Query(
        default=None,
        alias="status",
    ),
    limit: int = Query(
        default=50,
        ge=1,
        le=500,
    ),
    offset: int = Query(
        default=0,
        ge=0,
    ),
) -> dict[str, Any]:
    """
    List deployments.

    Placeholder implementation.
    """

    deployments = [
        {
            "id": (
                "deployment_demo_001"
            ),
            "project_id": (
                project_id
                or "project_demo"
            ),
            "environment": (
                environment
                or "production"
            ),
            "status": (
                status_filter
                or "SUCCESS"
            ),
            "version": "1.0.0",
        }
    ]

    return {
        "data": deployments[
            offset : offset
            + limit
        ],
        "meta": {
            "count": len(
                deployments
            ),
            "limit": limit,
            "offset": offset,
            "organization_id": (
                tenant.organization_id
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
Rollback Deployment
=========================================================
"""


@router.post(
    "/{deployment_id}/rollback",
    status_code=(
        status.HTTP_202_ACCEPTED
    ),
    dependencies=[
        Depends(
            require_permission(
                "deployments:rollback"
            )
        )
    ],
)
async def rollback_deployment(
    deployment_id: str,
    payload: (
        RollbackDeploymentRequest
    ),
    request: Request,
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
) -> dict[str, Any]:
    """
    Trigger deployment rollback.

    Placeholder implementation.
    """

    return {
        "data": {
            "deployment_id": (
                deployment_id
            ),
            "rollback_version": (
                payload.target_version
            ),
            "status": "QUEUED",
            "triggered_by": (
                user.id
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
Cancel Deployment
=========================================================
"""


@router.post(
    "/{deployment_id}/cancel",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "deployments:update"
            )
        )
    ],
)
async def cancel_deployment(
    deployment_id: str,
    request: Request,
) -> dict[str, Any]:
    """
    Cancel deployment.

    Placeholder implementation.
    """

    return {
        "data": {
            "deployment_id": (
                deployment_id
            ),
            "status": "CANCELLED",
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
Deployment Logs
=========================================================
"""


@router.get(
    "/{deployment_id}/logs",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "deployments:read"
            )
        )
    ],
)
async def deployment_logs(
    deployment_id: str,
    request: Request,
    tail: int = Query(
        default=100,
        ge=1,
        le=1000,
    ),
) -> dict[str, Any]:
    """
    Retrieve deployment logs.

    Placeholder implementation.
    """

    logs = [
        {
            "timestamp": (
                "2026-05-25T10:00:00Z"
            ),
            "level": "INFO",
            "message": (
                "Deployment started"
            ),
        },
        {
            "timestamp": (
                "2026-05-25T10:00:10Z"
            ),
            "level": "INFO",
            "message": (
                "Containers healthy"
            ),
        },
    ]

    return {
        "data": {
            "deployment_id": (
                deployment_id
            ),
            "logs": logs[:tail],
        },
        "meta": {
            "tail": tail,
            "correlation_id": (
                get_correlation_id(
                    request
                )
            ),
        },
    }