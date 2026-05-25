from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4


class AgentRegistrationStatus(str, Enum):

    PENDING = "pending"

    REGISTERED = "registered"

    ACTIVE = "active"

    DEGRADED = "degraded"

    SUSPENDED = "suspended"

    TERMINATED = "terminated"

    FAILED = "failed"


class AgentExecutionMode(str, Enum):

    AUTONOMOUS = "autonomous"

    SUPERVISED = "supervised"

    MANUAL = "manual"

    SANDBOXED = "sandboxed"


class AgentRuntimeType(str, Enum):

    PYTHON = "python"

    CONTAINER = "container"

    SERVERLESS = "serverless"

    WORKER = "worker"


class AgentIsolationMode(str, Enum):

    SHARED = "shared"

    NAMESPACE = "namespace"

    SANDBOX = "sandbox"

    DEDICATED = "dedicated"


@dataclass(slots=True)
class AgentRuntimeMetrics:

    total_executions: int

    successful_executions: int

    failed_executions: int

    average_execution_time_ms: float

    average_memory_usage_mb: float

    average_cpu_usage_percentage: float

    health_score: float

    last_execution_at: datetime | None

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_executions": (
                self.total_executions
            ),
            "successful_executions": (
                self.successful_executions
            ),
            "failed_executions": (
                self.failed_executions
            ),
            "average_execution_time_ms": (
                self.average_execution_time_ms
            ),
            "average_memory_usage_mb": (
                self.average_memory_usage_mb
            ),
            "average_cpu_usage_percentage": (
                self.average_cpu_usage_percentage
            ),
            "health_score": (
                self.health_score
            ),
            "last_execution_at": (
                self.last_execution_at
                .isoformat()
                if (
                    self.last_execution_at
                    is not None
                )
                else None
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class AgentRegistration:

    registration_id: str

    agent_id: str

    agent_name: str

    agent_slug: str

    capability_id: str

    organization_id: str

    project_id: str

    tenant_id: str

    status: AgentRegistrationStatus

    execution_mode: AgentExecutionMode

    runtime_type: AgentRuntimeType

    isolation_mode: AgentIsolationMode

    runtime_version: str

    endpoint: str

    supported_models: list[str]

    supported_regions: list[str]

    permissions: list[str]

    environment_variables: dict[str, str]

    labels: dict[str, str]

    metadata: dict[str, str]

    runtime_metrics: AgentRuntimeMetrics

    created_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.status = (
            AgentRegistrationStatus
            .ACTIVE
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def suspend(self) -> None:

        self.status = (
            AgentRegistrationStatus
            .SUSPENDED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def terminate(self) -> None:

        self.status = (
            AgentRegistrationStatus
            .TERMINATED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(self) -> None:

        self.status = (
            AgentRegistrationStatus
            .FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def degrade(self) -> None:

        self.status = (
            AgentRegistrationStatus
            .DEGRADED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def record_execution(
        self,
        execution_time_ms: float,
        memory_usage_mb: float,
        cpu_usage_percentage: float,
        successful: bool,
    ) -> None:

        self.runtime_metrics.total_executions += 1

        execution_count = (
            self.runtime_metrics
            .total_executions
        )

        self.runtime_metrics.average_execution_time_ms = (
            (
                self.runtime_metrics
                .average_execution_time_ms
                * (
                    execution_count
                    - 1
                )
            )
            + execution_time_ms
        ) / execution_count

        self.runtime_metrics.average_memory_usage_mb = (
            (
                self.runtime_metrics
                .average_memory_usage_mb
                * (
                    execution_count
                    - 1
                )
            )
            + memory_usage_mb
        ) / execution_count

        self.runtime_metrics.average_cpu_usage_percentage = (
            (
                self.runtime_metrics
                .average_cpu_usage_percentage
                * (
                    execution_count
                    - 1
                )
            )
            + cpu_usage_percentage
        ) / execution_count

        if successful:

            self.runtime_metrics.successful_executions += 1

        else:

            self.runtime_metrics.failed_executions += 1

        success_rate = (
            self.runtime_metrics
            .successful_executions
            / execution_count
        )

        self.runtime_metrics.health_score = (
            success_rate * 100
        )

        self.runtime_metrics.last_execution_at = (
            datetime.now(
                tz=UTC,
            )
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def metrics(
        self,
    ) -> AgentRuntimeMetrics:

        return self.runtime_metrics

    def snapshot(self) -> dict[str, Any]:

        return {
            "registration_id": (
                self.registration_id
            ),
            "agent_id": self.agent_id,
            "agent_name": (
                self.agent_name
            ),
            "agent_slug": (
                self.agent_slug
            ),
            "capability_id": (
                self.capability_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "project_id": (
                self.project_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "status": self.status.value,
            "execution_mode": (
                self.execution_mode
                .value
            ),
            "runtime_type": (
                self.runtime_type
                .value
            ),
            "isolation_mode": (
                self.isolation_mode
                .value
            ),
            "runtime_version": (
                self.runtime_version
            ),
            "endpoint": self.endpoint,
            "supported_models": (
                self.supported_models
            ),
            "supported_regions": (
                self.supported_regions
            ),
            "permissions": (
                self.permissions
            ),
            "environment_variables": (
                self.environment_variables
            ),
            "labels": self.labels,
            "metadata": self.metadata,
            "runtime_metrics": (
                self.runtime_metrics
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


def create_agent_registration(
    agent_id: str,
    agent_name: str,
    agent_slug: str,
    capability_id: str,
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
    labels: dict[str, str] | None = None,
    metadata: dict[str, str] | None = None,
) -> AgentRegistration:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    return AgentRegistration(
        registration_id=str(
            uuid4()
        ),
        agent_id=agent_id,
        agent_name=agent_name,
        agent_slug=agent_slug,
        capability_id=capability_id,
        organization_id=(
            organization_id
        ),
        project_id=project_id,
        tenant_id=tenant_id,
        status=(
            AgentRegistrationStatus
            .PENDING
        ),
        execution_mode=(
            execution_mode
        ),
        runtime_type=runtime_type,
        isolation_mode=(
            isolation_mode
        ),
        runtime_version=runtime_version,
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
            or {}
        ),
        labels=labels or {},
        metadata=metadata or {},
        runtime_metrics=(
            AgentRuntimeMetrics(
                total_executions=0,
                successful_executions=0,
                failed_executions=0,
                average_execution_time_ms=0.0,
                average_memory_usage_mb=0.0,
                average_cpu_usage_percentage=0.0,
                health_score=100.0,
                last_execution_at=None,
            )
        ),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )