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
# RESULT STATUS
=====================================================


class DeploymentExecutionStatus(
    str,
    Enum,
):
    SUCCESS = "success"

    PARTIAL_SUCCESS = (
        "partial_success"
    )

    FAILED = "failed"

    ROLLED_BACK = (
        "rolled_back"
    )

    CANCELLED = "cancelled"

    TIMEOUT = "timeout"


=====================================================
# HEALTH STATUS
=====================================================


class DeploymentHealthStatus(
    str,
    Enum,
):
    HEALTHY = "healthy"

    DEGRADED = "degraded"

    UNHEALTHY = "unhealthy"

    UNKNOWN = "unknown"


=====================================================
# DEPLOYMENT METRIC
=====================================================


@dataclass(slots=True)
class DeploymentMetric:
    metric_name: str

    metric_value: float

    unit: str

    threshold: float | None = None

    metadata: dict[str, Any] | None = None

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "metric_name": (
                self.metric_name
            ),
            "metric_value": (
                self.metric_value
            ),
            "unit": (
                self.unit
            ),
            "threshold": (
                self.threshold
            ),
            "metadata": (
                self.metadata
                or {}
            ),
        }


=====================================================
# DEPLOYMENT ERROR
=====================================================


@dataclass(slots=True)
class DeploymentError:
    error_code: str

    message: str

    step_id: str | None = None

    recoverable: bool = False

    metadata: dict[str, Any] | None = None

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "error_code": (
                self.error_code
            ),
            "message": (
                self.message
            ),
            "step_id": (
                self.step_id
            ),
            "recoverable": (
                self.recoverable
            ),
            "metadata": (
                self.metadata
                or {}
            ),
        }


=====================================================
# DEPLOYMENT RESULT
=====================================================


@dataclass(slots=True)
class DeploymentResult:
    result_id: str

    deployment_id: str

    plan_id: str

    tenant_id: str

    project_id: str

    execution_status: (
        DeploymentExecutionStatus
    )

    health_status: (
        DeploymentHealthStatus
    )

    deployed_version: str

    environment: str

    target: str

    strategy: str

    execution_duration_seconds: float

    metrics: list[
        DeploymentMetric
    ]

    errors: list[
        DeploymentError
    ]

    warnings: list[str]

    metadata: dict[str, Any]

    created_at: datetime

    completed_at: datetime

    rollback_triggered: bool = False

    rollback_version: str | None = None

    deployment_endpoint: (
        str | None
    ) = None

    execution_trace_id: (
        str | None
    ) = None

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "result_id": (
                self.result_id
            ),
            "deployment_id": (
                self.deployment_id
            ),
            "plan_id": (
                self.plan_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "execution_status": (
                self.execution_status.value
            ),
            "health_status": (
                self.health_status.value
            ),
            "deployed_version": (
                self.deployed_version
            ),
            "environment": (
                self.environment
            ),
            "target": (
                self.target
            ),
            "strategy": (
                self.strategy
            ),
            "execution_duration_seconds": (
                self.execution_duration_seconds
            ),
            "metrics": [
                metric.serialize()
                for metric in (
                    self.metrics
                )
            ],
            "errors": [
                error.serialize()
                for error in (
                    self.errors
                )
            ],
            "warnings": (
                self.warnings
            ),
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
            "rollback_triggered": (
                self.rollback_triggered
            ),
            "rollback_version": (
                self.rollback_version
            ),
            "deployment_endpoint": (
                self.deployment_endpoint
            ),
            "execution_trace_id": (
                self.execution_trace_id
            ),
        }

    =================================================
    # SNAPSHOT
    =================================================

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "result_id": (
                self.result_id
            ),
            "deployment_id": (
                self.deployment_id
            ),
            "execution_status": (
                self.execution_status.value
            ),
            "health_status": (
                self.health_status.value
            ),
            "execution_duration_seconds": (
                self.execution_duration_seconds
            ),
            "rollback_triggered": (
                self.rollback_triggered
            ),
        }

    =================================================
    # VALIDATION
    =================================================

    def is_successful(
        self,
    ) -> bool:
        return (
            self.execution_status
            == DeploymentExecutionStatus.SUCCESS
        )

    def is_failed(
        self,
    ) -> bool:
        return self.execution_status in {
            DeploymentExecutionStatus.FAILED,
            DeploymentExecutionStatus.TIMEOUT,
        }

    def is_healthy(
        self,
    ) -> bool:
        return (
            self.health_status
            == DeploymentHealthStatus.HEALTHY
        )

    def requires_attention(
        self,
    ) -> bool:
        return (
            self.rollback_triggered
            or self.is_failed()
            or (
                self.health_status
                == DeploymentHealthStatus.DEGRADED
            )
        )

    def has_errors(
        self,
    ) -> bool:
        return len(
            self.errors,
        ) > 0

    def has_warnings(
        self,
    ) -> bool:
        return len(
            self.warnings,
        ) > 0

    =================================================
    # METRIC OPERATIONS
    =================================================

    def metric_by_name(
        self,
        metric_name: str,
    ) -> (
        DeploymentMetric
        | None
    ):
        for metric in self.metrics:
            if (
                metric.metric_name
                == metric_name
            ):
                return metric

        return None

    def add_metric(
        self,
        metric: DeploymentMetric,
    ) -> None:
        self.metrics.append(
            metric,
        )

    =================================================
    # ERROR OPERATIONS
    =================================================

    def add_error(
        self,
        error: DeploymentError,
    ) -> None:
        self.errors.append(
            error,
        )

    def add_warning(
        self,
        warning: str,
    ) -> None:
        self.warnings.append(
            warning,
        )


