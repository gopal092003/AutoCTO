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
# ORGANIZATION STATUS
=====================================================


class OrganizationStatus(
    str,
    Enum,
):
    ACTIVE = "active"

    SUSPENDED = "suspended"

    PENDING = "pending"

    DISABLED = "disabled"

    ARCHIVED = "archived"


=====================================================
# ORGANIZATION PLAN
=====================================================


class OrganizationPlan(
    str,
    Enum,
):
    FREE = "free"

    STARTER = "starter"

    PRO = "pro"

    ENTERPRISE = "enterprise"


=====================================================
# ORGANIZATION LIMITS
=====================================================


@dataclass(slots=True)
class OrganizationLimits:
    max_projects: int

    max_users: int

    max_agents: int

    max_storage_gb: int

    max_monthly_executions: int

    api_rate_limit_per_minute: int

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
            "max_storage_gb": (
                self.max_storage_gb
            ),
            "max_monthly_executions": (
                self.max_monthly_executions
            ),
            "api_rate_limit_per_minute": (
                self.api_rate_limit_per_minute
            ),
        }


=====================================================
# ORGANIZATION BILLING
=====================================================


@dataclass(slots=True)
class OrganizationBilling:
    billing_email: str

    stripe_customer_id: (
        str | None
    )

    subscription_id: (
        str | None
    )

    current_period_start: (
        datetime | None
    )

    current_period_end: (
        datetime | None
    )

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "billing_email": (
                self.billing_email
            ),
            "stripe_customer_id": (
                self.stripe_customer_id
            ),
            "subscription_id": (
                self.subscription_id
            ),
            "current_period_start": (
                self.current_period_start.isoformat()
                if (
                    self.current_period_start
                )
                else None
            ),
            "current_period_end": (
                self.current_period_end.isoformat()
                if (
                    self.current_period_end
                )
                else None
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# ORGANIZATION
=====================================================


@dataclass(slots=True)
class Organization:
    organization_id: str

    organization_name: str

    slug: str

    owner_user_id: str

    status: OrganizationStatus

    plan: OrganizationPlan

    limits: OrganizationLimits

    billing: OrganizationBilling

    allowed_domains: list[str]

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
            "organization_id": (
                self.organization_id
            ),
            "organization_name": (
                self.organization_name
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
            "plan": (
                self.plan.value
            ),
            "limits": (
                self.limits.serialize()
            ),
            "billing": (
                self.billing.serialize()
            ),
            "allowed_domains": (
                self.allowed_domains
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
            "organization_id": (
                self.organization_id
            ),
            "organization_name": (
                self.organization_name
            ),
            "status": (
                self.status.value
            ),
            "plan": (
                self.plan.value
            ),
        }

    =================================================
    # STATUS OPERATIONS
    =================================================

    def activate(
        self,
    ) -> None:
        self.status = (
            OrganizationStatus.ACTIVE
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
            OrganizationStatus.SUSPENDED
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
            OrganizationStatus.DISABLED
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
            OrganizationStatus.ARCHIVED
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
    # PLAN OPERATIONS
    =================================================

    def upgrade_plan(
        self,
        plan: OrganizationPlan,
        limits: (
            OrganizationLimits
        ),
    ) -> None:
        self.plan = plan

        self.limits = limits

        self.updated_at = (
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
            == OrganizationStatus.ACTIVE
        )

    def is_suspended(
        self,
    ) -> bool:
        return (
            self.status
            == OrganizationStatus.SUSPENDED
        )

    def can_create_project(
        self,
        current_project_count: int,
    ) -> bool:
        return (
            current_project_count
            < self.limits.max_projects
        )

    def can_add_user(
        self,
        current_user_count: int,
    ) -> bool:
        return (
            current_user_count
            < self.limits.max_users
        )

    =================================================
    # DOMAIN OPERATIONS
    =================================================

    def add_allowed_domain(
        self,
        domain: str,
    ) -> None:
        if (
            domain
            not in self.allowed_domains
        ):
            self.allowed_domains.append(
                domain,
            )

            self.updated_at = (
                datetime.now(
                    UTC,
                )
            )

    def remove_allowed_domain(
        self,
        domain: str,
    ) -> None:
        if (
            domain
            in self.allowed_domains
        ):
            self.allowed_domains.remove(
                domain,
            )

            self.updated_at = (
                datetime.now(
                    UTC,
                )
            )


=====================================================
# DEFAULT LIMITS
=====================================================


def default_limits_for_plan(
    plan: OrganizationPlan,
) -> OrganizationLimits:
    if (
        plan
        == OrganizationPlan.FREE
    ):
        return OrganizationLimits(
            max_projects=3,
            max_users=5,
            max_agents=2,
            max_storage_gb=5,
            max_monthly_executions=1000,
            api_rate_limit_per_minute=60,
        )

    if (
        plan
        == OrganizationPlan.STARTER
    ):
        return OrganizationLimits(
            max_projects=15,
            max_users=25,
            max_agents=10,
            max_storage_gb=50,
            max_monthly_executions=10000,
            api_rate_limit_per_minute=300,
        )

    if (
        plan
        == OrganizationPlan.PRO
    ):
        return OrganizationLimits(
            max_projects=100,
            max_users=250,
            max_agents=50,
            max_storage_gb=500,
            max_monthly_executions=100000,
            api_rate_limit_per_minute=1000,
        )

    return OrganizationLimits(
        max_projects=1000,
        max_users=5000,
        max_agents=500,
        max_storage_gb=5000,
        max_monthly_executions=1000000,
        api_rate_limit_per_minute=5000,
    )


=====================================================
# FACTORIES
=====================================================


def create_organization_billing(
    billing_email: str,
    stripe_customer_id: (
        str | None
    ) = None,
    subscription_id: (
        str | None
    ) = None,
    current_period_start: (
        datetime | None
    ) = None,
    current_period_end: (
        datetime | None
    ) = None,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
) -> OrganizationBilling:
    return OrganizationBilling(
        billing_email=billing_email,
        stripe_customer_id=(
            stripe_customer_id
        ),
        subscription_id=(
            subscription_id
        ),
        current_period_start=(
            current_period_start
        ),
        current_period_end=(
            current_period_end
        ),
        metadata=(
            metadata or {}
        ),
    )


def create_organization(
    organization_name: str,
    slug: str,
    owner_user_id: str,
    billing_email: str,
    plan: (
        OrganizationPlan
    ) = OrganizationPlan.FREE,
    allowed_domains: (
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
) -> Organization:
    now = datetime.now(
        UTC,
    )

    return Organization(
        organization_id=str(
            uuid.uuid4(),
        ),
        organization_name=(
            organization_name
        ),
        slug=slug,
        owner_user_id=(
            owner_user_id
        ),
        status=(
            OrganizationStatus.PENDING
        ),
        plan=plan,
        limits=(
            default_limits_for_plan(
                plan,
            )
        ),
        billing=(
            create_organization_billing(
                billing_email=(
                    billing_email
                ),
            )
        ),
        allowed_domains=(
            allowed_domains
            or []
        ),
        tags=tags or [],
        metadata=(
            metadata or {}
        ),
        created_at=now,
        updated_at=now,
    )