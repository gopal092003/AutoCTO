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
# TENANT STATUS
=====================================================


class TenantStatus(
    str,
    Enum,
):
    ACTIVE = "active"

    PENDING = "pending"

    SUSPENDED = "suspended"

    DISABLED = "disabled"

    ARCHIVED = "archived"


=====================================================
# TENANT TIER
=====================================================


class TenantTier(
    str,
    Enum,
):
    FREE = "free"

    STANDARD = "standard"

    PREMIUM = "premium"

    ENTERPRISE = "enterprise"


=====================================================
# TENANT ISOLATION MODE
=====================================================


class TenantIsolationMode(
    str,
    Enum,
):
    SHARED = "shared"

    DEDICATED = "dedicated"

    HYBRID = "hybrid"


=====================================================
# TENANT QUOTAS
=====================================================


@dataclass(slots=True)
class TenantQuotas:
    max_projects: int

    max_users: int

    max_agents: int

    max_workflows: int

    max_monthly_tokens: int

    max_storage_gb: int

    max_api_requests_per_minute: int

    max_concurrent_executions: int

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "max_projects": (
                self.max_projects
            ),
            "max_users": (
                self.max_users
            ),
            "max_agents": (
                self.max_agents
            ),
            "max_workflows": (
                self.max_workflows
            ),
            "max_monthly_tokens": (
                self.max_monthly_tokens
            ),
            "max_storage_gb": (
                self.max_storage_gb
            ),
            "max_api_requests_per_minute": (
                self.max_api_requests_per_minute
            ),
            "max_concurrent_executions": (
                self.max_concurrent_executions
            ),
        }


=====================================================
# TENANT USAGE
=====================================================


@dataclass(slots=True)
class TenantUsage:
    current_projects: int

    current_users: int

    current_agents: int

    current_workflows: int

    current_monthly_tokens: int

    current_storage_gb: float

    current_api_requests_per_minute: int

    current_concurrent_executions: int

    updated_at: datetime

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "current_projects": (
                self.current_projects
            ),
            "current_users": (
                self.current_users
            ),
            "current_agents": (
                self.current_agents
            ),
            "current_workflows": (
                self.current_workflows
            ),
            "current_monthly_tokens": (
                self.current_monthly_tokens
            ),
            "current_storage_gb": (
                self.current_storage_gb
            ),
            "current_api_requests_per_minute": (
                self.current_api_requests_per_minute
            ),
            "current_concurrent_executions": (
                self.current_concurrent_executions
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
        }


=====================================================
# TENANT
=====================================================


