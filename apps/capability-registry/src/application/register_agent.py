from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

import structlog

from src.domain.AgentRegistration import (
    AgentExecutionMode,
)
from src.domain.AgentRegistration import (
    AgentIsolationMode,
)
from src.domain.AgentRegistration import (
    AgentRegistration,
)
from src.domain.AgentRegistration import (
    AgentRegistrationStatus,
)
from src.domain.AgentRegistration import (
    AgentRuntimeType,
)
from src.domain.AgentRegistration import (
    create_agent_registration,
)
from src.domain.Capability import (
    Capability,
)
from src.domain.Capability import (
    CapabilityStatus,
)


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class AgentRegistrationResult:

    registration_id: str

    agent_id: str

    capability_id: str

    organization_id: str

    registration_status: str

    activation_completed: bool

    validated_permissions: bool

    validated_runtime: bool

    registered_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "registration_id": (
                self.registration_id
            ),
            "agent_id": self.agent_id,
            "capability_id": (
                self.capability_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "registration_status": (
                self.registration_status
            ),
            "activation_completed": (
                self.activation_completed
            ),
            "validated_permissions": (
                self.validated_permissions
            ),
            "validated_runtime": (
                self.validated_runtime
            ),
            "registered_at": (
                self.registered_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class AgentRegistrarMetrics:

    total_registrations: int

    successful_registrations: int

    failed_registrations: int

    active_agents: int

    suspended_agents: int

    failed_agents: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_registrations": (
                self.total_registrations
            ),
            "successful_registrations": (
                self.successful_registrations
            ),
            "failed_registrations": (
                self.failed_registrations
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
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class AgentRegistrar:

    registrations: dict[
        str,
        AgentRegistration
    ]

    registrar_lock: asyncio.Lock

    total_registrations: int = 0

    successful_registrations: int = 0

    failed_registrations: int = 0

    async def register_agent(
        self,
        capability: Capability,
        agent_id: str,
        agent_name: str,
        agent_slug: str,
        organization_id: str,
        project_id: str,
        tenant_id: str,
        execution_mode: AgentExecutionMode,
        runtime_type: AgentRuntimeType,
        isolation_mode: AgentIsolationMode,
        runtime_version: str,
        endpoint: str,
        supported_models: list[str],
        supported_regions: list[str],
        permissions: list[str],
        environment_variables: (
            dict[str, str]
            | None
        ) = None,
        labels: (
            dict[str, str]
            | None
        ) = None,
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> (
        AgentRegistrationResult
    ):

        async with self.registrar_lock:

            logger.info(
                "Registering agent",
                extra={
                    "agent_id": agent_id,
                    "capability_id": (
                        capability
                        .capability_id
                    ),
                    "organization_id": (
                        organization_id
                    ),
                    "runtime_type": (
                        runtime_type
                        .value
                    ),
                },
            )

            self.total_registrations += 1

            try:

                if (
                    capability.status
                    != CapabilityStatus.ACTIVE
                ):

                    raise ValueError(
                        "Capability is not active"
                    )

                validated_permissions = (
                    self
                    ._validate_permissions(
                        required_permissions=(
                            capability
                            .required_permissions
                        ),
                        provided_permissions=(
                            permissions
                        ),
                    )
                )

                if (
                    not validated_permissions
                ):

                    raise ValueError(
                        "Permission validation failed"
                    )

                validated_runtime = (
                    self
                    ._validate_runtime(
                        capability=(
                            capability
                        ),
                        runtime_type=(
                            runtime_type
                        ),
                        supported_models=(
                            supported_models
                        ),
                        supported_regions=(
                            supported_regions
                        ),
                    )
                )

                if (
                    not validated_runtime
                ):

                    raise ValueError(
                        "Runtime validation failed"
                    )

                registration = (
                    create_agent_registration(
                        agent_id=agent_id,
                        agent_name=(
                            agent_name
                        ),
                        agent_slug=(
                            agent_slug
                        ),
                        capability_id=(
                            capability
                            .capability_id
                        ),
                        organization_id=(
                            organization_id
                        ),
                        project_id=(
                            project_id
                        ),
                        tenant_id=(
                            tenant_id
                        ),
                        execution_mode=(
                            execution_mode
                        ),
                        runtime_type=(
                            runtime_type
                        ),
                        isolation_mode=(
                            isolation_mode
                        ),
                        runtime_version=(
                            runtime_version
                        ),
                        endpoint=endpoint,
                        supported_models=(
                            supported_models
                        ),
                        supported_regions=(
                            supported_regions
                        ),
                        permissions=permissions,
                        environment_variables=(
                            environment_variables
                        ),
                        labels=labels,
                        metadata=metadata,
                    )
                )

                registration.activate()

                self.registrations[
                    registration
                    .registration_id
                ] = registration

                self.successful_registrations += 1

                registration_result = (
                    AgentRegistrationResult(
                        registration_id=(
                            registration
                            .registration_id
                        ),
                        agent_id=agent_id,
                        capability_id=(
                            capability
                            .capability_id
                        ),
                        organization_id=(
                            organization_id
                        ),
                        registration_status=(
                            registration
                            .status
                            .value
                        ),
                        activation_completed=True,
                        validated_permissions=(
                            validated_permissions
                        ),
                        validated_runtime=(
                            validated_runtime
                        ),
                        registered_at=(
                            datetime.now(
                                tz=UTC,
                            )
                        ),
                        metadata={
                            "runtime_type": (
                                runtime_type
                                .value
                            ),
                            "execution_mode": (
                                execution_mode
                                .value
                            ),
                            "isolation_mode": (
                                isolation_mode
                                .value
                            ),
                        },
                    )
                )

                logger.info(
                    "Agent registered successfully",
                    extra={
                        "registration_id": (
                            registration
                            .registration_id
                        ),
                        "agent_id": (
                            agent_id
                        ),
                        "capability_id": (
                            capability
                            .capability_id
                        ),
                    },
                )

                return (
                    registration_result
                )

            except Exception as error:

                self.failed_registrations += 1

                logger.info(
                    "Agent registration failed",
                    extra={
                        "agent_id": (
                            agent_id
                        ),
                        "capability_id": (
                            capability
                            .capability_id
                        ),
                        "error": str(error),
                    },
                )

                raise

    def _validate_permissions(
        self,
        required_permissions: list[
            str
        ],
        provided_permissions: list[
            str
        ],
    ) -> bool:

        required_permission_set = set(
            required_permissions
        )

        provided_permission_set = set(
            provided_permissions
        )

        return (
            required_permission_set
            .issubset(
                provided_permission_set
            )
        )

    def _validate_runtime(
        self,
        capability: Capability,
        runtime_type: AgentRuntimeType,
        supported_models: list[str],
        supported_regions: list[str],
    ) -> bool:

        runtime_valid = bool(
            capability.runtime
        )

        models_valid = all(
            model_name
            in capability
            .supported_models
            for model_name in (
                supported_models
            )
        )

        regions_valid = all(
            region
            in capability
            .supported_regions
            for region in (
                supported_regions
            )
        )

        return (
            runtime_valid
            and models_valid
            and regions_valid
            and runtime_type.value
            in {
                "python",
                "container",
                "serverless",
                "worker",
            }
        )

    async def suspend_registration(
        self,
        registration_id: str,
    ) -> bool:

        async with self.registrar_lock:

            registration = (
                self.registrations.get(
                    registration_id,
                )
            )

            if registration is None:

                logger.info(
                    "Registration suspension skipped",
                    extra={
                        "registration_id": (
                            registration_id
                        ),
                        "reason": (
                            "registration_not_found"
                        ),
                    },
                )

                return False

            registration.suspend()

            logger.info(
                "Agent registration suspended",
                extra={
                    "registration_id": (
                        registration_id
                    ),
                    "agent_id": (
                        registration
                        .agent_id
                    ),
                },
            )

            return True

    async def terminate_registration(
        self,
        registration_id: str,
    ) -> bool:

        async with self.registrar_lock:

            registration = (
                self.registrations.get(
                    registration_id,
                )
            )

            if registration is None:

                logger.info(
                    "Registration termination skipped",
                    extra={
                        "registration_id": (
                            registration_id
                        ),
                        "reason": (
                            "registration_not_found"
                        ),
                    },
                )

                return False

            registration.terminate()

            logger.info(
                "Agent registration terminated",
                extra={
                    "registration_id": (
                        registration_id
                    ),
                    "agent_id": (
                        registration
                        .agent_id
                    ),
                },
            )

            return True

    async def get_registration(
        self,
        registration_id: str,
    ) -> (
        AgentRegistration
        | None
    ):

        async with self.registrar_lock:

            registration = (
                self.registrations.get(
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

    def metrics(
        self,
    ) -> AgentRegistrarMetrics:

        active_agents = 0

        suspended_agents = 0

        failed_agents = 0

        for (
            registration
        ) in (
            self.registrations.values()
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

        return AgentRegistrarMetrics(
            total_registrations=(
                self.total_registrations
            ),
            successful_registrations=(
                self.successful_registrations
            ),
            failed_registrations=(
                self.failed_registrations
            ),
            active_agents=(
                active_agents
            ),
            suspended_agents=(
                suspended_agents
            ),
            failed_agents=(
                failed_agents
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "registrations": {
                registration_id: (
                    registration.snapshot()
                )
                for (
                    registration_id,
                    registration
                ) in (
                    self.registrations.items()
                )
            },
            "metrics": (
                self.metrics()
                .snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_agent_registrar(
) -> AgentRegistrar:

    registrar = AgentRegistrar(
        registrations={},
        registrar_lock=asyncio.Lock(),
    )

    logger.info(
        "Agent registrar created",
        extra={},
    )

    return registrar