from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# DOMAIN IMPORTS
=====================================================

from domain.Organization import (
    Organization,
)
from domain.Organization import (
    OrganizationPlan,
)
from domain.Organization import (
    create_organization,
)

from domain.Tenant import (
    Tenant,
)
from domain.Tenant import (
    TenantIsolationMode,
)
from domain.Tenant import (
    TenantTier,
)
from domain.Tenant import (
    create_tenant,
)

from domain.TenantPermission import (
    TenantPermission,
)
from domain.TenantPermission import (
    TenantRole,
)
from domain.TenantPermission import (
    default_permissions_for_role,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# PROVISION ORGANIZATION REQUEST
=====================================================


@dataclass(slots=True)
class ProvisionOrganizationRequest:
    organization_name: str

    organization_slug: str

    owner_user_id: str

    owner_email: str

    region: str

    plan: OrganizationPlan

    tenant_tier: TenantTier

    isolation_mode: (
        TenantIsolationMode
    )

    allowed_domains: list[str]

    enabled_features: list[str]

    tags: list[str]

    metadata: dict[str, Any]

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "organization_name": (
                self.organization_name
            ),
            "organization_slug": (
                self.organization_slug
            ),
            "owner_user_id": (
                self.owner_user_id
            ),
            "plan": (
                self.plan.value
            ),
            "tenant_tier": (
                self.tenant_tier.value
            ),
            "region": (
                self.region
            ),
        }


=====================================================
# PROVISION ORGANIZATION RESPONSE
=====================================================


@dataclass(slots=True)
class ProvisionOrganizationResponse:
    organization: Organization

    tenant: Tenant

    permissions: list[
        TenantPermission
    ]

    provisioned_at: datetime

    metadata: dict[str, Any]

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "organization": (
                self.organization.serialize()
            ),
            "tenant": (
                self.tenant.serialize()
            ),
            "permissions": [
                permission.serialize()
                for permission in (
                    self.permissions
                )
            ],
            "provisioned_at": (
                self.provisioned_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# ORGANIZATION PROVISIONER
=====================================================


@dataclass(slots=True)
class OrganizationProvisioner:
    auto_activate: bool = True

    create_default_permissions: (
        bool
    ) = True

    =================================================
    # PROVISION OPERATIONS
    =================================================

    async def provision(
        self,
        request: (
            ProvisionOrganizationRequest
        ),
    ) -> (
        ProvisionOrganizationResponse
    ):
        logger.info(
            "organization_provisioning_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        organization = (
            create_organization(
                organization_name=(
                    request.organization_name
                ),
                slug=(
                    request.organization_slug
                ),
                owner_user_id=(
                    request.owner_user_id
                ),
                billing_email=(
                    request.owner_email
                ),
                plan=request.plan,
                allowed_domains=(
                    request.allowed_domains
                ),
                tags=request.tags,
                metadata={
                    **request.metadata,
                    "region": (
                        request.region
                    ),
                },
            )
        )

        tenant = create_tenant(
            organization_id=(
                organization.organization_id
            ),
            tenant_name=(
                request.organization_name
            ),
            slug=(
                request.organization_slug
            ),
            owner_user_id=(
                request.owner_user_id
            ),
            region=request.region,
            tier=(
                request.tenant_tier
            ),
            isolation_mode=(
                request.isolation_mode
            ),
            allowed_domains=(
                request.allowed_domains
            ),
            enabled_features=(
                request.enabled_features
            ),
            tags=request.tags,
            metadata={
                **request.metadata,
                "organization_id": (
                    organization.organization_id
                ),
            },
        )

        if self.auto_activate:
            organization.activate()

            tenant.activate()

        permissions = []

        if (
            self.create_default_permissions
        ):
            permissions = (
                default_permissions_for_role(
                    tenant_id=(
                        tenant.tenant_id
                    ),
                    role=(
                        TenantRole.OWNER
                    ),
                    created_by=(
                        request.owner_user_id
                    ),
                )
            )

        logger.info(
            "organization_provisioning_completed",
            extra={
                "organization_id": (
                    organization.organization_id
                ),
                "tenant_id": (
                    tenant.tenant_id
                ),
                "permission_count": len(
                    permissions,
                ),
            },
        )

        return (
            ProvisionOrganizationResponse(
                organization=(
                    organization
                ),
                tenant=tenant,
                permissions=(
                    permissions
                ),
                provisioned_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "auto_activate": (
                        self.auto_activate
                    ),
                    "default_permissions_created": (
                        self.create_default_permissions
                    ),
                },
            )
        )

    =================================================
    # VALIDATION
    =================================================

    async def validate_request(
        self,
        request: (
            ProvisionOrganizationRequest
        ),
    ) -> dict[str, Any]:
        logger.info(
            "organization_provision_validation_started",
            extra={
                "organization_slug": (
                    request.organization_slug
                ),
            },
        )

        validation_errors = []

        if (
            len(
                request.organization_name.strip(),
            )
            < 3
        ):
            validation_errors.append(
                (
                    "organization_name_must_be_at_least_3_characters"
                )
            )

        if (
            len(
                request.organization_slug.strip(),
            )
            < 3
        ):
            validation_errors.append(
                (
                    "organization_slug_must_be_at_least_3_characters"
                )
            )

        if " " in (
            request.organization_slug
        ):
            validation_errors.append(
                (
                    "organization_slug_must_not_contain_spaces"
                )
            )

        if "@" not in (
            request.owner_email
        ):
            validation_errors.append(
                "owner_email_invalid"
            )

        validation_result = {
            "valid": (
                len(
                    validation_errors,
                )
                == 0
            ),
            "errors": (
                validation_errors
            ),
            "validated_at": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

        logger.info(
            "organization_provision_validation_completed",
            extra={
                "validation_result": (
                    validation_result
                ),
            },
        )

        return validation_result

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "organization_provisioner"
            ),
            "auto_activate": (
                self.auto_activate
            ),
            "create_default_permissions": (
                self.create_default_permissions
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


def create_organization_provisioner(
    auto_activate: bool = True,
    create_default_permissions: bool = True,
) -> OrganizationProvisioner:
    return OrganizationProvisioner(
        auto_activate=(
            auto_activate
        ),
        create_default_permissions=(
            create_default_permissions
        ),
    )