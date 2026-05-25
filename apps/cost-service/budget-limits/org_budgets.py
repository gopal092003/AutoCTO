from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import structlog
import yaml

from src.domain.Budget import Budget
from src.domain.Budget import BudgetPeriod
from src.domain.Budget import BudgetScope
from src.domain.Budget import create_budget


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class OrganizationBudgetPolicy:

    organization_plan: str

    monthly_budget_limit: Decimal | str

    warning_percentage: float

    critical_percentage: float

    emergency_percentage: float

    max_daily_cost_spike_percentage: float

    max_single_request_cost: Decimal

    max_hourly_token_rate: int | str

    suspend_on_exceed: bool

    def snapshot(self) -> dict[str, Any]:

        return {
            "organization_plan": (
                self.organization_plan
            ),
            "monthly_budget_limit": str(
                self.monthly_budget_limit
            ),
            "warning_percentage": (
                self.warning_percentage
            ),
            "critical_percentage": (
                self.critical_percentage
            ),
            "emergency_percentage": (
                self.emergency_percentage
            ),
            "max_daily_cost_spike_percentage": (
                self.max_daily_cost_spike_percentage
            ),
            "max_single_request_cost": str(
                self.max_single_request_cost
            ),
            "max_hourly_token_rate": str(
                self.max_hourly_token_rate
            ),
            "suspend_on_exceed": (
                self.suspend_on_exceed
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class OrganizationBudgetManager:

    config_path: Path

    policies: dict[
        str,
        OrganizationBudgetPolicy
    ]

    budgets: dict[str, Budget]

    manager_lock: asyncio.Lock

    loaded_at: datetime

    managed_budget_count: int = 0

    async def load_budget_policies(
        self,
    ) -> None:

        async with self.manager_lock:

            logger.info(
                "Loading organization budget policies",
                extra={
                    "config_path": str(
                        self.config_path
                    ),
                },
            )

            with self.config_path.open(
                mode="r",
                encoding="utf-8",
            ) as config_file:

                configuration = yaml.safe_load(
                    config_file,
                )

            organization_thresholds = (
                configuration[
                    "organization_thresholds"
                ]
            )

            loaded_policies: dict[
                str,
                OrganizationBudgetPolicy
            ] = {}

            for (
                plan_name,
                plan_configuration,
            ) in (
                organization_thresholds.items()
            ):

                monthly_budget_limit = (
                    plan_configuration[
                        "monthly_budget_limit"
                    ]
                )

                max_hourly_token_rate = (
                    plan_configuration[
                        "max_hourly_token_rate"
                    ]
                )

                if (
                    monthly_budget_limit
                    != "unlimited"
                ):

                    monthly_budget_limit = (
                        Decimal(
                            str(
                                monthly_budget_limit
                            )
                        )
                    )

                if (
                    max_hourly_token_rate
                    != "unlimited"
                ):

                    max_hourly_token_rate = int(
                        max_hourly_token_rate
                    )

                policy = (
                    OrganizationBudgetPolicy(
                        organization_plan=(
                            plan_name
                        ),
                        monthly_budget_limit=(
                            monthly_budget_limit
                        ),
                        warning_percentage=(
                            plan_configuration[
                                "warning_percentage"
                            ]
                        ),
                        critical_percentage=(
                            plan_configuration[
                                "critical_percentage"
                            ]
                        ),
                        emergency_percentage=(
                            plan_configuration[
                                "emergency_percentage"
                            ]
                        ),
                        max_daily_cost_spike_percentage=(
                            plan_configuration[
                                "max_daily_cost_spike_percentage"
                            ]
                        ),
                        max_single_request_cost=Decimal(
                            str(
                                plan_configuration[
                                    "max_single_request_cost"
                                ]
                            )
                        ),
                        max_hourly_token_rate=(
                            max_hourly_token_rate
                        ),
                        suspend_on_exceed=(
                            plan_configuration[
                                "suspend_on_exceed"
                            ]
                        ),
                    )
                )

                loaded_policies[
                    plan_name
                ] = policy

            self.policies = (
                loaded_policies
            )

            self.loaded_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Organization budget policies loaded",
                extra={
                    "policy_count": len(
                        loaded_policies
                    ),
                    "loaded_at": (
                        self.loaded_at.isoformat()
                    ),
                },
            )

    async def provision_budget(
        self,
        organization_id: str,
        organization_name: str,
        organization_plan: str,
        currency: str = "USD",
        tags: dict[str, str] | None = None,
    ) -> Budget:

        async with self.manager_lock:

            logger.info(
                "Provisioning organization budget",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "organization_name": (
                        organization_name
                    ),
                    "organization_plan": (
                        organization_plan
                    ),
                    "currency": currency,
                },
            )

            policy = self.policies.get(
                organization_plan,
            )

            if policy is None:

                raise ValueError(
                    f"Budget policy not found for plan: {organization_plan}"
                )

            monthly_budget_limit = (
                policy.monthly_budget_limit
            )

            if (
                monthly_budget_limit
                == "unlimited"
            ):

                monthly_budget_limit = Decimal(
                    "999999999"
                )

            budget = create_budget(
                scope=BudgetScope.ORGANIZATION,
                scope_reference_id=(
                    organization_id
                ),
                name=(
                    f"{organization_name}-monthly-budget"
                ),
                currency=currency,
                allocated_budget=(
                    monthly_budget_limit
                ),
                period=BudgetPeriod.MONTHLY,
                warning_percentage=(
                    policy.warning_percentage
                ),
                critical_percentage=(
                    policy.critical_percentage
                ),
                suspend_on_exceed=(
                    policy.suspend_on_exceed
                ),
                tags=tags or {},
            )

            self.budgets[
                organization_id
            ] = budget

            self.managed_budget_count += 1

            logger.info(
                "Organization budget provisioned",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "budget_id": (
                        budget.budget_id
                    ),
                    "organization_plan": (
                        organization_plan
                    ),
                    "allocated_budget": str(
                        budget.allocated_budget
                    ),
                },
            )

            return budget

    async def get_budget(
        self,
        organization_id: str,
    ) -> Budget | None:

        async with self.manager_lock:

            budget = self.budgets.get(
                organization_id,
            )

            logger.info(
                "Organization budget retrieved",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "budget_found": (
                        budget is not None
                    ),
                },
            )

            return budget

    async def validate_request_cost(
        self,
        organization_plan: str,
        request_cost: Decimal,
    ) -> bool:

        async with self.manager_lock:

            policy = self.policies.get(
                organization_plan,
            )

            if policy is None:

                return False

            valid_request = (
                request_cost
                <= policy.max_single_request_cost
            )

            logger.info(
                "Request cost validated",
                extra={
                    "organization_plan": (
                        organization_plan
                    ),
                    "request_cost": str(
                        request_cost
                    ),
                    "max_single_request_cost": str(
                        policy.max_single_request_cost
                    ),
                    "valid_request": (
                        valid_request
                    ),
                },
            )

            return valid_request

    def metrics(self) -> dict[str, Any]:

        return {
            "managed_budget_count": (
                self.managed_budget_count
            ),
            "loaded_policy_count": len(
                self.policies
            ),
            "loaded_at": (
                self.loaded_at.isoformat()
            ),
        }

    def snapshot(self) -> dict[str, Any]:

        return {
            "config_path": str(
                self.config_path
            ),
            "policies": {
                policy_name: (
                    policy.snapshot()
                )
                for (
                    policy_name,
                    policy
                ) in self.policies.items()
            },
            "managed_budget_count": (
                self.managed_budget_count
            ),
            "loaded_at": (
                self.loaded_at.isoformat()
            ),
            "metrics": self.metrics(),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


async def create_organization_budget_manager(
    config_path: Path,
) -> OrganizationBudgetManager:

    budget_manager = (
        OrganizationBudgetManager(
            config_path=config_path,
            policies={},
            budgets={},
            manager_lock=asyncio.Lock(),
            loaded_at=datetime.now(
                tz=UTC,
            ),
        )
    )

    await budget_manager.load_budget_policies()

    logger.info(
        "Organization budget manager created",
        extra={
            "config_path": str(
                config_path
            ),
            "loaded_policy_count": len(
                budget_manager.policies
            ),
        },
    )

    return budget_manager