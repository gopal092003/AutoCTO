from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import uuid4

import structlog


logger = structlog.get_logger(__name__)


class BudgetStatus(str, Enum):

    ACTIVE = "active"

    WARNING = "warning"

    EXCEEDED = "exceeded"

    SUSPENDED = "suspended"

    ARCHIVED = "archived"


class BudgetScope(str, Enum):

    ORGANIZATION = "organization"

    PROJECT = "project"

    TENANT = "tenant"


class BudgetPeriod(str, Enum):

    DAILY = "daily"

    WEEKLY = "weekly"

    MONTHLY = "monthly"

    QUARTERLY = "quarterly"

    YEARLY = "yearly"


@dataclass(slots=True)
class BudgetThreshold:

    warning_percentage: float

    critical_percentage: float

    suspend_on_exceed: bool

    def snapshot(self) -> dict[str, Any]:

        return {
            "warning_percentage": self.warning_percentage,
            "critical_percentage": self.critical_percentage,
            "suspend_on_exceed": self.suspend_on_exceed,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class BudgetMetrics:

    utilization_percentage: float

    remaining_budget: Decimal

    exceeded: bool

    warning_triggered: bool

    critical_triggered: bool

    def snapshot(self) -> dict[str, Any]:

        return {
            "utilization_percentage": self.utilization_percentage,
            "remaining_budget": str(self.remaining_budget),
            "exceeded": self.exceeded,
            "warning_triggered": self.warning_triggered,
            "critical_triggered": self.critical_triggered,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class Budget:

    budget_id: str

    scope: BudgetScope

    scope_reference_id: str

    name: str

    currency: str

    allocated_budget: Decimal

    consumed_budget: Decimal

    reserved_budget: Decimal

    period: BudgetPeriod

    status: BudgetStatus

    thresholds: BudgetThreshold

    tags: dict[str, str]

    created_at: datetime

    updated_at: datetime

    archived_at: datetime | None = None

    def activate(self) -> None:

        previous_status = self.status

        self.status = BudgetStatus.ACTIVE

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Budget activated",
            extra={
                "budget_id": self.budget_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
            },
        )

    def suspend(self) -> None:

        previous_status = self.status

        self.status = BudgetStatus.SUSPENDED

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Budget suspended",
            extra={
                "budget_id": self.budget_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
            },
        )

    def archive(self) -> None:

        previous_status = self.status

        self.status = BudgetStatus.ARCHIVED

        self.archived_at = datetime.now(tz=UTC)

        self.updated_at = self.archived_at

        logger.info(
            "Budget archived",
            extra={
                "budget_id": self.budget_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "archived_at": self.archived_at.isoformat(),
            },
        )

    def add_consumption(
        self,
        amount: Decimal,
    ) -> None:

        if amount <= Decimal("0"):

            raise ValueError("Budget consumption amount must be positive")

        previous_consumed_budget = self.consumed_budget

        self.consumed_budget += amount

        self.updated_at = datetime.now(tz=UTC)

        metrics = self.metrics()

        if metrics.exceeded:

            self.status = BudgetStatus.EXCEEDED

        elif metrics.warning_triggered:

            self.status = BudgetStatus.WARNING

        else:

            self.status = BudgetStatus.ACTIVE

        if (
            metrics.exceeded
            and self.thresholds.suspend_on_exceed
        ):

            self.status = BudgetStatus.SUSPENDED

        logger.info(
            "Budget consumption recorded",
            extra={
                "budget_id": self.budget_id,
                "amount": str(amount),
                "previous_consumed_budget": str(previous_consumed_budget),
                "current_consumed_budget": str(self.consumed_budget),
                "allocated_budget": str(self.allocated_budget),
                "budget_status": self.status.value,
            },
        )

    def reserve_budget(
        self,
        amount: Decimal,
    ) -> None:

        if amount <= Decimal("0"):

            raise ValueError("Reserved budget amount must be positive")

        previous_reserved_budget = self.reserved_budget

        self.reserved_budget += amount

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Budget reserved",
            extra={
                "budget_id": self.budget_id,
                "reserved_amount": str(amount),
                "previous_reserved_budget": str(previous_reserved_budget),
                "current_reserved_budget": str(self.reserved_budget),
            },
        )

    def release_reserved_budget(
        self,
        amount: Decimal,
    ) -> None:

        if amount <= Decimal("0"):

            raise ValueError("Released reserved budget amount must be positive")

        updated_reserved_budget = self.reserved_budget - amount

        if updated_reserved_budget < Decimal("0"):

            raise ValueError("Reserved budget cannot become negative")

        previous_reserved_budget = self.reserved_budget

        self.reserved_budget = updated_reserved_budget

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Reserved budget released",
            extra={
                "budget_id": self.budget_id,
                "released_amount": str(amount),
                "previous_reserved_budget": str(previous_reserved_budget),
                "current_reserved_budget": str(self.reserved_budget),
            },
        )

    def available_budget(self) -> Decimal:

        return (
            self.allocated_budget
            - self.consumed_budget
            - self.reserved_budget
        )

    def metrics(self) -> BudgetMetrics:

        total_consumed_budget = (
            self.consumed_budget
            + self.reserved_budget
        )

        utilization_percentage = float(
            (
                total_consumed_budget
                / self.allocated_budget
            ) * Decimal("100")
        )

        remaining_budget = (
            self.allocated_budget
            - total_consumed_budget
        )

        warning_triggered = (
            utilization_percentage
            >= self.thresholds.warning_percentage
        )

        critical_triggered = (
            utilization_percentage
            >= self.thresholds.critical_percentage
        )

        exceeded = (
            total_consumed_budget
            > self.allocated_budget
        )

        return BudgetMetrics(
            utilization_percentage=utilization_percentage,
            remaining_budget=remaining_budget,
            exceeded=exceeded,
            warning_triggered=warning_triggered,
            critical_triggered=critical_triggered,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "budget_id": self.budget_id,
            "scope": self.scope.value,
            "scope_reference_id": self.scope_reference_id,
            "name": self.name,
            "currency": self.currency,
            "allocated_budget": str(self.allocated_budget),
            "consumed_budget": str(self.consumed_budget),
            "reserved_budget": str(self.reserved_budget),
            "available_budget": str(self.available_budget()),
            "period": self.period.value,
            "status": self.status.value,
            "thresholds": self.thresholds.snapshot(),
            "metrics": self.metrics().snapshot(),
            "tags": self.tags,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "archived_at": (
                self.archived_at.isoformat()
                if self.archived_at is not None
                else None
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_budget(
    scope: BudgetScope,
    scope_reference_id: str,
    name: str,
    currency: str,
    allocated_budget: Decimal,
    period: BudgetPeriod,
    warning_percentage: float = 75.0,
    critical_percentage: float = 90.0,
    suspend_on_exceed: bool = False,
    tags: dict[str, str] | None = None,
) -> Budget:

    current_timestamp = datetime.now(tz=UTC)

    budget = Budget(
        budget_id=str(uuid4()),
        scope=scope,
        scope_reference_id=scope_reference_id,
        name=name,
        currency=currency,
        allocated_budget=allocated_budget,
        consumed_budget=Decimal("0"),
        reserved_budget=Decimal("0"),
        period=period,
        status=BudgetStatus.ACTIVE,
        thresholds=BudgetThreshold(
            warning_percentage=warning_percentage,
            critical_percentage=critical_percentage,
            suspend_on_exceed=suspend_on_exceed,
        ),
        tags=tags or {},
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Budget created",
        extra={
            "budget_id": budget.budget_id,
            "scope": budget.scope.value,
            "scope_reference_id": budget.scope_reference_id,
            "allocated_budget": str(budget.allocated_budget),
            "period": budget.period.value,
        },
    )

    return budget