from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import uuid4

import structlog


logger = structlog.get_logger(__name__)


class CostAlertSeverity(str, Enum):

    INFO = "info"

    WARNING = "warning"

    CRITICAL = "critical"

    EMERGENCY = "emergency"


class CostAlertStatus(str, Enum):

    PENDING = "pending"

    ACTIVE = "active"

    ACKNOWLEDGED = "acknowledged"

    RESOLVED = "resolved"

    SUPPRESSED = "suppressed"

    FAILED = "failed"


class CostAlertType(str, Enum):

    BUDGET_THRESHOLD = "budget_threshold"

    BUDGET_EXCEEDED = "budget_exceeded"

    TOKEN_SPIKE = "token_spike"

    COST_ANOMALY = "cost_anomaly"

    QUOTA_EXCEEDED = "quota_exceeded"

    MODEL_COST_SURGE = "model_cost_surge"

    TENANT_OVERAGE = "tenant_overage"

    WORKFLOW_COST_BREACH = "workflow_cost_breach"


class AlertScope(str, Enum):

    ORGANIZATION = "organization"

    PROJECT = "project"

    TENANT = "tenant"

    WORKFLOW = "workflow"

    AGENT = "agent"


@dataclass(slots=True)
class AlertMetrics:

    threshold_value: Decimal

    observed_value: Decimal

    variance_percentage: float

    estimated_monthly_projection: Decimal

    breached: bool

    def snapshot(self) -> dict[str, Any]:

        return {
            "threshold_value": str(self.threshold_value),
            "observed_value": str(self.observed_value),
            "variance_percentage": self.variance_percentage,
            "estimated_monthly_projection": str(
                self.estimated_monthly_projection
            ),
            "breached": self.breached,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class CostAlert:

    alert_id: str

    organization_id: str

    project_id: str | None

    tenant_id: str | None

    workflow_id: str | None

    agent_id: str | None

    scope: AlertScope

    alert_type: CostAlertType

    severity: CostAlertSeverity

    status: CostAlertStatus

    title: str

    message: str

    currency: str

    threshold_value: Decimal

    observed_value: Decimal

    estimated_monthly_projection: Decimal

    metadata: dict[str, str]

    tags: dict[str, str]

    created_at: datetime

    updated_at: datetime

    acknowledged_at: datetime | None = None

    resolved_at: datetime | None = None

    suppressed_at: datetime | None = None

    failure_reason: str | None = None

    def activate(self) -> None:

        previous_status = self.status

        self.status = CostAlertStatus.ACTIVE

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Cost alert activated",
            extra={
                "alert_id": self.alert_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "severity": self.severity.value,
                "alert_type": self.alert_type.value,
            },
        )

    def acknowledge(self) -> None:

        previous_status = self.status

        self.status = CostAlertStatus.ACKNOWLEDGED

        self.acknowledged_at = datetime.now(tz=UTC)

        self.updated_at = self.acknowledged_at

        logger.info(
            "Cost alert acknowledged",
            extra={
                "alert_id": self.alert_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "acknowledged_at": self.acknowledged_at.isoformat(),
            },
        )

    def resolve(self) -> None:

        previous_status = self.status

        self.status = CostAlertStatus.RESOLVED

        self.resolved_at = datetime.now(tz=UTC)

        self.updated_at = self.resolved_at

        logger.info(
            "Cost alert resolved",
            extra={
                "alert_id": self.alert_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "resolved_at": self.resolved_at.isoformat(),
            },
        )

    def suppress(self) -> None:

        previous_status = self.status

        self.status = CostAlertStatus.SUPPRESSED

        self.suppressed_at = datetime.now(tz=UTC)

        self.updated_at = self.suppressed_at

        logger.info(
            "Cost alert suppressed",
            extra={
                "alert_id": self.alert_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "suppressed_at": self.suppressed_at.isoformat(),
            },
        )

    def fail(
        self,
        reason: str,
    ) -> None:

        previous_status = self.status

        self.status = CostAlertStatus.FAILED

        self.failure_reason = reason

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Cost alert failed",
            extra={
                "alert_id": self.alert_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "failure_reason": reason,
            },
        )

    def variance_percentage(self) -> float:

        if self.threshold_value == Decimal("0"):

            return 0.0

        variance = (
            (
                self.observed_value
                - self.threshold_value
            )
            / self.threshold_value
        ) * Decimal("100")

        return float(variance)

    def breached(self) -> bool:

        return self.observed_value >= self.threshold_value

    def metrics(self) -> AlertMetrics:

        return AlertMetrics(
            threshold_value=self.threshold_value,
            observed_value=self.observed_value,
            variance_percentage=self.variance_percentage(),
            estimated_monthly_projection=(
                self.estimated_monthly_projection
            ),
            breached=self.breached(),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "alert_id": self.alert_id,
            "organization_id": self.organization_id,
            "project_id": self.project_id,
            "tenant_id": self.tenant_id,
            "workflow_id": self.workflow_id,
            "agent_id": self.agent_id,
            "scope": self.scope.value,
            "alert_type": self.alert_type.value,
            "severity": self.severity.value,
            "status": self.status.value,
            "title": self.title,
            "message": self.message,
            "currency": self.currency,
            "threshold_value": str(self.threshold_value),
            "observed_value": str(self.observed_value),
            "estimated_monthly_projection": str(
                self.estimated_monthly_projection
            ),
            "metadata": self.metadata,
            "tags": self.tags,
            "metrics": self.metrics().snapshot(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "acknowledged_at": (
                self.acknowledged_at.isoformat()
                if self.acknowledged_at is not None
                else None
            ),
            "resolved_at": (
                self.resolved_at.isoformat()
                if self.resolved_at is not None
                else None
            ),
            "suppressed_at": (
                self.suppressed_at.isoformat()
                if self.suppressed_at is not None
                else None
            ),
            "failure_reason": self.failure_reason,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_cost_alert(
    organization_id: str,
    scope: AlertScope,
    alert_type: CostAlertType,
    severity: CostAlertSeverity,
    title: str,
    message: str,
    currency: str,
    threshold_value: Decimal,
    observed_value: Decimal,
    estimated_monthly_projection: Decimal,
    project_id: str | None = None,
    tenant_id: str | None = None,
    workflow_id: str | None = None,
    agent_id: str | None = None,
    metadata: dict[str, str] | None = None,
    tags: dict[str, str] | None = None,
) -> CostAlert:

    current_timestamp = datetime.now(tz=UTC)

    cost_alert = CostAlert(
        alert_id=str(uuid4()),
        organization_id=organization_id,
        project_id=project_id,
        tenant_id=tenant_id,
        workflow_id=workflow_id,
        agent_id=agent_id,
        scope=scope,
        alert_type=alert_type,
        severity=severity,
        status=CostAlertStatus.PENDING,
        title=title,
        message=message,
        currency=currency,
        threshold_value=threshold_value,
        observed_value=observed_value,
        estimated_monthly_projection=(
            estimated_monthly_projection
        ),
        metadata=metadata or {},
        tags=tags or {},
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Cost alert created",
        extra={
            "alert_id": cost_alert.alert_id,
            "organization_id": organization_id,
            "scope": scope.value,
            "alert_type": alert_type.value,
            "severity": severity.value,
            "threshold_value": str(threshold_value),
            "observed_value": str(observed_value),
        },
    )

    return cost_alert