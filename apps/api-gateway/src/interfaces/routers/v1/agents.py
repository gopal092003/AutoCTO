"""
=========================================================
Agents Router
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

from autocto_api_gateway.src.application.queries.list_agents import (
    ListAgentsQuery,
)
from autocto_api_gateway.src.application.queries.list_agents import (
    ListAgentsQueryHandler,
)
from autocto_api_gateway.src.domain.agent.AgentService import (
    AgentService,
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
    prefix="/v1/agents",
    tags=["agents"],
)


"""
=========================================================
Request Models
=========================================================
"""


class CreateAgentRequest(
    BaseModel
):
    """
    Create agent payload.
    """

    workflow_id: (
        str | None
    ) = None

    name: str = Field(
        min_length=3,
        max_length=120,
    )

    description: (
        str | None
    ) = None

    role: str = Field(
        min_length=2,
        max_length=120,
    )

    provider: str

    model: str

    system_prompt: (
        str | None
    ) = None

    tags: list[str] = Field(
        default_factory=list
    )

    metadata: (
        dict[str, Any]
        | None
    ) = None


class UpdateAgentRequest(
    BaseModel
):
    """
    Update agent payload.
    """

    name: str | None = None

    description: (
        str | None
    ) = None

    role: str | None = None

    status: str | None = None

    tags: list[str] | None = None

    metadata: (
        dict[str, Any]
        | None
    ) = None


"""
=========================================================
Dependencies
=========================================================
"""


def get_agent_service(
) -> AgentService:
    """
    Resolve agent service.
    """

    raise NotImplementedError(
        "Agent service dependency not configured"
    )


def get_list_agents_handler(
    agent_service: (
        AgentService
    ) = Depends(
        get_agent_service
    ),
) -> ListAgentsQueryHandler:
    """
    Resolve list agents handler.
    """

    return (
        ListAgentsQueryHandler(
            agent_service
        )
    )


"""
=========================================================
List Agents
=========================================================
"""


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "agents:read"
            )
        )
    ],
)
async def list_agents(
    request: Request,
    workflow_id: (
        str | None
    ) = Query(
        default=None
    ),
    created_by_id: (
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
    provider: (
        str | None
    ) = Query(
        default=None
    ),
    tag: str | None = Query(
        default=None
    ),
    include_tools: bool = Query(
        default=True
    ),
    include_metadata: bool = Query(
        default=False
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
    handler: (
        ListAgentsQueryHandler
    ) = Depends(
        get_list_agents_handler
    ),
) -> dict[str, Any]:
    """
    List agents with filtering.
    """

    query = ListAgentsQuery(
        workflow_id=workflow_id,
        created_by_id=(
            created_by_id
        ),
        status=status_filter,
        provider=provider,
        tag=tag,
        include_tools=(
            include_tools
        ),
        include_metadata=(
            include_metadata
        ),
        limit=limit,
        offset=offset,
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
                status.HTTP_400_BAD_REQUEST
            ),
            detail=str(error),
        ) from error

    return {
        "data": {
            "items": (
                result.items
            ),
            "total": (
                result.total
            ),
            "limit": (
                result.limit
            ),
            "offset": (
                result.offset
            ),
            "has_more": (
                result.has_more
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
Get Agent
=========================================================
"""


