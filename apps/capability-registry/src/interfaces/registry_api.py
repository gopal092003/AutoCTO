from __future__ import annotations

from typing import Any

import structlog
from fastapi import APIRouter
from fastapi import HTTPException
from pydantic import BaseModel
from pydantic import Field

from src.application.check_permission import (
    PermissionChecker,
)
from src.application.resolve_capability import (
    CapabilityResolver,
)
from src.application.resolve_capability import (
    CapabilityResolutionResult,
)
from src.application.register_agent import (
    AgentRegistrar,
)
from src.application.register_agent import (
    AgentRegistrationResult,
)
from src.domain.AgentRegistration import (
    AgentExecutionMode,
)
from src.domain.AgentRegistration import (
    AgentIsolationMode,
)
from src.domain.AgentRegistration import (
    AgentRuntimeType,
)
from src.domain.Capability import (
    Capability,
)
from src.domain.Capability import (
    CapabilityScope,
)
from src.domain.Capability import (
    CapabilityStatus,
)
from src.domain.Capability import (
    CapabilityType,
)
from src.domain.Capability import (
    CapabilityVisibility,
)
from src.domain.Capability import (
    create_capability,
)
from src.domain.PermissionMatrix import (
    PermissionAction,
)
from src.domain.PermissionMatrix import (
    PermissionResource,
)
from src.domain.PermissionMatrix import (
    PermissionScope,
)
from src.domain.PermissionMatrix import (
    RegistryRole,
)
from src.infrastructure.registry_store import (
    RegistryStore,
)
from src.infrastructure.registry_store import (
    create_registry_store,
)


logger = structlog.get_logger(__name__)


router = APIRouter(
    prefix="/registry",
    tags=["capability-registry"],
)


registry_store: RegistryStore = (
    create_registry_store()
)

capability_resolver = (
    CapabilityResolver(
        capabilities={},
        resolver_lock=__import__(
            "asyncio"
        ).Lock(),
    )
)

agent_registrar = (
    AgentRegistrar(
        registrations={},
        registrar_lock=__import__(
            "asyncio"
        ).Lock(),
    )
)

permission_checker = (
    PermissionChecker(
        permission_matrix=__import__(
            "src.domain.PermissionMatrix",
            fromlist=[
                "create_permission_matrix"
            ],
        ).create_permission_matrix(
            matrix_name=(
                "default-capability-registry"
            ),
            version="1.0.0",
        ),
        checker_lock=__import__(
            "asyncio"
        ).Lock(),
    )
)


class CapabilityRegistrationRequest(
    BaseModel,
):

    capability_name: str

    capability_slug: str

    capability_type: CapabilityType

    scope: CapabilityScope

    visibility: (
        CapabilityVisibility
    )

    version: str

    description: str

    owner_team: str

    runtime: str

    entrypoint: str

    supported_regions: list[
        str
    ] = Field(
        default_factory=list,
    )

    supported_models: list[
        str
    ] = Field(
        default_factory=list,
    )

    required_permissions: list[
        str
    ] = Field(
        default_factory=list,
    )

    organization_id: (
        str
        | None
    ) = None

    project_id: (
        str
        | None
    ) = None

    tenant_id: (
        str
        | None
    ) = None

    tags: dict[str, str] = Field(
        default_factory=dict,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )


class AgentRegistrationRequest(
    BaseModel,
):

    capability_id: str

    agent_id: str

    agent_name: str

    agent_slug: str

    organization_id: str

    project_id: str

    tenant_id: str

    execution_mode: (
        AgentExecutionMode
    )

    runtime_type: (
        AgentRuntimeType
    )

    isolation_mode: (
        AgentIsolationMode
    )

    runtime_version: str

    endpoint: str

    supported_models: list[
        str
    ] = Field(
        default_factory=list,
    )

    supported_regions: list[
        str
    ] = Field(
        default_factory=list,
    )

    permissions: list[
        str
    ] = Field(
        default_factory=list,
    )

    environment_variables: (
        dict[str, str]
    ) = Field(
        default_factory=dict,
    )

    labels: dict[str, str] = Field(
        default_factory=dict,
    )

    metadata: dict[str, str] = Field(
        default_factory=dict,
    )


class CapabilityResolutionRequest(
    BaseModel,
):

    capability_slug: str

    capability_type: (
        CapabilityType
        | None
    ) = None

    version: str | None = None

    region: str | None = None

    model: str | None = None

    organization_id: (
        str
        | None
    ) = None

    project_id: (
        str
        | None
    ) = None


class PermissionCheckRequest(
    BaseModel,
):

    role: RegistryRole

    scope: PermissionScope

    resource: (
        PermissionResource
    )

    action: PermissionAction

    context: dict[str, str] = Field(
        default_factory=dict,
    )


@router.post(
    "/capabilities/register",
)
async def register_capability(
    request: (
        CapabilityRegistrationRequest
    ),
) -> dict[str, Any]:

    logger.info(
        "Capability registration requested",
        extra={
            "capability_slug": (
                request.capability_slug
            ),
            "capability_type": (
                request.capability_type
                .value
            ),
        },
    )

    capability = create_capability(
        capability_name=(
            request.capability_name
        ),
        capability_slug=(
            request.capability_slug
        ),
        capability_type=(
            request.capability_type
        ),
        scope=request.scope,
        visibility=(
            request.visibility
        ),
        version=request.version,
        description=(
            request.description
        ),
        owner_team=(
            request.owner_team
        ),
        runtime=request.runtime,
        entrypoint=(
            request.entrypoint
        ),
        supported_regions=(
            request.supported_regions
        ),
        supported_models=(
            request.supported_models
        ),
        required_permissions=(
            request
            .required_permissions
        ),
        organization_id=(
            request.organization_id
        ),
        project_id=(
            request.project_id
        ),
        tenant_id=request.tenant_id,
        tags=request.tags,
        metadata=request.metadata,
    )

    capability.activate()

    await registry_store.register_capability(
        capability=capability,
    )

    await capability_resolver.register_capability(
        capability=capability,
    )

    logger.info(
        "Capability registered",
        extra={
            "capability_id": (
                capability
                .capability_id
            ),
            "capability_slug": (
                capability
                .capability_slug
            ),
        },
    )

    return capability.snapshot()


