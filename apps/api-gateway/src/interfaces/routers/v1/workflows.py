"""
=========================================================
Workflows Router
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

from autocto_api_gateway.src.application.commands.trigger_workflow import (
    TriggerWorkflowCommand,
)
from autocto_api_gateway.src.application.commands.trigger_workflow import (
    TriggerWorkflowCommandHandler,
)
from autocto_api_gateway.src.domain.workflow.WorkflowService import (
    WorkflowService,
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
    prefix="/v1/workflows",
    tags=["workflows"],
)


"""
=========================================================
Request Models
=========================================================
"""


class CreateWorkflowRequest(
    BaseModel
):
    """
    Create workflow payload.
    """

    project_id: str

    name: str = Field(
        min_length=3,
        max_length=120,
    )

    trigger_type: str

    description: (
        str | None
    ) = None

    version: str = "1.0.0"

    trigger_metadata: (
        dict[str, Any]
        | None
    ) = None

    cron: str | None = None

    timezone: str = "UTC"

    parallel: bool = False

    timeout_ms: int = Field(
        default=600000,
        gt=0,
    )


class TriggerWorkflowRequest(
    BaseModel
):
    """
    Trigger workflow payload.
    """

    input_data: dict[
        str,
        Any,
    ] = Field(
        default_factory=dict
    )

    correlation_id: (
        str | None
    ) = None

    metadata: (
        dict[str, Any]
        | None
    ) = None


class AddWorkflowStepRequest(
    BaseModel
):
    """
    Add workflow step payload.
    """

    step_id: str

    name: str

    step_type: str

    enabled: bool = True

    timeout_ms: int = Field(
        default=30000,
        gt=0,
    )

    retry_attempts: int = Field(
        default=3,
        ge=0,
    )

    retry_delay_ms: int = Field(
        default=1000,
        ge=0,
    )

    depends_on: list[str] = (
        Field(default_factory=list)
    )

    configuration: (
        dict[str, Any]
        | None
    ) = None

    conditions: list[
        dict[str, Any]
    ] = Field(
        default_factory=list
    )


"""
=========================================================
Dependencies
=========================================================
"""


def get_workflow_service(
) -> WorkflowService:
    """
    Resolve workflow service.
    """

    raise NotImplementedError(
        "Workflow service dependency not configured"
    )


def get_trigger_workflow_handler(
    workflow_service: (
        WorkflowService
    ) = Depends(
        get_workflow_service
    ),
) -> TriggerWorkflowCommandHandler:
    """
    Resolve workflow trigger handler.
    """

    return (
        TriggerWorkflowCommandHandler(
            workflow_service
        )
    )


"""
=========================================================
Create Workflow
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
                "workflows:create"
            )
        )
    ],
)
async def create_workflow(
    payload: CreateWorkflowRequest,
    request: Request,
    tenant: TenantContext = Depends(
        get_tenant_context
    ),
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    workflow_service: (
        WorkflowService
    ) = Depends(
        get_workflow_service
    ),
) -> dict[str, Any]:
    """
    Create workflow.
    """

    try:
        workflow = (
            await workflow_service.create_workflow(
                project_id=(
                    payload.project_id
                ),
                created_by_id=(
                    user.id
                ),
                name=payload.name,
                trigger_type=(
                    payload.trigger_type
                ),
                description=(
                    payload.description
                ),
                version=(
                    payload.version
                ),
                trigger_metadata=(
                    payload.trigger_metadata
                ),
                cron=payload.cron,
                timezone=(
                    payload.timezone
                ),
                parallel=(
                    payload.parallel
                ),
                timeout_ms=(
                    payload.timeout_ms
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
            "id": workflow.id,
            "project_id": (
                workflow.project_id
            ),
            "name": (
                workflow.name
            ),
            "status": (
                workflow.status.value
            ),
            "trigger_type": (
                workflow.trigger.type.value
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
Get Workflow
=========================================================
"""


@router.get(
    "/{workflow_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "workflows:read"
            )
        )
    ],
)
async def get_workflow(
    workflow_id: str,
    request: Request,
    workflow_service: (
        WorkflowService
    ) = Depends(
        get_workflow_service
    ),
) -> dict[str, Any]:
    """
    Retrieve workflow.
    """

    try:
        workflow = (
            await workflow_service.get_workflow(
                workflow_id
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
            "id": workflow.id,
            "project_id": (
                workflow.project_id
            ),
            "created_by_id": (
                workflow.created_by_id
            ),
            "name": workflow.name,
            "description": (
                workflow.description
            ),
            "version": (
                workflow.version
            ),
            "status": (
                workflow.status.value
            ),
            "parallel": (
                workflow.parallel
            ),
            "timeout_ms": (
                workflow.timeout_ms
            ),
            "trigger": {
                "type": (
                    workflow.trigger.type.value
                ),
                "enabled": (
                    workflow.trigger.enabled
                ),
                "cron": (
                    workflow.trigger.cron
                ),
                "timezone": (
                    workflow.trigger.timezone
                ),
                "metadata": (
                    workflow.trigger.metadata
                ),
            },
            "steps": [
                {
                    "id": (
                        step.id
                    ),
                    "name": (
                        step.name
                    ),
                    "type": (
                        step.type.value
                    ),
                    "enabled": (
                        step.enabled
                    ),
                    "depends_on": (
                        step.depends_on
                    ),
                }
                for step in workflow.steps
            ],
            "variables": [
                {
                    "key": (
                        variable.key
                    ),
                    "type": (
                        variable.type
                    ),
                    "required": (
                        variable.required
                    ),
                    "secret": (
                        variable.secret
                    ),
                }
                for variable in workflow.variables
            ],
            "metadata": (
                workflow.metadata
            ),
            "created_at": (
                workflow.created_at.isoformat()
            ),
            "updated_at": (
                workflow.updated_at.isoformat()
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
List Workflows
=========================================================
"""


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "workflows:read"
            )
        )
    ],
)
async def list_workflows(
    request: Request,
    project_id: (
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
    workflow_service: (
        WorkflowService
    ) = Depends(
        get_workflow_service
    ),
) -> dict[str, Any]:
    """
    List workflows.
    """

    try:
        if project_id:
            workflows = (
                await workflow_service.list_workflows_by_project(
                    project_id
                )
            )

        elif created_by_id:
            workflows = (
                await workflow_service.list_workflows_by_creator(
                    created_by_id
                )
            )

        elif status_filter:
            workflows = (
                await workflow_service.list_workflows_by_status(
                    status_filter
                )
            )

        else:
            raise HTTPException(
                status_code=(
                    status.HTTP_400_BAD_REQUEST
                ),
                detail=(
                    "At least one filter is required"
                ),
            )

    except ValueError as error:
        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=str(error),
        ) from error

    return {
        "data": [
            {
                "id": (
                    workflow.id
                ),
                "project_id": (
                    workflow.project_id
                ),
                "name": (
                    workflow.name
                ),
                "status": (
                    workflow.status.value
                ),
                "trigger_type": (
                    workflow.trigger.type.value
                ),
                "step_count": (
                    workflow.total_steps
                ),
                "enabled_steps": (
                    workflow.enabled_steps
                ),
                "created_at": (
                    workflow.created_at.isoformat()
                ),
                "updated_at": (
                    workflow.updated_at.isoformat()
                ),
            }
            for workflow in workflows
        ],
        "meta": {
            "count": len(
                workflows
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
Trigger Workflow
=========================================================
"""


@router.post(
    "/{workflow_id}/trigger",
    status_code=(
        status.HTTP_202_ACCEPTED
    ),
    dependencies=[
        Depends(
            require_permission(
                "workflows:trigger"
            )
        )
    ],
)
async def trigger_workflow(
    workflow_id: str,
    payload: TriggerWorkflowRequest,
    request: Request,
    user: AuthenticatedUser = Depends(
        get_authenticated_user
    ),
    handler: (
        TriggerWorkflowCommandHandler
    ) = Depends(
        get_trigger_workflow_handler
    ),
) -> dict[str, Any]:
    """
    Trigger workflow execution.
    """

    command = (
        TriggerWorkflowCommand(
            workflow_id=workflow_id,
            triggered_by_id=user.id,
            input_data=(
                payload.input_data
            ),
            correlation_id=(
                payload.correlation_id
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
            "execution_id": (
                result.execution_id
            ),
            "workflow_id": (
                result.workflow_id
            ),
            "status": (
                result.status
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
Add Workflow Step
=========================================================
"""


@router.post(
    "/{workflow_id}/steps",
    status_code=(
        status.HTTP_201_CREATED
    ),
    dependencies=[
        Depends(
            require_permission(
                "workflows:update"
            )
        )
    ],
)
async def add_workflow_step(
    workflow_id: str,
    payload: AddWorkflowStepRequest,
    request: Request,
    workflow_service: (
        WorkflowService
    ) = Depends(
        get_workflow_service
    ),
) -> dict[str, Any]:
    """
    Add workflow step.
    """

    try:
        workflow = (
            await workflow_service.add_step(
                workflow_id,
                step_id=(
                    payload.step_id
                ),
                name=payload.name,
                step_type=(
                    payload.step_type
                ),
                enabled=(
                    payload.enabled
                ),
                timeout_ms=(
                    payload.timeout_ms
                ),
                retry_attempts=(
                    payload.retry_attempts
                ),
                retry_delay_ms=(
                    payload.retry_delay_ms
                ),
                depends_on=(
                    payload.depends_on
                ),
                configuration=(
                    payload.configuration
                ),
                conditions=(
                    payload.conditions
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
            "workflow_id": (
                workflow.id
            ),
            "step_count": (
                workflow.total_steps
            ),
            "enabled_steps": (
                workflow.enabled_steps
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
Activate Workflow
=========================================================
"""


@router.post(
    "/{workflow_id}/activate",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "workflows:update"
            )
        )
    ],
)
async def activate_workflow(
    workflow_id: str,
    request: Request,
    workflow_service: (
        WorkflowService
    ) = Depends(
        get_workflow_service
    ),
) -> dict[str, Any]:
    """
    Activate workflow.
    """

    try:
        workflow = (
            await workflow_service.activate_workflow(
                workflow_id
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
            "id": workflow.id,
            "status": (
                workflow.status.value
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
Pause Workflow
=========================================================
"""


@router.post(
    "/{workflow_id}/pause",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_permission(
                "workflows:update"
            )
        )
    ],
)
async def pause_workflow(
    workflow_id: str,
    request: Request,
    workflow_service: (
        WorkflowService
    ) = Depends(
        get_workflow_service
    ),
) -> dict[str, Any]:
    """
    Pause workflow.
    """

    try:
        workflow = (
            await workflow_service.pause_workflow(
                workflow_id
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
            "id": workflow.id,
            "status": (
                workflow.status.value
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