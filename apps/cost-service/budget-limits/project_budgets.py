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
class ProjectBudgetPolicy:

    project_type: str

    warning_percentage: float

    critical_percentage: float

    emergency_percentage: float

    sustained_violation_minutes: int

    anomaly_detection_enabled: bool

    enforce_runtime_throttling: bool

    def snapshot(self) -> dict[str, Any]:

        return {
            "project_type": self.project_type,
            "warning_percentage": (
                self.warning_percentage
            ),
            "critical_percentage": (
                self.critical_percentage
            ),
            "emergency_percentage": (
                self.emergency_percentage
            ),
            "sustained_violation_minutes": (
                self.sustained_violation_minutes
            ),
            "anomaly_detection_enabled": (
                self.anomaly_detection_enabled
            ),
            "enforce_runtime_throttling": (
                self.enforce_runtime_throttling
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class ProjectBudgetAllocation:

    project_id: str

    organization_id: str

    project_name: str

    project_type: str

    allocated_budget: Decimal

    currency: str

    budget_id: str

    allocated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "project_id": self.project_id,
            "organization_id": (
                self.organization_id
            ),
            "project_name": self.project_name,
            "project_type": self.project_type,
            "allocated_budget": str(
                self.allocated_budget
            ),
            "currency": self.currency,
            "budget_id": self.budget_id,
            "allocated_at": (
                self.allocated_at.isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class ProjectBudgetManager:

    config_path: Path

    policies: dict[
        str,
        ProjectBudgetPolicy
    ]

    project_budgets: dict[
        str,
        Budget
    ]

    allocations: dict[
        str,
        ProjectBudgetAllocation
    ]

    manager_lock: asyncio.Lock

    loaded_at: datetime

    managed_project_count: int = 0

    async def load_project_policies(
        self,
    ) -> None:

        async with self.manager_lock:

            logger.info(
                "Loading project budget policies",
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

            project_thresholds = (
                configuration[
                    "project_thresholds"
                ]
            )

            loaded_policies: dict[
                str,
                ProjectBudgetPolicy
            ] = {}

            for (
                project_type,
                project_configuration,
            ) in (
                project_thresholds.items()
            ):

                policy = (
                    ProjectBudgetPolicy(
                        project_type=(
                            project_type
                        ),
                        warning_percentage=(
                            project_configuration[
                                "warning_percentage"
                            ]
                        ),
                        critical_percentage=(
                            project_configuration[
                                "critical_percentage"
                            ]
                        ),
                        emergency_percentage=(
                            project_configuration[
                                "emergency_percentage"
                            ]
                        ),
                        sustained_violation_minutes=(
                            project_configuration[
                                "sustained_violation_minutes"
                            ]
                        ),
                        anomaly_detection_enabled=(
                            project_configuration[
                                "anomaly_detection_enabled"
                            ]
                        ),
                        enforce_runtime_throttling=(
                            project_configuration[
                                "enforce_runtime_throttling"
                            ]
                        ),
                    )
                )

                loaded_policies[
                    project_type
                ] = policy

            self.policies = (
                loaded_policies
            )

            self.loaded_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Project budget policies loaded",
                extra={
                    "policy_count": len(
                        loaded_policies
                    ),
                    "loaded_at": (
                        self.loaded_at.isoformat()
                    ),
                },
            )

    async def allocate_project_budget(
        self,
        organization_id: str,
        project_id: str,
        project_name: str,
        project_type: str,
        allocated_budget: Decimal,
        currency: str = "USD",
        tags: dict[str, str] | None = None,
    ) -> Budget:

        async with self.manager_lock:

            logger.info(
                "Allocating project budget",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "project_id": project_id,
                    "project_name": (
                        project_name
                    ),
                    "project_type": (
                        project_type
                    ),
                    "allocated_budget": str(
                        allocated_budget
                    ),
                },
            )

            policy = self.policies.get(
                project_type,
            )

            if policy is None:

                raise ValueError(
                    f"Project budget policy not found for type: {project_type}"
                )

            budget = create_budget(
                scope=BudgetScope.PROJECT,
                scope_reference_id=(
                    project_id
                ),
                name=(
                    f"{project_name}-budget"
                ),
                currency=currency,
                allocated_budget=(
                    allocated_budget
                ),
                period=BudgetPeriod.MONTHLY,
                warning_percentage=(
                    policy.warning_percentage
                ),
                critical_percentage=(
                    policy.critical_percentage
                ),
                suspend_on_exceed=(
                    policy.enforce_runtime_throttling
                ),
                tags=tags or {},
            )

            allocation = (
                ProjectBudgetAllocation(
                    project_id=project_id,
                    organization_id=(
                        organization_id
                    ),
                    project_name=(
                        project_name
                    ),
                    project_type=(
                        project_type
                    ),
                    allocated_budget=(
                        allocated_budget
                    ),
                    currency=currency,
                    budget_id=(
                        budget.budget_id
                    ),
                    allocated_at=datetime.now(
                        tz=UTC,
                    ),
                    metadata={
                        "project_type": (
                            project_type
                        ),
                        "budget_period": (
                            budget.period.value
                        ),
                    },
                )
            )

            self.project_budgets[
                project_id
            ] = budget

            self.allocations[
                project_id
            ] = allocation

            self.managed_project_count += 1

            logger.info(
                "Project budget allocated",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "project_id": project_id,
                    "budget_id": (
                        budget.budget_id
                    ),
                    "allocated_budget": str(
                        allocated_budget
                    ),
                },
            )

            return budget

    async def get_project_budget(
        self,
        project_id: str,
    ) -> Budget | None:

        async with self.manager_lock:

            budget = (
                self.project_budgets.get(
                    project_id,
                )
            )

            logger.info(
                "Project budget retrieved",
                extra={
                    "project_id": project_id,
                    "budget_found": (
                        budget is not None
                    ),
                },
            )

            return budget

    async def get_project_allocation(
        self,
        project_id: str,
    ) -> (
        ProjectBudgetAllocation
        | None
    ):

        async with self.manager_lock:

            allocation = (
                self.allocations.get(
                    project_id,
                )
            )

            logger.info(
                "Project allocation retrieved",
                extra={
                    "project_id": project_id,
                    "allocation_found": (
                        allocation is not None
                    ),
                },
            )

            return allocation

    async def validate_budget_allocation(
        self,
        organization_budget: Budget,
        requested_budget: Decimal,
    ) -> bool:

        async with self.manager_lock:

            available_budget = (
                organization_budget
                .available_budget()
            )

            valid_allocation = (
                requested_budget
                <= available_budget
            )

            logger.info(
                "Project budget allocation validated",
                extra={
                    "organization_budget_id": (
                        organization_budget
                        .budget_id
                    ),
                    "requested_budget": str(
                        requested_budget
                    ),
                    "available_budget": str(
                        available_budget
                    ),
                    "valid_allocation": (
                        valid_allocation
                    ),
                },
            )

            return valid_allocation

    async def list_project_budgets(
        self,
    ) -> list[Budget]:

        async with self.manager_lock:

            budgets = list(
                self.project_budgets.values()
            )

            logger.info(
                "Project budgets listed",
                extra={
                    "budget_count": len(
                        budgets
                    ),
                },
            )

            return budgets

    def metrics(self) -> dict[str, Any]:

        return {
            "managed_project_count": (
                self.managed_project_count
            ),
            "loaded_policy_count": len(
                self.policies
            ),
            "allocated_budget_count": len(
                self.project_budgets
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
            "allocations": {
                project_id: (
                    allocation.snapshot()
                )
                for (
                    project_id,
                    allocation
                ) in self.allocations.items()
            },
            "managed_project_count": (
                self.managed_project_count
            ),
            "loaded_at": (
                self.loaded_at.isoformat()
            ),
            "metrics": self.metrics(),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


async def create_project_budget_manager(
    config_path: Path,
) -> ProjectBudgetManager:

    budget_manager = (
        ProjectBudgetManager(
            config_path=config_path,
            policies={},
            project_budgets={},
            allocations={},
            manager_lock=asyncio.Lock(),
            loaded_at=datetime.now(
                tz=UTC,
            ),
        )
    )

    await budget_manager.load_project_policies()

    logger.info(
        "Project budget manager created",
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