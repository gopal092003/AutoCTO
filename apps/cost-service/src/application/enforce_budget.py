from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from typing import Any

import structlog

from src.domain.Budget import Budget
from src.domain.Budget import BudgetMetrics
from src.domain.Budget import BudgetStatus


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class BudgetEnforcementResult:

    budget_id: str

    organization_scope_id: str

    previous_status: BudgetStatus

    current_status: BudgetStatus

    utilization_percentage: float

    remaining_budget: Decimal

    exceeded_budget: bool

    enforcement_triggered: bool

    suspension_applied: bool

    evaluated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "budget_id": self.budget_id,
            "organization_scope_id": (
                self.organization_scope_id
            ),
            "previous_status": (
                self.previous_status.value
            ),
            "current_status": (
                self.current_status.value
            ),
            "utilization_percentage": (
                self.utilization_percentage
            ),
            "remaining_budget": str(
                self.remaining_budget
            ),
            "exceeded_budget": (
                self.exceeded_budget
            ),
            "enforcement_triggered": (
                self.enforcement_triggered
            ),
            "suspension_applied": (
                self.suspension_applied
            ),
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class BudgetEnforcer:

    enforcement_lock: asyncio.Lock

    evaluation_count: int = 0

    suspended_budget_count: int = 0

    exceeded_budget_count: int = 0

    warning_budget_count: int = 0

    async def enforce_budget(
        self,
        budget: Budget,
    ) -> BudgetEnforcementResult:

        async with self.enforcement_lock:

            logger.info(
                "Starting budget enforcement evaluation",
                extra={
                    "budget_id": budget.budget_id,
                    "scope": budget.scope.value,
                    "scope_reference_id": (
                        budget.scope_reference_id
                    ),
                    "current_status": (
                        budget.status.value
                    ),
                },
            )

            self.evaluation_count += 1

            previous_status = budget.status

            budget_metrics = budget.metrics()

            enforcement_triggered = False

            suspension_applied = False

            if budget_metrics.exceeded:

                self.exceeded_budget_count += 1

                enforcement_triggered = True

                if budget.thresholds.suspend_on_exceed:

                    budget.suspend()

                    suspension_applied = True

                    self.suspended_budget_count += 1

                else:

                    budget.status = BudgetStatus.EXCEEDED

                    budget.updated_at = (
                        datetime.now(tz=UTC)
                    )

            elif budget_metrics.critical_triggered:

                enforcement_triggered = True

                budget.status = BudgetStatus.WARNING

                budget.updated_at = (
                    datetime.now(tz=UTC)
                )

                self.warning_budget_count += 1

            elif budget_metrics.warning_triggered:

                enforcement_triggered = True

                budget.status = BudgetStatus.WARNING

                budget.updated_at = (
                    datetime.now(tz=UTC)
                )

                self.warning_budget_count += 1

            else:

                budget.activate()

            enforcement_result = (
                self._build_enforcement_result(
                    budget=budget,
                    previous_status=previous_status,
                    budget_metrics=budget_metrics,
                    enforcement_triggered=(
                        enforcement_triggered
                    ),
                    suspension_applied=(
                        suspension_applied
                    ),
                )
            )

            logger.info(
                "Budget enforcement evaluation completed",
                extra={
                    "budget_id": budget.budget_id,
                    "previous_status": (
                        previous_status.value
                    ),
                    "current_status": (
                        budget.status.value
                    ),
                    "utilization_percentage": (
                        budget_metrics.utilization_percentage
                    ),
                    "remaining_budget": str(
                        budget_metrics.remaining_budget
                    ),
                    "enforcement_triggered": (
                        enforcement_triggered
                    ),
                    "suspension_applied": (
                        suspension_applied
                    ),
                },
            )

            return enforcement_result

    def _build_enforcement_result(
        self,
        budget: Budget,
        previous_status: BudgetStatus,
        budget_metrics: BudgetMetrics,
        enforcement_triggered: bool,
        suspension_applied: bool,
    ) -> BudgetEnforcementResult:

        return BudgetEnforcementResult(
            budget_id=budget.budget_id,
            organization_scope_id=(
                budget.scope_reference_id
            ),
            previous_status=previous_status,
            current_status=budget.status,
            utilization_percentage=(
                budget_metrics.utilization_percentage
            ),
            remaining_budget=(
                budget_metrics.remaining_budget
            ),
            exceeded_budget=(
                budget_metrics.exceeded
            ),
            enforcement_triggered=(
                enforcement_triggered
            ),
            suspension_applied=(
                suspension_applied
            ),
            evaluated_at=datetime.now(tz=UTC),
            metadata={
                "scope": budget.scope.value,
                "period": budget.period.value,
            },
        )

    def metrics(self) -> dict[str, Any]:

        return {
            "evaluation_count": self.evaluation_count,
            "suspended_budget_count": (
                self.suspended_budget_count
            ),
            "exceeded_budget_count": (
                self.exceeded_budget_count
            ),
            "warning_budget_count": (
                self.warning_budget_count
            ),
        }

    def snapshot(self) -> dict[str, Any]:

        return {
            "evaluation_count": self.evaluation_count,
            "suspended_budget_count": (
                self.suspended_budget_count
            ),
            "exceeded_budget_count": (
                self.exceeded_budget_count
            ),
            "warning_budget_count": (
                self.warning_budget_count
            ),
            "metrics": self.metrics(),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_budget_enforcer() -> BudgetEnforcer:

    budget_enforcer = BudgetEnforcer(
        enforcement_lock=asyncio.Lock(),
    )

    logger.info(
        "Budget enforcer created",
        extra={
            "evaluation_count": (
                budget_enforcer.evaluation_count
            ),
            "suspended_budget_count": (
                budget_enforcer.suspended_budget_count
            ),
        },
    )

    return budget_enforcer