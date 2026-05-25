from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4


class CapabilityType(str, Enum):

    AGENT = "agent"

    WORKFLOW = "workflow"

    TOOL = "tool"

    MODEL = "model"

    INTEGRATION = "integration"

    POLICY = "policy"

    AUTOMATION = "automation"


class CapabilityStatus(str, Enum):

    PENDING = "pending"

    ACTIVE = "active"

    DISABLED = "disabled"

    DEPRECATED = "deprecated"

    ARCHIVED = "archived"

    FAILED = "failed"


class CapabilityScope(str, Enum):

    GLOBAL = "global"

    ORGANIZATION = "organization"

    PROJECT = "project"

    TENANT = "tenant"


class CapabilityVisibility(str, Enum):

    PUBLIC = "public"

    PRIVATE = "private"

    INTERNAL = "internal"

    RESTRICTED = "restricted"


@dataclass(slots=True)
class CapabilityMetrics:

    invocation_count: int

    success_count: int

    failure_count: int

    average_latency_ms: float

    total_runtime_seconds: float

    health_score: float

    last_invoked_at: datetime | None

    def snapshot(self) -> dict[str, Any]:

        return {
            "invocation_count": (
                self.invocation_count
            ),
            "success_count": (
                self.success_count
            ),
            "failure_count": (
                self.failure_count
            ),
            "average_latency_ms": (
                self.average_latency_ms
            ),
            "total_runtime_seconds": (
                self.total_runtime_seconds
            ),
            "health_score": (
                self.health_score
            ),
            "last_invoked_at": (
                self.last_invoked_at.isoformat()
                if (
                    self.last_invoked_at
                    is not None
                )
                else None
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class Capability:

    capability_id: str

    capability_name: str

    capability_slug: str

    capability_type: CapabilityType

    status: CapabilityStatus

    scope: CapabilityScope

    visibility: CapabilityVisibility

    organization_id: str | None

    project_id: str | None

    tenant_id: str | None

    version: str

    description: str

    owner_team: str

    runtime: str

    entrypoint: str

    supported_regions: list[str]

    supported_models: list[str]

    required_permissions: list[str]

    tags: dict[str, str]

    metadata: dict[str, str]

    metrics_data: CapabilityMetrics

    created_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.status = (
            CapabilityStatus.ACTIVE
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def disable(self) -> None:

        self.status = (
            CapabilityStatus.DISABLED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def archive(self) -> None:

        self.status = (
            CapabilityStatus.ARCHIVED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(self) -> None:

        self.status = (
            CapabilityStatus.FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def record_invocation(
        self,
        latency_ms: float,
        successful: bool,
        runtime_seconds: float,
    ) -> None:

        self.metrics_data.invocation_count += 1

        self.metrics_data.total_runtime_seconds += (
            runtime_seconds
        )

        self.metrics_data.average_latency_ms = (
            (
                self.metrics_data
                .average_latency_ms
                * (
                    self.metrics_data
                    .invocation_count
                    - 1
                )
            )
            + latency_ms
        ) / (
            self.metrics_data
            .invocation_count
        )

        if successful:

            self.metrics_data.success_count += 1

        else:

            self.metrics_data.failure_count += 1

        total_invocations = (
            self.metrics_data
            .invocation_count
        )

        if total_invocations > 0:

            self.metrics_data.health_score = (
                self.metrics_data
                .success_count
                / total_invocations
            ) * 100

        self.metrics_data.last_invoked_at = (
            datetime.now(
                tz=UTC,
            )
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def metrics(self) -> CapabilityMetrics:

        return self.metrics_data

    def snapshot(self) -> dict[str, Any]:

        return {
            "capability_id": (
                self.capability_id
            ),
            "capability_name": (
                self.capability_name
            ),
            "capability_slug": (
                self.capability_slug
            ),
            "capability_type": (
                self.capability_type.value
            ),
            "status": self.status.value,
            "scope": self.scope.value,
            "visibility": (
                self.visibility.value
            ),
            "organization_id": (
                self.organization_id
            ),
            "project_id": self.project_id,
            "tenant_id": self.tenant_id,
            "version": self.version,
            "description": (
                self.description
            ),
            "owner_team": (
                self.owner_team
            ),
            "runtime": self.runtime,
            "entrypoint": (
                self.entrypoint
            ),
            "supported_regions": (
                self.supported_regions
            ),
            "supported_models": (
                self.supported_models
            ),
            "required_permissions": (
                self.required_permissions
            ),
            "tags": self.tags,
            "metadata": self.metadata,
            "metrics": (
                self.metrics_data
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


def create_capability(
    capability_name: str,
    capability_slug: str,
    capability_type: CapabilityType,
    scope: CapabilityScope,
    visibility: CapabilityVisibility,
    version: str,
    description: str,
    owner_team: str,
    runtime: str,
    entrypoint: str,
    supported_regions: list[str],
    supported_models: list[str],
    required_permissions: list[str],
    tags: dict[str, str] | None = None,
    metadata: dict[str, str] | None = None,
    organization_id: str | None = None,
    project_id: str | None = None,
    tenant_id: str | None = None,
) -> Capability:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    return Capability(
        capability_id=str(
            uuid4()
        ),
        capability_name=(
            capability_name
        ),
        capability_slug=(
            capability_slug
        ),
        capability_type=(
            capability_type
        ),
        status=CapabilityStatus.PENDING,
        scope=scope,
        visibility=visibility,
        organization_id=(
            organization_id
        ),
        project_id=project_id,
        tenant_id=tenant_id,
        version=version,
        description=description,
        owner_team=owner_team,
        runtime=runtime,
        entrypoint=entrypoint,
        supported_regions=(
            supported_regions
        ),
        supported_models=(
            supported_models
        ),
        required_permissions=(
            required_permissions
        ),
        tags=tags or {},
        metadata=metadata or {},
        metrics_data=CapabilityMetrics(
            invocation_count=0,
            success_count=0,
            failure_count=0,
            average_latency_ms=0.0,
            total_runtime_seconds=0.0,
            health_score=100.0,
            last_invoked_at=None,
        ),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )