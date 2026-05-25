from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

=====================================================
# DOMAIN IMPORTS
=====================================================

from domain.Tenant import (
    Tenant,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# QUOTA RESOURCE
=====================================================


class QuotaResource(
    str,
    Enum,
):
    PROJECTS = "projects"

    USERS = "users"

    AGENTS = "agents"

    WORKFLOWS = "workflows"

    TOKENS = "tokens"

    STORAGE = "storage"

    API_REQUESTS = (
        "api_requests"
    )

    CONCURRENT_EXECUTIONS = (
        "concurrent_executions"
    )


=====================================================
# QUOTA DECISION
=====================================================


class QuotaDecision(
    str,
    Enum,
):
    ALLOWED = "allowed"

    DENIED = "denied"

    WARNING = "warning"


=====================================================
# QUOTA ENFORCEMENT RESULT
=====================================================


@dataclass(slots=True)
class QuotaEnforcementResult:
    tenant_id: str

    resource: QuotaResource

    decision: QuotaDecision

    requested_amount: int | float

    current_usage: int | float

    quota_limit: int | float

    remaining_quota: int | float

    message: str

    enforced_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "resource": (
                self.resource.value
            ),
            "decision": (
                self.decision.value
            ),
            "requested_amount": (
                self.requested_amount
            ),
            "current_usage": (
                self.current_usage
            ),
            "quota_limit": (
                self.quota_limit
            ),
            "remaining_quota": (
                self.remaining_quota
            ),
            "message": (
                self.message
            ),
            "enforced_at": (
                self.enforced_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "resource": (
                self.resource.value
            ),
            "decision": (
                self.decision.value
            ),
            "remaining_quota": (
                self.remaining_quota
            ),
        }


=====================================================
# QUOTA ENFORCER
=====================================================


@dataclass(slots=True)
class QuotaEnforcer:
    warning_threshold_percentage: (
        float
    ) = 0.8

    =================================================
    # ENFORCEMENT OPERATIONS
    =================================================

    async def enforce_projects(
        self,
        tenant: Tenant,
        requested_projects: int = 1,
    ) -> (
        QuotaEnforcementResult
    ):
        current_usage = (
            tenant.usage.current_projects
        )

        quota_limit = (
            tenant.quotas.max_projects
        )

        return (
            await self._evaluate_quota(
                tenant=tenant,
                resource=(
                    QuotaResource.PROJECTS
                ),
                requested_amount=(
                    requested_projects
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    quota_limit
                ),
            )
        )

    async def enforce_users(
        self,
        tenant: Tenant,
        requested_users: int = 1,
    ) -> (
        QuotaEnforcementResult
    ):
        current_usage = (
            tenant.usage.current_users
        )

        quota_limit = (
            tenant.quotas.max_users
        )

        return (
            await self._evaluate_quota(
                tenant=tenant,
                resource=(
                    QuotaResource.USERS
                ),
                requested_amount=(
                    requested_users
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    quota_limit
                ),
            )
        )

    async def enforce_agents(
        self,
        tenant: Tenant,
        requested_agents: int = 1,
    ) -> (
        QuotaEnforcementResult
    ):
        current_usage = (
            tenant.usage.current_agents
        )

        quota_limit = (
            tenant.quotas.max_agents
        )

        return (
            await self._evaluate_quota(
                tenant=tenant,
                resource=(
                    QuotaResource.AGENTS
                ),
                requested_amount=(
                    requested_agents
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    quota_limit
                ),
            )
        )

    async def enforce_workflows(
        self,
        tenant: Tenant,
        requested_workflows: int = 1,
    ) -> (
        QuotaEnforcementResult
    ):
        current_usage = (
            tenant.usage.current_workflows
        )

        quota_limit = (
            tenant.quotas.max_workflows
        )

        return (
            await self._evaluate_quota(
                tenant=tenant,
                resource=(
                    QuotaResource.WORKFLOWS
                ),
                requested_amount=(
                    requested_workflows
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    quota_limit
                ),
            )
        )

    async def enforce_tokens(
        self,
        tenant: Tenant,
        requested_tokens: int,
    ) -> (
        QuotaEnforcementResult
    ):
        current_usage = (
            tenant.usage.current_monthly_tokens
        )

        quota_limit = (
            tenant.quotas.max_monthly_tokens
        )

        return (
            await self._evaluate_quota(
                tenant=tenant,
                resource=(
                    QuotaResource.TOKENS
                ),
                requested_amount=(
                    requested_tokens
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    quota_limit
                ),
            )
        )

    async def enforce_storage(
        self,
        tenant: Tenant,
        requested_storage_gb: float,
    ) -> (
        QuotaEnforcementResult
    ):
        current_usage = (
            tenant.usage.current_storage_gb
        )

        quota_limit = (
            tenant.quotas.max_storage_gb
        )

        return (
            await self._evaluate_quota(
                tenant=tenant,
                resource=(
                    QuotaResource.STORAGE
                ),
                requested_amount=(
                    requested_storage_gb
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    quota_limit
                ),
            )
        )

    async def enforce_api_requests(
        self,
        tenant: Tenant,
        requested_requests: int,
    ) -> (
        QuotaEnforcementResult
    ):
        current_usage = (
            tenant.usage.current_api_requests_per_minute
        )

        quota_limit = (
            tenant.quotas.max_api_requests_per_minute
        )

        return (
            await self._evaluate_quota(
                tenant=tenant,
                resource=(
                    QuotaResource.API_REQUESTS
                ),
                requested_amount=(
                    requested_requests
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    quota_limit
                ),
            )
        )

    async def enforce_concurrent_executions(
        self,
        tenant: Tenant,
        requested_executions: int,
    ) -> (
        QuotaEnforcementResult
    ):
        current_usage = (
            tenant.usage.current_concurrent_executions
        )

        quota_limit = (
            tenant.quotas.max_concurrent_executions
        )

        return (
            await self._evaluate_quota(
                tenant=tenant,
                resource=(
                    QuotaResource.CONCURRENT_EXECUTIONS
                ),
                requested_amount=(
                    requested_executions
                ),
                current_usage=(
                    current_usage
                ),
                quota_limit=(
                    quota_limit
                ),
            )
        )

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "quota_enforcer"
            ),
            "warning_threshold_percentage": (
                self.warning_threshold_percentage
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    =================================================
    # INTERNAL OPERATIONS
    =================================================

    async def _evaluate_quota(
        self,
        tenant: Tenant,
        resource: QuotaResource,
        requested_amount: (
            int | float
        ),
        current_usage: (
            int | float
        ),
        quota_limit: (
            int | float
        ),
    ) -> (
        QuotaEnforcementResult
    ):
        logger.info(
            "quota_enforcement_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
                "resource": (
                    resource.value
                ),
                "requested_amount": (
                    requested_amount
                ),
            },
        )

        projected_usage = (
            current_usage
            + requested_amount
        )

        remaining_quota = (
            quota_limit
            - current_usage
        )

        if projected_usage > quota_limit:
            decision = (
                QuotaDecision.DENIED
            )

            message = (
                f"{resource.value}"
                "_quota_exceeded"
            )

        elif (
            projected_usage
            >= quota_limit
            * self.warning_threshold_percentage
        ):
            decision = (
                QuotaDecision.WARNING
            )

            message = (
                f"{resource.value}"
                "_quota_near_limit"
            )

        else:
            decision = (
                QuotaDecision.ALLOWED
            )

            message = (
                f"{resource.value}"
                "_quota_allowed"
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
                    quota_limit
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
                    "tenant_tier": (
                        tenant.tier.value
                    ),
                    "projected_usage": (
                        projected_usage
                    ),
                },
            )
        )

        logger.info(
            "quota_enforcement_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result


=====================================================
# FACTORY
=====================================================


def create_quota_enforcer(
    warning_threshold_percentage: (
        float
    ) = 0.8,
) -> QuotaEnforcer:
    return QuotaEnforcer(
        warning_threshold_percentage=(
            warning_threshold_percentage
        ),
    )