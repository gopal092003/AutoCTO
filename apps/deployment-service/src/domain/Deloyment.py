from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

=====================================================
# DEPLOYMENT STATUS
=====================================================


class DeploymentStatus(
    str,
    Enum,
):
    PENDING = "pending"

    VALIDATING = "validating"

    APPROVED = "approved"

    SCHEDULED = "scheduled"

    DEPLOYING = "deploying"

    CANARY = "canary"

    RUNNING = "running"

    ROLLING_BACK = "rolling_back"

    FAILED = "failed"

    CANCELLED = "cancelled"

    COMPLETED = "completed"


=====================================================
# DEPLOYMENT STRATEGY
=====================================================


class DeploymentStrategy(
    str,
    Enum,
):
    ROLLING = "rolling"

    BLUE_GREEN = "blue_green"

    CANARY = "canary"

    RECREATE = "recreate"

    SHADOW = "shadow"


=====================================================
# DEPLOYMENT TARGET
=====================================================


class DeploymentTarget(
    str,
    Enum,
):
    KUBERNETES = "kubernetes"

    DOCKER = "docker"

    SANDBOX_RUNTIME = (
        "sandbox_runtime"
    )

    VM_CLUSTER = "vm_cluster"


=====================================================
# DEPLOYMENT DOMAIN MODEL
=====================================================


@dataclass(slots=True)
class Deployment:
    deployment_id: str

    deployment_name: str

    deployment_version: str

    tenant_id: str

    project_id: str

    target: DeploymentTarget

    strategy: DeploymentStrategy

    environment: str

    artifact_uri: str

    initiated_by: str

    status: DeploymentStatus

    configuration: dict[str, Any]

    metadata: dict[str, Any]

    created_at: datetime

    updated_at: datetime

    scheduled_at: datetime | None = None

    started_at: datetime | None = None

    completed_at: datetime | None = None

    rollback_version: str | None = None

    failure_reason: str | None = None

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment_id
            ),
            "deployment_name": (
                self.deployment_name
            ),
            "deployment_version": (
                self.deployment_version
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "target": (
                self.target.value
            ),
            "strategy": (
                self.strategy.value
            ),
            "environment": (
                self.environment
            ),
            "artifact_uri": (
                self.artifact_uri
            ),
            "initiated_by": (
                self.initiated_by
            ),
            "status": (
                self.status.value
            ),
            "configuration": (
                self.configuration
            ),
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "scheduled_at": (
                self.scheduled_at.isoformat()
                if self.scheduled_at
                else None
            ),
            "started_at": (
                self.started_at.isoformat()
                if self.started_at
                else None
            ),
            "completed_at": (
                self.completed_at.isoformat()
                if self.completed_at
                else None
            ),
            "rollback_version": (
                self.rollback_version
            ),
            "failure_reason": (
                self.failure_reason
            ),
        }

    =================================================
    # SNAPSHOT
    =================================================

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment_id
            ),
            "deployment_name": (
                self.deployment_name
            ),
            "deployment_version": (
                self.deployment_version
            ),
            "environment": (
                self.environment
            ),
            "target": (
                self.target.value
            ),
            "strategy": (
                self.strategy.value
            ),
            "status": (
                self.status.value
            ),
        }

    =================================================
    # STATE TRANSITIONS
    =================================================

    def mark_validating(
        self,
    ) -> None:
        self.status = (
            DeploymentStatus.VALIDATING
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_approved(
        self,
    ) -> None:
        self.status = (
            DeploymentStatus.APPROVED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_scheduled(
        self,
        scheduled_at: datetime,
    ) -> None:
        self.status = (
            DeploymentStatus.SCHEDULED
        )

        self.scheduled_at = (
            scheduled_at
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_deploying(
        self,
    ) -> None:
        self.status = (
            DeploymentStatus.DEPLOYING
        )

        self.started_at = (
            datetime.now(
                UTC,
            )
        )

        self.updated_at = (
            self.started_at
        )

    def mark_canary(
        self,
    ) -> None:
        self.status = (
            DeploymentStatus.CANARY
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_running(
        self,
    ) -> None:
        self.status = (
            DeploymentStatus.RUNNING
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_completed(
        self,
    ) -> None:
        now = datetime.now(
            UTC,
        )

        self.status = (
            DeploymentStatus.COMPLETED
        )

        self.completed_at = now

        self.updated_at = now

    def mark_failed(
        self,
        reason: str,
    ) -> None:
        self.status = (
            DeploymentStatus.FAILED
        )

        self.failure_reason = (
            reason
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_rollback(
        self,
        rollback_version: str,
    ) -> None:
        self.status = (
            DeploymentStatus.ROLLING_BACK
        )

        self.rollback_version = (
            rollback_version
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def cancel(
        self,
    ) -> None:
        self.status = (
            DeploymentStatus.CANCELLED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    =================================================
    # VALIDATION
    =================================================

    def is_terminal(
        self,
    ) -> bool:
        return self.status in {
            DeploymentStatus.COMPLETED,
            DeploymentStatus.FAILED,
            DeploymentStatus.CANCELLED,
        }

    def requires_rollback(
        self,
    ) -> bool:
        return self.status in {
            DeploymentStatus.FAILED,
            DeploymentStatus.ROLLING_BACK,
        }

    def is_active(
        self,
    ) -> bool:
        return self.status in {
            DeploymentStatus.DEPLOYING,
            DeploymentStatus.CANARY,
            DeploymentStatus.RUNNING,
        }


=====================================================
# FACTORY
=====================================================


def create_deployment(
    deployment_name: str,
    deployment_version: str,
    tenant_id: str,
    project_id: str,
    target: DeploymentTarget,
    strategy: DeploymentStrategy,
    environment: str,
    artifact_uri: str,
    initiated_by: str,
    configuration: (
        dict[str, Any] | None
    ) = None,
    metadata: (
        dict[str, Any] | None
    ) = None,
) -> Deployment:
    now = datetime.now(
        UTC,
    )

    return Deployment(
        deployment_id=str(
            uuid.uuid4(),
        ),
        deployment_name=(
            deployment_name
        ),
        deployment_version=(
            deployment_version
        ),
        tenant_id=tenant_id,
        project_id=project_id,
        target=target,
        strategy=strategy,
        environment=environment,
        artifact_uri=artifact_uri,
        initiated_by=initiated_by,
        status=(
            DeploymentStatus.PENDING
        ),
        configuration=(
            configuration or {}
        ),
        metadata=(
            metadata or {}
        ),
        created_at=now,
        updated_at=now,
    )