@router.post(
    "/agents/register",
)
async def register_agent(
    request: (
        AgentRegistrationRequest
    ),
) -> dict[str, Any]:

    logger.info(
        "Agent registration requested",
        extra={
            "agent_id": (
                request.agent_id
            ),
            "capability_id": (
                request.capability_id
            ),
        },
    )

    capability = (
        await registry_store
        .get_capability(
            capability_id=(
                request
                .capability_id
            ),
        )
    )

    if capability is None:

        raise HTTPException(
            status_code=404,
            detail=(
                "Capability not found"
            ),
        )

    if (
        capability.status
        != CapabilityStatus.ACTIVE
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "Capability is not active"
            ),
        )

    registration_result: (
        AgentRegistrationResult
    ) = await (
        agent_registrar
        .register_agent(
            capability=capability,
            agent_id=(
                request.agent_id
            ),
            agent_name=(
                request.agent_name
            ),
            agent_slug=(
                request.agent_slug
            ),
            organization_id=(
                request
                .organization_id
            ),
            project_id=(
                request.project_id
            ),
            tenant_id=(
                request.tenant_id
            ),
            execution_mode=(
                request
                .execution_mode
            ),
            runtime_type=(
                request.runtime_type
            ),
            isolation_mode=(
                request
                .isolation_mode
            ),
            runtime_version=(
                request
                .runtime_version
            ),
            endpoint=request.endpoint,
            supported_models=(
                request
                .supported_models
            ),
            supported_regions=(
                request
                .supported_regions
            ),
            permissions=(
                request.permissions
            ),
            environment_variables=(
                request
                .environment_variables
            ),
            labels=request.labels,
            metadata=request.metadata,
        )
    )

    registration = (
        await agent_registrar
        .get_registration(
            registration_id=(
                registration_result
                .registration_id
            ),
        )
    )

    if registration is not None:

        await registry_store.register_agent(
            registration=registration,
        )

    logger.info(
        "Agent registered",
        extra={
            "registration_id": (
                registration_result
                .registration_id
            ),
            "agent_id": (
                request.agent_id
            ),
        },
    )

    return (
        registration_result
        .snapshot()
    )


@router.post(
    "/capabilities/resolve",
)
async def resolve_capability(
    request: (
        CapabilityResolutionRequest
    ),
) -> dict[str, Any]:

    logger.info(
        "Capability resolution requested",
        extra={
            "capability_slug": (
                request.capability_slug
            ),
        },
    )

    resolution_result: (
        CapabilityResolutionResult
    ) = await (
        capability_resolver
        .resolve_capability(
            capability_slug=(
                request
                .capability_slug
            ),
            capability_type=(
                request
                .capability_type
            ),
            version=request.version,
            region=request.region,
            model=request.model,
            organization_id=(
                request
                .organization_id
            ),
            project_id=(
                request.project_id
            ),
        )
    )

    if (
        resolution_result
        .capability_id
        is None
    ):

        raise HTTPException(
            status_code=404,
            detail=(
                "Capability could not be resolved"
            ),
        )

    logger.info(
        "Capability resolved",
        extra={
            "capability_id": (
                resolution_result
                .capability_id
            ),
            "capability_slug": (
                request
                .capability_slug
            ),
        },
    )

    return (
        resolution_result
        .snapshot()
    )


@router.post(
    "/permissions/check",
)
async def check_permission(
    request: (
        PermissionCheckRequest
    ),
) -> dict[str, Any]:

    logger.info(
        "Permission check requested",
        extra={
            "role": (
                request.role.value
            ),
            "resource": (
                request.resource
                .value
            ),
            "action": (
                request.action
                .value
            ),
        },
    )

    permission_result = (
        await permission_checker
        .check_permission(
            role=request.role,
            scope=request.scope,
            resource=(
                request.resource
            ),
            action=request.action,
            context=request.context,
        )
    )

    logger.info(
        "Permission check completed",
        extra={
            "authorized": (
                permission_result
                .authorized
            ),
            "role": (
                request.role.value
            ),
        },
    )

    return (
        permission_result
        .snapshot()
    )


@router.get(
    "/capabilities",
)
async def list_capabilities(
) -> list[dict[str, Any]]:

    capabilities = (
        await registry_store
        .list_capabilities()
    )

    logger.info(
        "Capabilities listed",
        extra={
            "capability_count": len(
                capabilities
            ),
        },
    )

    return [
        capability.snapshot()
        for capability in capabilities
    ]


@router.get(
    "/metrics",
)
async def registry_metrics(
) -> dict[str, Any]:

    logger.info(
        "Registry metrics requested",
        extra={},
    )

    return {
        "registry_store": (
            registry_store
            .metrics()
            .snapshot()
        ),
        "capability_resolver": (
            capability_resolver
            .metrics()
            .snapshot()
        ),
        "agent_registrar": (
            agent_registrar
            .metrics()
            .snapshot()
        ),
        "permission_checker": (
            permission_checker
            .metrics()
            .snapshot()
        ),
    }