=====================================================
# FACTORIES
=====================================================


def create_deployment_metric(
    metric_name: str,
    metric_value: float,
    unit: str,
    threshold: (
        float | None
    ) = None,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
) -> DeploymentMetric:
    return DeploymentMetric(
        metric_name=metric_name,
        metric_value=metric_value,
        unit=unit,
        threshold=threshold,
        metadata=(
            metadata or {}
        ),
    )


def create_deployment_error(
    error_code: str,
    message: str,
    step_id: (
        str | None
    ) = None,
    recoverable: bool = False,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
) -> DeploymentError:
    return DeploymentError(
        error_code=error_code,
        message=message,
        step_id=step_id,
        recoverable=recoverable,
        metadata=(
            metadata or {}
        ),
    )


def create_deployment_result(
    deployment_id: str,
    plan_id: str,
    tenant_id: str,
    project_id: str,
    execution_status: (
        DeploymentExecutionStatus
    ),
    health_status: (
        DeploymentHealthStatus
    ),
    deployed_version: str,
    environment: str,
    target: str,
    strategy: str,
    execution_duration_seconds: float,
    metrics: (
        list[DeploymentMetric]
        | None
    ) = None,
    errors: (
        list[DeploymentError]
        | None
    ) = None,
    warnings: (
        list[str]
        | None
    ) = None,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
    rollback_triggered: bool = False,
    rollback_version: (
        str | None
    ) = None,
    deployment_endpoint: (
        str | None
    ) = None,
    execution_trace_id: (
        str | None
    ) = None,
) -> DeploymentResult:
    now = datetime.now(
        UTC,
    )

    return DeploymentResult(
        result_id=str(
            uuid.uuid4(),
        ),
        deployment_id=deployment_id,
        plan_id=plan_id,
        tenant_id=tenant_id,
        project_id=project_id,
        execution_status=(
            execution_status
        ),
        health_status=(
            health_status
        ),
        deployed_version=(
            deployed_version
        ),
        environment=environment,
        target=target,
        strategy=strategy,
        execution_duration_seconds=(
            execution_duration_seconds
        ),
        metrics=metrics or [],
        errors=errors or [],
        warnings=warnings or [],
        metadata=(
            metadata or {}
        ),
        created_at=now,
        completed_at=now,
        rollback_triggered=(
            rollback_triggered
        ),
        rollback_version=(
            rollback_version
        ),
        deployment_endpoint=(
            deployment_endpoint
        ),
        execution_trace_id=(
            execution_trace_id
        ),
    )