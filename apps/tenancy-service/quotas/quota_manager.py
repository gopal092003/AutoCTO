from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import yaml

=====================================================
# APPLICATION IMPORTS
=====================================================

from src.application.enforce_quota import (
    QuotaDecision,
)
from src.application.enforce_quota import (
    QuotaEnforcementResult,
)
from src.application.enforce_quota import (
    QuotaResource,
)

=====================================================
# DOMAIN IMPORTS
=====================================================

from src.domain.Organization import (
    OrganizationPlan,
)

from src.domain.Tenant import (
    Tenant,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# QUOTA CONFIG
=====================================================


@dataclass(slots=True)
class QuotaConfig:
    resource: str

    limit: Any

    hard_limit: bool

    warning_enabled: bool

    unit: str

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "resource": (
                self.resource
            ),
            "limit": (
                self.limit
            ),
            "hard_limit": (
                self.hard_limit
            ),
            "warning_enabled": (
                self.warning_enabled
            ),
            "unit": (
                self.unit
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# QUOTA AUDIT EVENT
=====================================================


@dataclass(slots=True)
class QuotaAuditEvent:
    tenant_id: str

    resource: str

    decision: str

    current_usage: Any

    requested_amount: Any

    limit: Any

    occurred_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "resource": (
                self.resource
            ),
            "decision": (
                self.decision
            ),
            "current_usage": (
                self.current_usage
            ),
            "requested_amount": (
                self.requested_amount
            ),
            "limit": (
                self.limit
            ),
            "occurred_at": (
                self.occurred_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# QUOTA MANAGER
=====================================================


@dataclass(slots=True)
class QuotaManager:
    quota_config_path: Path

    cached_config: dict[
        str,
        Any,
    ] | None = None

    audit_events: list[
        QuotaAuditEvent
    ] | None = None

    manager_lock: (
        asyncio.Lock | None
    ) = None

    def __post_init__(
        self,
    ) -> None:
        if (
            self.cached_config
            is None
        ):
            self.cached_config = {}

        if (
            self.audit_events
            is None
        ):
            self.audit_events = []

        if (
            self.manager_lock
            is None
        ):
            self.manager_lock = (
                asyncio.Lock()
            )

    =================================================
    # CONFIG OPERATIONS
    =================================================

    async def load_configs(
        self,
    ) -> dict[str, Any]:
        logger.info(
            "quota_manager_config_load_started",
            extra={
                "path": str(
                    self.quota_config_path,
                ),
            },
        )

        if self.cached_config:
            return (
                self.cached_config
            )

        if not (
            self.quota_config_path.exists()
        ):
            raise FileNotFoundError(
                (
                    "quota_config_not_found:"
                    f"{self.quota_config_path}"
                )
            )

        async with (
            self.manager_lock
        ):
            with open(
                self.quota_config_path,
                mode="r",
                encoding="utf-8",
            ) as file:
                config = yaml.safe_load(
                    file,
                )

            self.cached_config = config

        logger.info(
            "quota_manager_config_load_completed",
        )

        return config

    async def reload_configs(
        self,
    ) -> dict[str, Any]:
        self.cached_config = {}

        return (
            await self.load_configs()
        )

    =================================================
    # PLAN QUOTAS
    =================================================

    async def plan_quotas(
        self,
        plan: OrganizationPlan,
    ) -> dict[str, Any]:
        config = (
            await self.load_configs()
        )

        return (
            config.get(
                "plans",
                {},
            ).get(
                plan.value,
                {},
            ).get(
                "quotas",
                {},
            )
        )

    async def quota_config(
        self,
        resource: str,
    ) -> QuotaConfig:
        config = (
            await self.load_configs()
        )

        resource_config = (
            config.get(
                "resources",
                {},
            ).get(
                resource,
                {},
            )
        )

        return QuotaConfig(
            resource=resource,
            limit=(
                resource_config.get(
                    "limit",
                )
            ),
            hard_limit=(
                resource_config.get(
                    "hard_limit",
                    True,
                )
            ),
            warning_enabled=(
                resource_config.get(
                    "warning_enabled",
                    True,
                )
            ),
            unit=(
                resource_config.get(
                    "unit",
                    "count",
                )
            ),
            metadata={
                "description": (
                    resource_config.get(
                        "description",
                    )
                ),
            },
        )

    async def plan_resource_limit(
        self,
        plan: OrganizationPlan,
        resource: str,
    ) -> Any:
        quotas = (
            await self.plan_quotas(
                plan,
            )
        )

        resource_config = (
            quotas.get(
                resource,
                {},
            )
        )

        return (
            resource_config.get(
                "limit",
            )
        )

    =================================================
    # ENFORCEMENT OPERATIONS
    =================================================

    async def evaluate_quota(
        self,
        tenant: Tenant,
        resource: (
            QuotaResource
        ),
        current_usage: int | float,
        requested_amount: (
            int | float
        ),
    ) -> (
        QuotaEnforcementResult
    ):
        logger.info(
            "quota_manager_evaluation_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
                "resource": (
                    resource.value
                ),
            },
        )

        config = (
            await self.load_configs()
        )

        global_config = (
            config.get(
                "global",
                {},
            )
        )

        warning_threshold = (
            global_config.get(
                "default_warning_threshold_percentage",
                80,
            )
        )

        limit = (
            await self.plan_resource_limit(
                plan=(
                    tenant.organization_plan
                ),
                resource=(
                    resource.value
                ),
            )
        )

        if limit == "unlimited":
            result = (
                QuotaEnforcementResult(
                    tenant_id=(
                        tenant.tenant_id
                    ),
                    resource=resource,
                    decision=(
                        QuotaDecision.ALLOWED
                    ),
                    requested_amount=(
                        requested_amount
                    ),
                    current_usage=(
                        current_usage
                    ),
                    quota_limit=(
                        limit
                    ),
                    remaining_quota=(
                        "unlimited"
                    ),
                    message=(
                        "unlimited_quota"
                    ),
                    enforced_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                    metadata={
                        "plan": (
                            tenant.organization_plan.value
                        ),
                    },
                )
            )

            return result

        projected_usage = (
            current_usage
            + requested_amount
        )

        remaining_quota = (
            limit - current_usage
        )

        usage_percentage = (
            projected_usage
            / max(limit, 1)
        ) * 100

        if (
            projected_usage > limit
        ):
            decision = (
                QuotaDecision.DENIED
            )

            message = (
                "quota_exceeded"
            )

        elif (
            usage_percentage
            >= warning_threshold
        ):
            decision = (
                QuotaDecision.WARNING
            )

            message = (
                "quota_near_limit"
            )

        else:
            decision = (
                QuotaDecision.ALLOWED
            )

            message = (
                "quota_allowed"
            )

        result = (
            QuotaEnforcementResult(
                tenant_id=(
                    tenant.tenant_id
                ),
                resource=resource,
                decision=decision,
                requested_amount=(
                    requested_amount
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    limit
                ),
                remaining_quota=(
                    remaining_quota
                ),
                message=message,
                enforced_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "usage_percentage": (
                        usage_percentage
                    ),
                    "tenant_plan": (
                        tenant.organization_plan.value
                    ),
                },
            )
        )

        await self._record_audit_event(
            QuotaAuditEvent(
                tenant_id=(
                    tenant.tenant_id
                ),
                resource=(
                    resource.value
                ),
                decision=(
                    decision.value
                ),
                current_usage=(
                    current_usage
                ),
                requested_amount=(
                    requested_amount
                ),
                limit=limit,
                occurred_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "usage_percentage": (
                        usage_percentage
                    ),
                },
            )
        )

        logger.info(
            "quota_manager_evaluation_completed",
            extra={
                "decision": (
                    result.snapshot()
                ),
            },
        )

        return result

    =================================================
    # POLICY OPERATIONS
    =================================================

    async def suspend_on_exceed(
        self,
        plan: OrganizationPlan,
        resource: str,
    ) -> bool:
        config = (
            await self.load_configs()
        )

        resources = (
            config.get(
                "plans",
                {},
            ).get(
                plan.value,
                {},
            ).get(
                "enforcement",
                {},
            ).get(
                "suspend_on_exceed",
                [],
            )
        )

        return (
            resource in resources
        )

    async def warn_only(
        self,
        plan: OrganizationPlan,
        resource: str,
    ) -> bool:
        config = (
            await self.load_configs()
        )

        resources = (
            config.get(
                "plans",
                {},
            ).get(
                plan.value,
                {},
            ).get(
                "enforcement",
                {},
            ).get(
                "warn_only",
                [],
            )
        )

        return (
            resource in resources
        )

    =================================================
    # AUDIT OPERATIONS
    =================================================

    async def audit_history(
        self,
        tenant_id: str,
    ) -> list[
        QuotaAuditEvent
    ]:
        return [
            event
            for event in (
                self.audit_events
            )
            if (
                event.tenant_id
                == tenant_id
            )
        ]

    async def list_audit_events(
        self,
    ) -> list[
        QuotaAuditEvent
    ]:
        return sorted(
            self.audit_events,
            key=lambda event: (
                event.occurred_at
            ),
            reverse=True,
        )

    async def _record_audit_event(
        self,
        event: QuotaAuditEvent,
    ) -> None:
        self.audit_events.append(
            event,
        )

        logger.info(
            "quota_audit_event_recorded",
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
        config = (
            await self.load_configs()
        )

        resources = (
            config.get(
                "resources",
                {},
            )
        )

        plans = (
            config.get(
                "plans",
                {},
            )
        )

        return {
            "resource_count": len(
                resources,
            ),
            "plan_count": len(
                plans,
            ),
            "audit_event_count": len(
                self.audit_events,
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
                "quota_manager"
            ),
            "metrics": metrics,
            "quota_config_path": str(
                self.quota_config_path,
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


def create_quota_manager(
    quota_config_path: str,
) -> QuotaManager:
    return QuotaManager(
        quota_config_path=Path(
            quota_config_path,
        ),
    )