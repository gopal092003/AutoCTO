from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

import structlog

from src.domain.AgentRegistration import (
    AgentRegistration,
)
from src.domain.AgentRegistration import (
    AgentRegistrationStatus,
)
from src.domain.Capability import (
    Capability,
)
from src.domain.Capability import (
    CapabilityStatus,
)
from src.domain.Capability import (
    CapabilityType,
)


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class RegistryStoreMetrics:

    registered_capabilities: int

    active_capabilities: int

    deprecated_capabilities: int

    archived_capabilities: int

    registered_agents: int

    active_agents: int

    suspended_agents: int

    failed_agents: int

    total_organizations: int

    total_projects: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "registered_capabilities": (
                self.registered_capabilities
            ),
            "active_capabilities": (
                self.active_capabilities
            ),
            "deprecated_capabilities": (
                self.deprecated_capabilities
            ),
            "archived_capabilities": (
                self.archived_capabilities
            ),
            "registered_agents": (
                self.registered_agents
            ),
            "active_agents": (
                self.active_agents
            ),
            "suspended_agents": (
                self.suspended_agents
            ),
            "failed_agents": (
                self.failed_agents
            ),
            "total_organizations": (
                self.total_organizations
            ),
            "total_projects": (
                self.total_projects
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class RegistryStore:

    capabilities: dict[
        str,
        Capability
    ]

    capability_slug_index: dict[
        str,
        str
    ]

    agent_registrations: dict[
        str,
        AgentRegistration
    ]

    organization_capabilities: dict[
        str,
        list[str]
    ]

    project_capabilities: dict[
        str,
        list[str]
    ]

    store_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def register_capability(
        self,
        capability: Capability,
    ) -> None:

        async with self.store_lock:

            logger.info(
                "Registering capability in store",
                extra={
                    "capability_id": (
                        capability
                        .capability_id
                    ),
                    "capability_slug": (
                        capability
                        .capability_slug
                    ),
                    "capability_type": (
                        capability
                        .capability_type
                        .value
                    ),
                },
            )

            self.capabilities[
                capability.capability_id
            ] = capability

            self.capability_slug_index[
                capability.capability_slug
            ] = capability.capability_id

            if (
                capability.organization_id
                is not None
            ):

                organization_capabilities = (
                    self
                    .organization_capabilities
                    .setdefault(
                        capability
                        .organization_id,
                        [],
                    )
                )

                if (
                    capability
                    .capability_id
                    not in (
                        organization_capabilities
                    )
                ):

                    organization_capabilities.append(
                        capability
                        .capability_id
                    )

            if (
                capability.project_id
                is not None
            ):

                project_capabilities = (
                    self
                    .project_capabilities
                    .setdefault(
                        capability
                        .project_id,
                        [],
                    )
                )

                if (
                    capability
                    .capability_id
                    not in (
                        project_capabilities
                    )
                ):

                    project_capabilities.append(
                        capability
                        .capability_id
                    )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Capability registered in store",
                extra={
                    "capability_id": (
                        capability
                        .capability_id
                    ),
                    "organization_id": (
                        capability
                        .organization_id
                    ),
                    "project_id": (
                        capability
                        .project_id
                    ),
                },
            )

    async def register_agent(
        self,
        registration: (
            AgentRegistration
        ),
    ) -> None:

        async with self.store_lock:

            logger.info(
                "Registering agent in store",
                extra={
                    "registration_id": (
                        registration
                        .registration_id
                    ),
                    "agent_id": (
                        registration
                        .agent_id
                    ),
                    "capability_id": (
                        registration
                        .capability_id
                    ),
                },
            )

            self.agent_registrations[
                registration.registration_id
            ] = registration

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Agent registered in store",
                extra={
                    "registration_id": (
                        registration
                        .registration_id
                    ),
                    "agent_id": (
                        registration
                        .agent_id
                    ),
                },
            )

    async def get_capability(
        self,
        capability_id: str,
    ) -> Capability | None:

        async with self.store_lock:

            capability = (
                self.capabilities.get(
                    capability_id,
                )
            )

            logger.info(
                "Capability retrieved",
                extra={
                    "capability_id": (
                        capability_id
                    ),
                    "capability_found": (
                        capability
                        is not None
                    ),
                },
            )

            return capability

    async def get_capability_by_slug(
        self,
        capability_slug: str,
    ) -> Capability | None:

        async with self.store_lock:

            capability_id = (
                self
                .capability_slug_index
                .get(
                    capability_slug,
                )
            )

            if capability_id is None:

                logger.info(
                    "Capability slug lookup failed",
                    extra={
                        "capability_slug": (
                            capability_slug
                        ),
                    },
                )

                return None

            capability = (
                self.capabilities.get(
                    capability_id,
                )
            )

            logger.info(
                "Capability retrieved by slug",
                extra={
                    "capability_slug": (
                        capability_slug
                    ),
                    "capability_found": (
                        capability
                        is not None
                    ),
                },
            )

            return capability

    async def get_registration(
        self,
        registration_id: str,
    ) -> (
        AgentRegistration
        | None
    ):

        async with self.store_lock:

            registration = (
                self.agent_registrations
                .get(
                    registration_id,
                )
            )

            logger.info(
                "Agent registration retrieved",
                extra={
                    "registration_id": (
                        registration_id
                    ),
                    "registration_found": (
                        registration
                        is not None
                    ),
                },
            )

            return registration

    async def list_capabilities(
        self,
        capability_type: (
            CapabilityType
            | None
        ) = None,
    ) -> list[Capability]:

        async with self.store_lock:

            capabilities = list(
                self.capabilities
                .values()
            )

            if (
                capability_type
                is not None
            ):

                capabilities = [
                    capability
                    for capability in (
                        capabilities
                    )
                    if (
                        capability
                        .capability_type
                        == capability_type
                    )
                ]

            logger.info(
                "Capabilities listed",
                extra={
                    "capability_count": len(
                        capabilities
                    ),
                    "capability_type": (
                        capability_type
                        .value
                        if (
                            capability_type
                            is not None
                        )
                        else None
                    ),
                },
            )

            return capabilities

    async def list_organization_capabilities(
        self,
        organization_id: str,
    ) -> list[Capability]:

        async with self.store_lock:

            capability_ids = (
                self
                .organization_capabilities
                .get(
                    organization_id,
                    [],
                )
            )

            capabilities = [
                capability
                for capability_id in (
                    capability_ids
                )
                for capability in [
                    self.capabilities.get(
                        capability_id,
                    )
                ]
                if capability is not None
            ]

            logger.info(
                "Organization capabilities listed",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "capability_count": len(
                        capabilities
                    ),
                },
            )

            return capabilities

    async def list_project_capabilities(
        self,
        project_id: str,
    ) -> list[Capability]:

        async with self.store_lock:

            capability_ids = (
                self
                .project_capabilities
                .get(
                    project_id,
                    [],
                )
            )

            capabilities = [
                capability
                for capability_id in (
                    capability_ids
                )
                for capability in [
                    self.capabilities.get(
                        capability_id,
                    )
                ]
                if capability is not None
            ]

            logger.info(
                "Project capabilities listed",
                extra={
                    "project_id": (
                        project_id
                    ),
                    "capability_count": len(
                        capabilities
                    ),
                },
            )

            return capabilities

    async def deactivate_capability(
        self,
        capability_id: str,
    ) -> bool:

        async with self.store_lock:

            capability = (
                self.capabilities.get(
                    capability_id,
                )
            )

            if capability is None:

                logger.info(
                    "Capability deactivation skipped",
                    extra={
                        "capability_id": (
                            capability_id
                        ),
                        "reason": (
                            "capability_not_found"
                        ),
                    },
                )

                return False

            capability.disable()

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Capability deactivated",
                extra={
                    "capability_id": (
                        capability_id
                    ),
                    "capability_slug": (
                        capability
                        .capability_slug
                    ),
                },
            )

            return True

    def metrics(
        self,
    ) -> RegistryStoreMetrics:

        active_capabilities = 0

        deprecated_capabilities = 0

        archived_capabilities = 0

        active_agents = 0

        suspended_agents = 0

        failed_agents = 0

        organizations: set[str] = set()

        projects: set[str] = set()

        for capability in (
            self.capabilities.values()
        ):

            if (
                capability.status
                == CapabilityStatus
                .ACTIVE
            ):

                active_capabilities += 1

            elif (
                capability.status
                == CapabilityStatus
                .DEPRECATED
            ):

                deprecated_capabilities += 1

            elif (
                capability.status
                == CapabilityStatus
                .ARCHIVED
            ):

                archived_capabilities += 1

            if (
                capability.organization_id
                is not None
            ):

                organizations.add(
                    capability
                    .organization_id
                )

            if (
                capability.project_id
                is not None
            ):

                projects.add(
                    capability.project_id
                )

        for registration in (
            self.agent_registrations
            .values()
        ):

            if (
                registration.status
                == AgentRegistrationStatus
                .ACTIVE
            ):

                active_agents += 1

            elif (
                registration.status
                == AgentRegistrationStatus
                .SUSPENDED
            ):

                suspended_agents += 1

            elif (
                registration.status
                == AgentRegistrationStatus
                .FAILED
            ):

                failed_agents += 1

        return RegistryStoreMetrics(
            registered_capabilities=len(
                self.capabilities
            ),
            active_capabilities=(
                active_capabilities
            ),
            deprecated_capabilities=(
                deprecated_capabilities
            ),
            archived_capabilities=(
                archived_capabilities
            ),
            registered_agents=len(
                self.agent_registrations
            ),
            active_agents=active_agents,
            suspended_agents=(
                suspended_agents
            ),
            failed_agents=failed_agents,
            total_organizations=len(
                organizations
            ),
            total_projects=len(
                projects
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "capabilities": {
                capability_id: (
                    capability.snapshot()
                )
                for (
                    capability_id,
                    capability
                ) in (
                    self.capabilities
                    .items()
                )
            },
            "agent_registrations": {
                registration_id: (
                    registration
                    .snapshot()
                )
                for (
                    registration_id,
                    registration
                ) in (
                    self.agent_registrations
                    .items()
                )
            },
            "organization_capabilities": (
                self
                .organization_capabilities
            ),
            "project_capabilities": (
                self.project_capabilities
            ),
            "metrics": (
                self.metrics()
                .snapshot()
            ),
            "created_at": (
                self.created_at
                .isoformat()
            ),
            "updated_at": (
                self.updated_at
                .isoformat()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_registry_store(
) -> RegistryStore:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    registry_store = RegistryStore(
        capabilities={},
        capability_slug_index={},
        agent_registrations={},
        organization_capabilities={},
        project_capabilities={},
        store_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Registry store created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return registry_store