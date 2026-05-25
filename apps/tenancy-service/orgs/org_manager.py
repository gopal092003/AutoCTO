from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# DOMAIN IMPORTS
=====================================================

from src.domain.Organization import (
    Organization,
)
from src.domain.Organization import (
    OrganizationPlan,
)
from src.domain.Organization import (
    OrganizationStatus,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ORGANIZATION MANAGER
=====================================================


@dataclass(slots=True)
class OrganizationManager:
    organizations: dict[
        str,
        Organization
    ] | None = None

    organization_slug_index: dict[
        str,
        str,
    ] | None = None

    owner_index: dict[
        str,
        list[str],
    ] | None = None

    manager_lock: (
        asyncio.Lock | None
    ) = None

    def __post_init__(
        self,
    ) -> None:
        if (
            self.organizations
            is None
        ):
            self.organizations = {}

        if (
            self.organization_slug_index
            is None
        ):
            self.organization_slug_index = (
                {}
            )

        if (
            self.owner_index
            is None
        ):
            self.owner_index = {}

        if (
            self.manager_lock
            is None
        ):
            self.manager_lock = (
                asyncio.Lock()
            )

    =================================================
    # ORGANIZATION OPERATIONS
    =================================================

    async def create_organization(
        self,
        organization: Organization,
    ) -> Organization:
        logger.info(
            "organization_manager_create_started",
            extra={
                "organization_id": (
                    organization.organization_id
                ),
                "slug": (
                    organization.slug
                ),
            },
        )

        async with self.manager_lock:
            await self._validate_unique_slug(
                organization.slug,
            )

            self.organizations[
                organization.organization_id
            ] = organization

            self.organization_slug_index[
                organization.slug
            ] = (
                organization.organization_id
            )

            owner_organizations = (
                self.owner_index.get(
                    organization.owner_user_id,
                    [],
                )
            )

            owner_organizations.append(
                organization.organization_id,
            )

            self.owner_index[
                organization.owner_user_id
            ] = owner_organizations

        logger.info(
            "organization_manager_create_completed",
            extra={
                "organization": (
                    organization.snapshot()
                ),
            },
        )

        return organization

    async def get_organization(
        self,
        organization_id: str,
    ) -> (
        Organization | None
    ):
        return (
            self.organizations.get(
                organization_id,
            )
        )

    async def get_organization_by_slug(
        self,
        slug: str,
    ) -> (
        Organization | None
    ):
        organization_id = (
            self.organization_slug_index.get(
                slug,
            )
        )

        if organization_id is None:
            return None

        return (
            self.organizations.get(
                organization_id,
            )
        )

    async def list_organizations(
        self,
    ) -> list[Organization]:
        return sorted(
            self.organizations.values(),
            key=lambda organization: (
                organization.created_at
            ),
        )

    async def list_organizations_by_owner(
        self,
        owner_user_id: str,
    ) -> list[Organization]:
        organization_ids = (
            self.owner_index.get(
                owner_user_id,
                [],
            )
        )

        organizations = []

        for organization_id in (
            organization_ids
        ):
            organization = (
                self.organizations.get(
                    organization_id,
                )
            )

            if organization:
                organizations.append(
                    organization,
                )

        return organizations

    =================================================
    # STATUS OPERATIONS
    =================================================

    async def activate_organization(
        self,
        organization_id: str,
    ) -> Organization:
        organization = (
            await self._require_organization(
                organization_id,
            )
        )

        organization.activate()

        logger.info(
            "organization_manager_activate_completed",
            extra={
                "organization": (
                    organization.snapshot()
                ),
            },
        )

        return organization

    async def suspend_organization(
        self,
        organization_id: str,
    ) -> Organization:
        organization = (
            await self._require_organization(
                organization_id,
            )
        )

        organization.suspend()

        logger.info(
            "organization_manager_suspend_completed",
            extra={
                "organization": (
                    organization.snapshot()
                ),
            },
        )

        return organization

    async def archive_organization(
        self,
        organization_id: str,
    ) -> Organization:
        organization = (
            await self._require_organization(
                organization_id,
            )
        )

        organization.archive()

        logger.info(
            "organization_manager_archive_completed",
            extra={
                "organization": (
                    organization.snapshot()
                ),
            },
        )

        return organization

    =================================================
    # PLAN OPERATIONS
    =================================================

    async def upgrade_plan(
        self,
        organization_id: str,
        plan: OrganizationPlan,
    ) -> Organization:
        from src.domain.Organization import (
            default_limits_for_plan,
        )

        organization = (
            await self._require_organization(
                organization_id,
            )
        )

        organization.upgrade_plan(
            plan=plan,
            limits=(
                default_limits_for_plan(
                    plan,
                )
            ),
        )

        logger.info(
            "organization_manager_plan_upgrade_completed",
            extra={
                "organization_id": (
                    organization.organization_id
                ),
                "plan": (
                    plan.value
                ),
            },
        )

        return organization

    =================================================
    # DOMAIN OPERATIONS
    =================================================

    async def add_allowed_domain(
        self,
        organization_id: str,
        domain: str,
    ) -> Organization:
        organization = (
            await self._require_organization(
                organization_id,
            )
        )

        organization.add_allowed_domain(
            domain,
        )

        logger.info(
            "organization_manager_domain_added",
            extra={
                "organization_id": (
                    organization.organization_id
                ),
                "domain": domain,
            },
        )

        return organization

    async def remove_allowed_domain(
        self,
        organization_id: str,
        domain: str,
    ) -> Organization:
        organization = (
            await self._require_organization(
                organization_id,
            )
        )

        organization.remove_allowed_domain(
            domain,
        )

        logger.info(
            "organization_manager_domain_removed",
            extra={
                "organization_id": (
                    organization.organization_id
                ),
                "domain": domain,
            },
        )

        return organization

    =================================================
    # SEARCH OPERATIONS
    =================================================

    async def search_organizations(
        self,
        query: str,
    ) -> list[Organization]:
        normalized_query = (
            query.strip().lower()
        )

        matched = []

        for organization in (
            self.organizations.values()
        ):
            if (
                normalized_query
                in organization.organization_name.lower()
            ):
                matched.append(
                    organization,
                )

                continue

            if (
                normalized_query
                in organization.slug.lower()
            ):
                matched.append(
                    organization,
                )

                continue

            if any(
                normalized_query
                in tag.lower()
                for tag in (
                    organization.tags
                )
            ):
                matched.append(
                    organization,
                )

        return matched

    async def organizations_by_status(
        self,
        status: (
            OrganizationStatus
        ),
    ) -> list[Organization]:
        return [
            organization
            for organization in (
                self.organizations.values()
            )
            if (
                organization.status
                == status
            )
        ]

    =================================================
    # METRICS
    =================================================

    async def metrics(
        self,
    ) -> dict[str, Any]:
        organizations = list(
            self.organizations.values()
        )

        active_count = len(
            [
                organization
                for organization in (
                    organizations
                )
                if (
                    organization.status
                    == OrganizationStatus.ACTIVE
                )
            ]
        )

        suspended_count = len(
            [
                organization
                for organization in (
                    organizations
                )
                if (
                    organization.status
                    == OrganizationStatus.SUSPENDED
                )
            ]
        )

        archived_count = len(
            [
                organization
                for organization in (
                    organizations
                )
                if (
                    organization.status
                    == OrganizationStatus.ARCHIVED
                )
            ]
        )

        return {
            "organization_count": len(
                organizations,
            ),
            "active_count": (
                active_count
            ),
            "suspended_count": (
                suspended_count
            ),
            "archived_count": (
                archived_count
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
                "organization_manager"
            ),
            "metrics": metrics,
            "organization_ids": list(
                self.organizations.keys()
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

    async def _validate_unique_slug(
        self,
        slug: str,
    ) -> None:
        if (
            slug
            in self.organization_slug_index
        ):
            raise ValueError(
                (
                    "organization_slug_already_exists:"
                    f"{slug}"
                )
            )

    async def _require_organization(
        self,
        organization_id: str,
    ) -> Organization:
        organization = (
            self.organizations.get(
                organization_id,
            )
        )

        if organization is None:
            raise ValueError(
                (
                    "organization_not_found:"
                    f"{organization_id}"
                )
            )

        return organization


=====================================================
# FACTORY
=====================================================


def create_organization_manager(
) -> OrganizationManager:
    return OrganizationManager()