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
# PLAN STATUS
=====================================================


class DeploymentPlanStatus(
    str,
    Enum,
):
    DRAFT = "draft"

    VALIDATING = "validating"

    APPROVED = "approved"

    REJECTED = "rejected"

    SCHEDULED = "scheduled"

    EXECUTING = "executing"

    COMPLETED = "completed"

    FAILED = "failed"

    CANCELLED = "cancelled"


=====================================================
# PLAN STEP TYPE
=====================================================


class DeploymentStepType(
    str,
    Enum,
):
    VALIDATION = "validation"

    POLICY_CHECK = "policy_check"

    SECURITY_SCAN = "security_scan"

    INFRA_PROVISION = (
        "infra_provision"
    )

    DEPLOYMENT = "deployment"

    TRAFFIC_SHIFT = (
        "traffic_shift"
    )

    HEALTHCHECK = "healthcheck"

    CANARY_ANALYSIS = (
        "canary_analysis"
    )

    ROLLBACK = "rollback"

    CLEANUP = "cleanup"


=====================================================
# STEP STATUS
=====================================================


class DeploymentStepStatus(
    str,
    Enum,
):
    PENDING = "pending"

    RUNNING = "running"

    SUCCEEDED = "succeeded"

    FAILED = "failed"

    SKIPPED = "skipped"

    CANCELLED = "cancelled"


=====================================================
# DEPLOYMENT STEP
=====================================================


@dataclass(slots=True)
class DeploymentStep:
    step_id: str

    step_name: str

    step_type: DeploymentStepType

    status: DeploymentStepStatus

    order_index: int

    configuration: dict[str, Any]

    metadata: dict[str, Any]

    started_at: datetime | None = None

    completed_at: datetime | None = None

    failure_reason: str | None = None

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "step_id": (
                self.step_id
            ),
            "step_name": (
                self.step_name
            ),
            "step_type": (
                self.step_type.value
            ),
            "status": (
                self.status.value
            ),
            "order_index": (
                self.order_index
            ),
            "configuration": (
                self.configuration
            ),
            "metadata": (
                self.metadata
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
            "failure_reason": (
                self.failure_reason
            ),
        }

    =================================================
    # STATE TRANSITIONS
    =================================================

    def mark_running(
        self,
    ) -> None:
        self.status = (
            DeploymentStepStatus.RUNNING
        )

        self.started_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_succeeded(
        self,
    ) -> None:
        self.status = (
            DeploymentStepStatus.SUCCEEDED
        )

        self.completed_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_failed(
        self,
        reason: str,
    ) -> None:
        self.status = (
            DeploymentStepStatus.FAILED
        )

        self.failure_reason = (
            reason
        )

        self.completed_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_skipped(
        self,
    ) -> None:
        self.status = (
            DeploymentStepStatus.SKIPPED
        )

        self.completed_at = (
            datetime.now(
                UTC,
            )
        )

    def cancel(
        self,
    ) -> None:
        self.status = (
            DeploymentStepStatus.CANCELLED
        )

        self.completed_at = (
            datetime.now(
                UTC,
            )
        )


=====================================================
# DEPLOYMENT PLAN
=====================================================