@dataclass(slots=True)
class Tenant:
    tenant_id: str

    organization_id: str

    tenant_name: str

    slug: str

    owner_user_id: str

    status: TenantStatus

    tier: TenantTier

    isolation_mode: (
        TenantIsolationMode
    )

    region: str

    quotas: TenantQuotas

    usage: TenantUsage

    allowed_domains: list[str]

    enabled_features: list[str]

    tags: list[str]

    metadata: dict[str, Any]

    created_at: datetime

    updated_at: datetime

    suspended_at: (
        datetime | None
    ) = None

    archived_at: (
        datetime | None
    ) = None

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "tenant_name": (
                self.tenant_name
            ),
            "slug": (
                self.slug
            ),
            "owner_user_id": (
                self.owner_user_id
            ),
            "status": (
                self.status.value
            ),
            "tier": (
                self.tier.value
            ),
            "isolation_mode": (
                self.isolation_mode.value
            ),
            "region": (
                self.region
            ),
            "quotas": (
                self.quotas.serialize()
            ),
            "usage": (
                self.usage.serialize()
            ),
            "allowed_domains": (
                self.allowed_domains
            ),
            "enabled_features": (
                self.enabled_features
            ),
            "tags": (
                self.tags
            ),
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "suspended_at": (
                self.suspended_at.isoformat()
                if self.suspended_at
                else None
            ),
            "archived_at": (
                self.archived_at.isoformat()
                if self.archived_at
                else None
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "tenant_name": (
                self.tenant_name
            ),
            "status": (
                self.status.value
            ),
            "tier": (
                self.tier.value
            ),
            "region": (
                self.region
            ),
        }

    =================================================
    # STATUS OPERATIONS
    =================================================

    def activate(
        self,
    ) -> None:
        self.status = (
            TenantStatus.ACTIVE
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def suspend(
        self,
    ) -> None:
        self.status = (
            TenantStatus.SUSPENDED
        )

        self.suspended_at = (
            datetime.now(
                UTC,
            )
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def disable(
        self,
    ) -> None:
        self.status = (
            TenantStatus.DISABLED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def archive(
        self,
    ) -> None:
        self.status = (
            TenantStatus.ARCHIVED
        )

        self.archived_at = (
            datetime.now(
                UTC,
            )
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    =================================================
    # QUOTA VALIDATION
    =================================================

    def can_create_project(
        self,
    ) -> bool:
        return (
            self.usage.current_projects
            < self.quotas.max_projects
        )

    def can_add_user(
        self,
    ) -> bool:
        return (
            self.usage.current_users
            < self.quotas.max_users
        )

    def can_create_agent(
        self,
    ) -> bool:
        return (
            self.usage.current_agents
            < self.quotas.max_agents
        )

    def can_execute_workflow(
        self,
    ) -> bool:
        return (
            self.usage.current_concurrent_executions
            < self.quotas.max_concurrent_executions
        )

    def has_available_tokens(
        self,
        requested_tokens: int,
    ) -> bool:
        return (
            (
                self.usage.current_monthly_tokens
                + requested_tokens
            )
            <= self.quotas.max_monthly_tokens
        )

    =================================================
    # FEATURE OPERATIONS
    =================================================

    def enable_feature(
        self,
        feature_name: str,
    ) -> None:
        if (
            feature_name
            not in self.enabled_features
        ):
            self.enabled_features.append(
                feature_name,
            )

            self.updated_at = (
                datetime.now(
                    UTC,
                )
            )

    def disable_feature(
        self,
        feature_name: str,
    ) -> None:
        if (
            feature_name
            in self.enabled_features
        ):
            self.enabled_features.remove(
                feature_name,
            )

            self.updated_at = (
                datetime.now(
                    UTC,
                )
            )

    def has_feature(
        self,
        feature_name: str,
    ) -> bool:
        return (
            feature_name
            in self.enabled_features
        )

    =================================================
    # USAGE OPERATIONS
    =================================================

    def increment_projects(
        self,
        amount: int = 1,
    ) -> None:
        self.usage.current_projects += (
            amount
        )

        self.usage.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def increment_users(
        self,
        amount: int = 1,
    ) -> None:
        self.usage.current_users += (
            amount
        )

        self.usage.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def increment_tokens(
        self,
        amount: int,
    ) -> None:
        self.usage.current_monthly_tokens += (
            amount
        )

        self.usage.updated_at = (
            datetime.now(
                UTC,
            )
        )

    =================================================
    # VALIDATION
    =================================================

    def is_active(
        self,
    ) -> bool:
        return (
            self.status
            == TenantStatus.ACTIVE
        )

    def is_suspended(
        self,
    ) -> bool:
        return (
            self.status
            == TenantStatus.SUSPENDED
        )

    def is_enterprise(
        self,
    ) -> bool:
        return (
            self.tier
            == TenantTier.ENTERPRISE
        )


=====================================================
# DEFAULT QUOTAS
=====================================================


def default_quotas_for_tier(
    tier: TenantTier,
) -> TenantQuotas:
    if (
        tier
        == TenantTier.FREE
    ):
        return TenantQuotas(
            max_projects=3,
            max_users=5,
            max_agents=2,
            max_workflows=10,
            max_monthly_tokens=100000,
            max_storage_gb=5,
            max_api_requests_per_minute=60,
            max_concurrent_executions=2,
        )

    if (
        tier
        == TenantTier.STANDARD
    ):
        return TenantQuotas(
            max_projects=25,
            max_users=50,
            max_agents=10,
            max_workflows=100,
            max_monthly_tokens=1000000,
            max_storage_gb=100,
            max_api_requests_per_minute=500,
            max_concurrent_executions=10,
        )

    if (
        tier
        == TenantTier.PREMIUM
    ):
        return TenantQuotas(
            max_projects=250,
            max_users=500,
            max_agents=100,
            max_workflows=1000,
            max_monthly_tokens=10000000,
            max_storage_gb=1000,
            max_api_requests_per_minute=2500,
            max_concurrent_executions=100,
        )

    return TenantQuotas(
        max_projects=5000,
        max_users=10000,
        max_agents=1000,
        max_workflows=10000,
        max_monthly_tokens=100000000,
        max_storage_gb=10000,
        max_api_requests_per_minute=10000,
        max_concurrent_executions=1000,
    )


=====================================================
# FACTORIES
=====================================================


def create_tenant_usage(
) -> TenantUsage:
    return TenantUsage(
        current_projects=0,
        current_users=0,
        current_agents=0,
        current_workflows=0,
        current_monthly_tokens=0,
        current_storage_gb=0.0,
        current_api_requests_per_minute=0,
        current_concurrent_executions=0,
        updated_at=(
            datetime.now(
                UTC,
            )
        ),
    )


def create_tenant(
    organization_id: str,
    tenant_name: str,
    slug: str,
    owner_user_id: str,
    region: str,
    tier: TenantTier = (
        TenantTier.FREE
    ),
    isolation_mode: (
        TenantIsolationMode
    ) = (
        TenantIsolationMode.SHARED
    ),
    allowed_domains: (
        list[str]
        | None
    ) = None,
    enabled_features: (
        list[str]
        | None
    ) = None,
    tags: (
        list[str]
        | None
    ) = None,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
) -> Tenant:
    now = datetime.now(
        UTC,
    )

    return Tenant(
        tenant_id=str(
            uuid.uuid4(),
        ),
        organization_id=(
            organization_id
        ),
        tenant_name=(
            tenant_name
        ),
        slug=slug,
        owner_user_id=(
            owner_user_id
        ),
        status=(
            TenantStatus.PENDING
        ),
        tier=tier,
        isolation_mode=(
            isolation_mode
        ),
        region=region,
        quotas=(
            default_quotas_for_tier(
                tier,
            )
        ),
        usage=(
            create_tenant_usage()
        ),
        allowed_domains=(
            allowed_domains
            or []
        ),
        enabled_features=(
            enabled_features
            or []
        ),
        tags=tags or [],
        metadata=(
            metadata or {}
        ),
        created_at=now,
        updated_at=now,
    )