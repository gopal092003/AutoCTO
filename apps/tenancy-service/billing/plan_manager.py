from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import yaml

=====================================================
# DOMAIN IMPORTS
=====================================================

from src.domain.Organization import (
    Organization,
)
from src.domain.Organization import (
    OrganizationPlan,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# PLAN DETAILS
=====================================================


@dataclass(slots=True)
class PlanDetails:
    plan: OrganizationPlan

    display_name: str

    description: str

    pricing: dict[str, Any]

    quotas: dict[str, Any]

    support: dict[str, Any]

    retention: dict[str, Any]

    features: list[str]

    isolation: dict[str, Any]

    compliance: dict[str, Any]

    raw_definition: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "plan": (
                self.plan.value
            ),
            "display_name": (
                self.display_name
            ),
            "description": (
                self.description
            ),
            "pricing": (
                self.pricing
            ),
            "quotas": (
                self.quotas
            ),
            "support": (
                self.support
            ),
            "retention": (
                self.retention
            ),
            "features": (
                self.features
            ),
            "isolation": (
                self.isolation
            ),
            "compliance": (
                self.compliance
            ),
        }


=====================================================
# BILLING EVENT
=====================================================


@dataclass(slots=True)
class BillingEvent:
    event_type: str

    organization_id: str

    plan: str

    occurred_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "event_type": (
                self.event_type
            ),
            "organization_id": (
                self.organization_id
            ),
            "plan": (
                self.plan
            ),
            "occurred_at": (
                self.occurred_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# PLAN MANAGER
=====================================================


@dataclass(slots=True)
class PlanManager:
    plan_definition_path: Path

    cached_definition: dict[
        str,
        Any,
    ] | None = None

    billing_events: list[
        BillingEvent
    ] | None = None

    manager_lock: (
        asyncio.Lock | None
    ) = None

    def __post_init__(
        self,
    ) -> None:
        if (
            self.cached_definition
            is None
        ):
            self.cached_definition = {}

        if (
            self.billing_events
            is None
        ):
            self.billing_events = []

        if (
            self.manager_lock
            is None
        ):
            self.manager_lock = (
                asyncio.Lock()
            )

    =================================================
    # PLAN DEFINITION OPERATIONS
    =================================================

    async def load_definitions(
        self,
    ) -> dict[str, Any]:
        logger.info(
            "plan_manager_definition_load_started",
            extra={
                "path": str(
                    self.plan_definition_path,
                ),
            },
        )

        if (
            self.cached_definition
        ):
            return (
                self.cached_definition
            )

        if not (
            self.plan_definition_path.exists()
        ):
            raise FileNotFoundError(
                (
                    "plan_definition_not_found:"
                    f"{self.plan_definition_path}"
                )
            )

        async with (
            self.manager_lock
        ):
            with open(
                self.plan_definition_path,
                mode="r",
                encoding="utf-8",
            ) as file:
                definitions = (
                    yaml.safe_load(
                        file,
                    )
                )

            self.cached_definition = (
                definitions
            )

        logger.info(
            "plan_manager_definition_load_completed",
        )

        return definitions

    async def reload_definitions(
        self,
    ) -> dict[str, Any]:
        self.cached_definition = {}

        return (
            await self.load_definitions()
        )

    =================================================
    # PLAN OPERATIONS
    =================================================

    async def get_plan(
        self,
        plan: OrganizationPlan,
    ) -> PlanDetails:
        definitions = (
            await self.load_definitions()
        )

        plan_definition = (
            definitions.get(
                "plans",
                {},
            ).get(
                plan.value,
            )
        )

        if (
            plan_definition
            is None
        ):
            raise ValueError(
                (
                    "plan_definition_not_found:"
                    f"{plan.value}"
                )
            )

        return PlanDetails(
            plan=plan,
            display_name=(
                plan_definition.get(
                    "display_name",
                    plan.value,
                )
            ),
            description=(
                plan_definition.get(
                    "description",
                    "",
                )
            ),
            pricing=(
                plan_definition.get(
                    "pricing",
                    {},
                )
            ),
            quotas=(
                plan_definition.get(
                    "quotas",
                    {},
                )
            ),
            support=(
                plan_definition.get(
                    "support",
                    {},
                )
            ),
            retention=(
                plan_definition.get(
                    "retention",
                    {},
                )
            ),
            features=(
                plan_definition.get(
                    "features",
                    [],
                )
            ),
            isolation=(
                plan_definition.get(
                    "isolation",
                    {},
                )
            ),
            compliance=(
                plan_definition.get(
                    "compliance",
                    {},
                )
            ),
            raw_definition=(
                plan_definition
            ),
        )

    async def list_plans(
        self,
    ) -> list[PlanDetails]:
        definitions = (
            await self.load_definitions()
        )

        plans = []

        for (
            plan_name,
            _,
        ) in (
            definitions.get(
                "plans",
                {},
            ).items()
        ):
            plans.append(
                await self.get_plan(
                    OrganizationPlan(
                        plan_name,
                    ),
                )
            )

        return plans

    async def upgrade_plan(
        self,
        organization: (
            Organization
        ),
        target_plan: (
            OrganizationPlan
        ),
    ) -> Organization:
        logger.info(
            "plan_manager_upgrade_started",
            extra={
                "organization_id": (
                    organization.organization_id
                ),
                "current_plan": (
                    organization.plan.value
                ),
                "target_plan": (
                    target_plan.value
                ),
            },
        )

        current_plan = (
            await self.get_plan(
                organization.plan,
            )
        )

        upgraded_plan = (
            await self.get_plan(
                target_plan,
            )
        )

        organization.plan = (
            target_plan
        )

        organization.updated_at = (
            datetime.now(
                UTC,
            )
        )

        await self._record_event(
            BillingEvent(
                event_type=(
                    "plan_upgraded"
                ),
                organization_id=(
                    organization.organization_id
                ),
                plan=(
                    target_plan.value
                ),
                occurred_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "previous_plan": (
                        current_plan.plan.value
                    ),
                    "target_plan": (
                        upgraded_plan.plan.value
                    ),
                },
            )
        )

        logger.info(
            "plan_manager_upgrade_completed",
            extra={
                "organization_id": (
                    organization.organization_id
                ),
                "target_plan": (
                    target_plan.value
                ),
            },
        )

        return organization

    async def downgrade_plan(
        self,
        organization: (
            Organization
        ),
        target_plan: (
            OrganizationPlan
        ),
    ) -> Organization:
        logger.info(
            "plan_manager_downgrade_started",
            extra={
                "organization_id": (
                    organization.organization_id
                ),
                "target_plan": (
                    target_plan.value
                ),
            },
        )

        organization.plan = (
            target_plan
        )

        organization.updated_at = (
            datetime.now(
                UTC,
            )
        )

        await self._record_event(
            BillingEvent(
                event_type=(
                    "plan_downgraded"
                ),
                organization_id=(
                    organization.organization_id
                ),
                plan=(
                    target_plan.value
                ),
                occurred_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={},
            )
        )

        logger.info(
            "plan_manager_downgrade_completed",
        )

        return organization

    =================================================
    # BILLING OPERATIONS
    =================================================

    async def monthly_price(
        self,
        plan: OrganizationPlan,
    ) -> Decimal:
        details = (
            await self.get_plan(
                plan,
            )
        )

        value = (
            details.pricing.get(
                "monthly",
                0,
            )
        )

        if value == "custom":
            return Decimal("0")

        return Decimal(
            str(value),
        )

    async def yearly_price(
        self,
        plan: OrganizationPlan,
    ) -> Decimal:
        details = (
            await self.get_plan(
                plan,
            )
        )

        value = (
            details.pricing.get(
                "yearly",
                0,
            )
        )

        if value == "custom":
            return Decimal("0")

        return Decimal(
            str(value),
        )

    async def feature_enabled(
        self,
        plan: OrganizationPlan,
        feature: str,
    ) -> bool:
        details = (
            await self.get_plan(
                plan,
            )
        )

        return (
            feature
            in details.features
        )

    async def quota_limit(
        self,
        plan: OrganizationPlan,
        quota_name: str,
    ) -> Any:
        details = (
            await self.get_plan(
                plan,
            )
        )

        return (
            details.quotas.get(
                quota_name,
            )
        )

    =================================================
    # EVENT OPERATIONS
    =================================================

    async def billing_history(
        self,
        organization_id: str,
    ) -> list[BillingEvent]:
        return [
            event
            for event in (
                self.billing_events
            )
            if (
                event.organization_id
                == organization_id
            )
        ]

    async def list_events(
        self,
    ) -> list[BillingEvent]:
        return sorted(
            self.billing_events,
            key=lambda event: (
                event.occurred_at
            ),
            reverse=True,
        )

    async def _record_event(
        self,
        event: BillingEvent,
    ) -> None:
        self.billing_events.append(
            event,
        )

        logger.info(
            "billing_event_recorded",
            extra={
                "event": (
                    event.serialize()
                ),
            },
        )

    =================================================
    # METRICS
    =================================================

    async def metrics(
        self,
    ) -> dict[str, Any]:
        plans = (
            await self.list_plans()
        )

        return {
            "plan_count": len(
                plans,
            ),
            "billing_event_count": len(
                self.billing_events,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        metrics = (
            await self.metrics()
        )

        return {
            "service": (
                "plan_manager"
            ),
            "metrics": metrics,
            "plan_definition_path": str(
                self.plan_definition_path,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_plan_manager(
    plan_definition_path: str,
) -> PlanManager:
    return PlanManager(
        plan_definition_path=Path(
            plan_definition_path,
        ),
    )