@dataclass(slots=True)
class DeploymentPlan:
    plan_id: str

    deployment_id: str

    tenant_id: str

    project_id: str

    environment: str

    status: DeploymentPlanStatus

    strategy: str

    created_by: str

    steps: list[DeploymentStep]

    metadata: dict[str, Any]

    created_at: datetime

    updated_at: datetime

    approved_at: datetime | None = None

    started_at: datetime | None = None

    completed_at: datetime | None = None

    failure_reason: str | None = None

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "plan_id": (
                self.plan_id
            ),
            "deployment_id": (
                self.deployment_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "environment": (
                self.environment
            ),
            "status": (
                self.status.value
            ),
            "strategy": (
                self.strategy
            ),
            "created_by": (
                self.created_by
            ),
            "steps": [
                step.serialize()
                for step in (
                    self.steps
                )
            ],
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "approved_at": (
                self.approved_at.isoformat()
                if self.approved_at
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
            "plan_id": (
                self.plan_id
            ),
            "deployment_id": (
                self.deployment_id
            ),
            "status": (
                self.status.value
            ),
            "strategy": (
                self.strategy
            ),
            "step_count": len(
                self.steps,
            ),
        }

    =================================================
    # STATE TRANSITIONS
    =================================================

    def mark_validating(
        self,
    ) -> None:
        self.status = (
            DeploymentPlanStatus.VALIDATING
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_approved(
        self,
    ) -> None:
        now = datetime.now(
            UTC,
        )

        self.status = (
            DeploymentPlanStatus.APPROVED
        )

        self.approved_at = now

        self.updated_at = now

    def mark_rejected(
        self,
        reason: str,
    ) -> None:
        self.status = (
            DeploymentPlanStatus.REJECTED
        )

        self.failure_reason = (
            reason
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_scheduled(
        self,
    ) -> None:
        self.status = (
            DeploymentPlanStatus.SCHEDULED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def mark_executing(
        self,
    ) -> None:
        now = datetime.now(
            UTC,
        )

        self.status = (
            DeploymentPlanStatus.EXECUTING
        )

        self.started_at = now

        self.updated_at = now

    def mark_completed(
        self,
    ) -> None:
        now = datetime.now(
            UTC,
        )

        self.status = (
            DeploymentPlanStatus.COMPLETED
        )

        self.completed_at = now

        self.updated_at = now

    def mark_failed(
        self,
        reason: str,
    ) -> None:
        self.status = (
            DeploymentPlanStatus.FAILED
        )

        self.failure_reason = (
            reason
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
            DeploymentPlanStatus.CANCELLED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    =================================================
    # STEP OPERATIONS
    =================================================

    def add_step(
        self,
        step: DeploymentStep,
    ) -> None:
        self.steps.append(
            step,
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def get_step(
        self,
        step_id: str,
    ) -> DeploymentStep | None:
        for step in self.steps:
            if (
                step.step_id
                == step_id
            ):
                return step

        return None

    def next_pending_step(
        self,
    ) -> DeploymentStep | None:
        ordered_steps = sorted(
            self.steps,
            key=lambda step: (
                step.order_index
            ),
        )

        for step in ordered_steps:
            if (
                step.status
                == DeploymentStepStatus.PENDING
            ):
                return step

        return None

    def has_failed_steps(
        self,
    ) -> bool:
        return any(
            step.status
            == DeploymentStepStatus.FAILED
            for step in (
                self.steps
            )
        )

    def completed_steps(
        self,
    ) -> int:
        return len(
            [
                step
                for step in (
                    self.steps
                )
                if (
                    step.status
                    == DeploymentStepStatus.SUCCEEDED
                )
            ]
        )

    def progress_percentage(
        self,
    ) -> float:
        if not self.steps:
            return 0.0

        completed = (
            self.completed_steps()
        )

        return round(
            (
                completed
                / len(self.steps)
            )
            * 100,
            2,
        )


=====================================================
# FACTORIES
=====================================================


def create_deployment_step(
    step_name: str,
    step_type: DeploymentStepType,
    order_index: int,
    configuration: (
        dict[str, Any] | None
    ) = None,
    metadata: (
        dict[str, Any] | None
    ) = None,
) -> DeploymentStep:
    return DeploymentStep(
        step_id=str(
            uuid.uuid4(),
        ),
        step_name=step_name,
        step_type=step_type,
        status=(
            DeploymentStepStatus.PENDING
        ),
        order_index=order_index,
        configuration=(
            configuration or {}
        ),
        metadata=(
            metadata or {}
        ),
    )


def create_deployment_plan(
    deployment_id: str,
    tenant_id: str,
    project_id: str,
    environment: str,
    strategy: str,
    created_by: str,
    steps: (
        list[DeploymentStep]
        | None
    ) = None,
    metadata: (
        dict[str, Any] | None
    ) = None,
) -> DeploymentPlan:
    now = datetime.now(
        UTC,
    )

    return DeploymentPlan(
        plan_id=str(
            uuid.uuid4(),
        ),
        deployment_id=deployment_id,
        tenant_id=tenant_id,
        project_id=project_id,
        environment=environment,
        status=(
            DeploymentPlanStatus.DRAFT
        ),
        strategy=strategy,
        created_by=created_by,
        steps=steps or [],
        metadata=(
            metadata or {}
        ),
        created_at=now,
        updated_at=now,
    )