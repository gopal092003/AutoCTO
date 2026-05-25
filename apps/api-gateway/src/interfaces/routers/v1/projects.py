"""
=========================================================
Projects Router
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

from autocto_api_gateway.src.application.commands.create_project import (
    CreateProjectCommand,
)
from autocto_api_gateway.src.application.commands.create_project import (
    CreateProjectCommandHandler,
)
from autocto_api_gateway.src.application.commands.deploy_project import (
    DeployProjectCommand,
)
from autocto_api_gateway.src.application.commands.deploy_project import (
    DeployProjectCommandHandler,
)
from autocto_api_gateway.src.application.queries.get_project import (
    GetProjectQuery,
)
from autocto_api_gateway.src.application.queries.get_project import (
    GetProjectQueryHandler,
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
    prefix="/v1/projects",
    tags=["projects"],
)


"""
=========================================================
Request Models
=========================================================
"""


class CreateProjectRequest(
    BaseModel
):
    """
    Create project payload.
    """

    name: str = Field(
        min_length=3,
        max_length=120,
    )

    slug: str = Field(
        min_length=3,
        max_length=120,
    )

    description: (
        str | None
    ) = None

    repository_url: (
        str | None
    ) = None

    branch: str = Field(
        default="main",
        min_length=1,
        max_length=120,
    )

    metadata: (
        dict[str, Any]
        | None
    ) = None


class DeployProjectRequest(
    BaseModel
):
    """
    Deploy project payload.
    """

    environment: str

    version: str

    commit_sha: str

    strategy: str = (
        "rolling"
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


def get_create_project_handler(
    project_service: (
        ProjectService
    ) = Depends(
        get_project_service
    ),
) -> CreateProjectCommandHandler:
    """
    Resolve create project handler.
    """

    return (
        CreateProjectCommandHandler(
            project_service
        )
    )


def get_deploy_project_handler(
    project_service: (
        ProjectService
    ) = Depends(
        get_project_service
    ),
) -> DeployProjectCommandHandler:
    """
    Resolve deploy project handler.
    """

    return (
        DeployProjectCommandHandler(
            project_service
        )
    )


def get_project_query_handler(
    project_service: (
        ProjectService
    ) = Depends(
        get_project_service
    ),
) -> GetProjectQueryHandler:
    """
    Resolve get project query handler.
    """

    return (
        GetProjectQueryHandler(
            project_service
        )
    )


"""
=========================================================
Create Project
=========================================================
"""


@router.post(
    "",
    status_code=(
        status.HTTP_201_CREATED
    ),
    dependencies=[
        Depends(
            require_permission(
                "projects:create"
            )
        )
    ],
)
async def create_project(
    payload: CreateProjectRequest,
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    handler: (
        CreateProjectCommandHandler
    ) = Depends(
        get_create_project_handler
    ),
) -> dict[str, Any]:
    """
    Create a new project.
    """

    command = (
        CreateProjectCommand(
            organization_id=(
                tenant.organization_id
            ),
            owner_id=user.id,
            name=payload.name,
            slug=payload.slug,
            description=(
                payload.description
            ),
            repository_url=(
                payload.repository_url
            ),
            branch=payload.branch,
            metadata=payload.metadata,
        )
    )

    try:
        project = (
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
            "id": project.id,
            "name": (
                project.name
            ),
            "slug": (
                project.slug
            ),
            "status": (
                project.status.value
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
Get Project
=========================================================
"""


@router.get(
    "/{project_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "projects:read"
            )
        )
    ],
)
async def get_project(
    project_id: str,
    request: Request,
    include_metadata: bool = Query(
        default=True,
    ),
    include_statistics: bool = Query(
        default=False,
    ),
    include_workflows: bool = Query(
        default=False,
    ),
    include_deployments: bool = Query(
        default=False,
    ),
    handler: (
        GetProjectQueryHandler
    ) = Depends(
        get_project_query_handler
    ),
) -> dict[str, Any]:
    """
    Retrieve project details.
    """

    query = GetProjectQuery(
        project_id=project_id,
        include_metadata=(
            include_metadata
        ),
        include_statistics=(
            include_statistics
        ),
        include_workflows=(
            include_workflows
        ),
        include_deployments=(
            include_deployments
        ),
    )

    try:
        result = (
            await handler.execute(
                query
            )
        )

    except ValueError as error:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=str(error),
        ) from error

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
Deploy Project
=========================================================
"""


@router.post(
    "/{project_id}/deploy",
    status_code=(
        status.HTTP_202_ACCEPTED
    ),
    dependencies=[
        Depends(
            require_permission(
                "projects:deploy"
            )
        )
    ],
)
async def deploy_project(
    project_id: str,
    payload: DeployProjectRequest,
    request: Request,
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    handler: (
        DeployProjectCommandHandler
    ) = Depends(
        get_deploy_project_handler
    ),
) -> dict[str, Any]:
    """
    Trigger project deployment.
    """

    command = (
        DeployProjectCommand(
            project_id=project_id,
            deployed_by_id=user.id,
            environment=(
                payload.environment
            ),
            version=payload.version,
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
            "status": (
                result.status
            ),
            "version": (
                result.version
            ),
            "started_at": (
                result.started_at.isoformat()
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
List Projects
=========================================================
"""


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "projects:read"
            )
        )
    ],
)
async def list_projects(
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    project_service: (
        ProjectService
    ) = Depends(
        get_project_service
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
    List organization projects.
    """

    projects = (
        await project_service.list_projects_by_organization(
            tenant.organization_id,
            limit=limit,
            offset=offset,
        )
    )

    return {
        "data": [
            {
                "id": (
                    project.id
                ),
                "name": (
                    project.name
                ),
                "slug": (
                    project.slug
                ),
                "status": (
                    project.status.value
                ),
                "repository_url": (
                    project.repository_url
                ),
                "branch": (
                    project.branch
                ),
                "created_at": (
                    project.created_at.isoformat()
                ),
                "updated_at": (
                    project.updated_at.isoformat()
                ),
            }
            for project in projects
        ],
        "meta": {
            "limit": limit,
            "offset": offset,
            "count": len(
                projects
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
Archive Project
=========================================================
"""


@router.post(
    "/{project_id}/archive",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "projects:update"
            )
        )
    ],
)
async def archive_project(
    project_id: str,
    request: Request,
    project_service: (
        ProjectService
    ) = Depends(
        get_project_service
    ),
) -> dict[str, Any]:
    """
    Archive project.
    """

    try:
        project = (
            await project_service.archive_project(
                project_id
            )
        )

    except ValueError as error:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=str(error),
        ) from error

    return {
        "data": {
            "id": project.id,
            "status": (
                project.status.value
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
Delete Project
=========================================================
"""


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "projects:delete"
            )
        )
    ],
)
async def delete_project(
    project_id: str,
    request: Request,
    project_service: (
        ProjectService
    ) = Depends(
        get_project_service
    ),
) -> dict[str, Any]:
    """
    Delete project.
    """

    try:
        deleted = (
            await project_service.delete_project(
                project_id
            )
        )

    except ValueError as error:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=str(error),
        ) from error

    return {
        "data": {
            "deleted": deleted,
            "project_id": (
                project_id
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