@router.get(
    "/{agent_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "agents:read"
            )
        )
    ],
)
async def get_agent(
    agent_id: str,
    request: Request,
    agent_service: (
        AgentService
    ) = Depends(
        get_agent_service
    ),
) -> dict[str, Any]:
    """
    Retrieve agent details.
    """

    try:
        agent = (
            await agent_service.get_agent(
                agent_id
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
            "id": agent.id,
            "workflow_id": (
                agent.workflow_id
            ),
            "created_by_id": (
                agent.created_by_id
            ),
            "name": agent.name,
            "description": (
                agent.description
            ),
            "role": agent.role,
            "provider": (
                agent.provider.value
            ),
            "model": (
                agent.model
            ),
            "status": (
                agent.status.value
            ),
            "tags": agent.tags,
            "metadata": (
                agent.metadata
            ),
            "tools": [
                {
                    "name": (
                        tool.name
                    ),
                    "description": (
                        tool.description
                    ),
                    "enabled": (
                        tool.enabled
                    ),
                    "permissions": (
                        tool.permissions
                    ),
                }
                for tool in agent.tools
            ],
            "created_at": (
                agent.created_at.isoformat()
            ),
            "updated_at": (
                agent.updated_at.isoformat()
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
Create Agent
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
                "agents:create"
            )
        )
    ],
)
async def create_agent(
    payload: CreateAgentRequest,
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    agent_service: (
        AgentService
    ) = Depends(
        get_agent_service
    ),
) -> dict[str, Any]:
    """
    Create agent.
    """

    try:
        agent = (
            await agent_service.create_agent(
                workflow_id=(
                    payload.workflow_id
                ),
                created_by_id=(
                    user.id
                ),
                name=payload.name,
                description=(
                    payload.description
                ),
                role=payload.role,
                provider=(
                    payload.provider
                ),
                model=payload.model,
                system_prompt=(
                    payload.system_prompt
                ),
                tags=payload.tags,
                metadata=(
                    payload.metadata
                    or {}
                ),
                organization_id=(
                    tenant.organization_id
                ),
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
            "id": agent.id,
            "name": (
                agent.name
            ),
            "provider": (
                agent.provider.value
            ),
            "model": (
                agent.model
            ),
            "status": (
                agent.status.value
            ),
        },
        "meta": {
            "correlation_id": (
                get_correlation_id(
                    request
                )
            ),
            "organization_id": (
                tenant.organization_id
            ),
        },
    }


"""
=========================================================
Update Agent
=========================================================
"""


@router.patch(
    "/{agent_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "agents:update"
            )
        )
    ],
)
async def update_agent(
    agent_id: str,
    payload: UpdateAgentRequest,
    request: Request,
    agent_service: (
        AgentService
    ) = Depends(
        get_agent_service
    ),
) -> dict[str, Any]:
    """
    Update agent.
    """

    try:
        agent = (
            await agent_service.update_agent(
                agent_id,
                name=payload.name,
                description=(
                    payload.description
                ),
                role=payload.role,
                status=payload.status,
                tags=payload.tags,
                metadata=(
                    payload.metadata
                ),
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
            "id": agent.id,
            "name": (
                agent.name
            ),
            "status": (
                agent.status.value
            ),
            "updated_at": (
                agent.updated_at.isoformat()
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
Delete Agent
=========================================================
"""


@router.delete(
    "/{agent_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "agents:delete"
            )
        )
    ],
)
async def delete_agent(
    agent_id: str,
    request: Request,
    agent_service: (
        AgentService
    ) = Depends(
        get_agent_service
    ),
) -> dict[str, Any]:
    """
    Delete agent.
    """

    try:
        deleted = (
            await agent_service.delete_agent(
                agent_id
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
            "agent_id": (
                agent_id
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
Activate Agent
=========================================================
"""


@router.post(
    "/{agent_id}/activate",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "agents:update"
            )
        )
    ],
)
async def activate_agent(
    agent_id: str,
    request: Request,
    agent_service: (
        AgentService
    ) = Depends(
        get_agent_service
    ),
) -> dict[str, Any]:
    """
    Activate agent.
    """

    try:
        agent = (
            await agent_service.activate_agent(
                agent_id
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
            "id": agent.id,
            "status": (
                agent.status.value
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
Pause Agent
=========================================================
"""


@router.post(
    "/{agent_id}/pause",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "agents:update"
            )
        )
    ],
)
async def pause_agent(
    agent_id: str,
    request: Request,
    agent_service: (
        AgentService
    ) = Depends(
        get_agent_service
    ),
) -> dict[str, Any]:
    """
    Pause agent.
    """

    try:
        agent = (
            await agent_service.pause_agent(
                agent_id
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
            "id": agent.id,
            "status": (
                agent.status.value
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