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
# PERMISSION ACTION
=====================================================


class PermissionAction(
    str,
    Enum,
):
    CREATE = "create"

    READ = "read"

    UPDATE = "update"

    DELETE = "delete"

    EXECUTE = "execute"

    APPROVE = "approve"

    DEPLOY = "deploy"

    ADMIN = "admin"


=====================================================
# PERMISSION RESOURCE
=====================================================


class PermissionResource(
    str,
    Enum,
):
    PROJECT = "project"

    AGENT = "agent"

    WORKFLOW = "workflow"

    DEPLOYMENT = "deployment"

    SANDBOX = "sandbox"

    AUDIT_LOG = "audit_log"

    POLICY = "policy"

    BILLING = "billing"

    TENANT = "tenant"

    ORGANIZATION = (
        "organization"
    )

    USER = "user"

    API_KEY = "api_key"


=====================================================
# PERMISSION EFFECT
=====================================================


class PermissionEffect(
    str,
    Enum,
):
    ALLOW = "allow"

    DENY = "deny"


=====================================================
# TENANT ROLE
=====================================================


class TenantRole(
    str,
    Enum,
):
    OWNER = "owner"

    ADMIN = "admin"

    DEVELOPER = "developer"

    OPERATOR = "operator"

    AUDITOR = "auditor"

    VIEWER = "viewer"


=====================================================
# TENANT PERMISSION
=====================================================


@dataclass(slots=True)
class TenantPermission:
    permission_id: str

    tenant_id: str

    role: TenantRole

    resource: (
        PermissionResource
    )

    action: PermissionAction

    effect: PermissionEffect

    created_by: str

    metadata: dict[str, Any]

    created_at: datetime

    expires_at: (
        datetime | None
    ) = None

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "permission_id": (
                self.permission_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "role": (
                self.role.value
            ),
            "resource": (
                self.resource.value
            ),
            "action": (
                self.action.value
            ),
            "effect": (
                self.effect.value
            ),
            "created_by": (
                self.created_by
            ),
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "expires_at": (
                self.expires_at.isoformat()
                if self.expires_at
                else None
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "permission_id": (
                self.permission_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "role": (
                self.role.value
            ),
            "resource": (
                self.resource.value
            ),
            "action": (
                self.action.value
            ),
            "effect": (
                self.effect.value
            ),
        }

    =================================================
    # VALIDATION
    =================================================

    def is_allowed(
        self,
    ) -> bool:
        return (
            self.effect
            == PermissionEffect.ALLOW
        )

    def is_denied(
        self,
    ) -> bool:
        return (
            self.effect
            == PermissionEffect.DENY
        )

    def is_expired(
        self,
    ) -> bool:
        if self.expires_at is None:
            return False

        return (
            datetime.now(
                UTC,
            )
            >= self.expires_at
        )

    def matches(
        self,
        resource: (
            PermissionResource
        ),
        action: (
            PermissionAction
        ),
    ) -> bool:
        return (
            self.resource
            == resource
            and self.action
            == action
        )


=====================================================
# ROLE DEFAULTS
=====================================================


def default_permissions_for_role(
    tenant_id: str,
    role: TenantRole,
    created_by: str,
) -> list[
    TenantPermission
]:
    permissions = []

    def allow(
        resource: (
            PermissionResource
        ),
        action: (
            PermissionAction
        ),
    ) -> TenantPermission:
        return (
            create_tenant_permission(
                tenant_id=tenant_id,
                role=role,
                resource=resource,
                action=action,
                effect=(
                    PermissionEffect.ALLOW
                ),
                created_by=(
                    created_by
                ),
            )
        )

    if role == TenantRole.OWNER:
        for resource in (
            PermissionResource
        ):
            for action in (
                PermissionAction
            ):
                permissions.append(
                    allow(
                        resource,
                        action,
                    )
                )

        return permissions

    if role == TenantRole.ADMIN:
        admin_resources = [
            PermissionResource.PROJECT,
            PermissionResource.AGENT,
            PermissionResource.WORKFLOW,
            PermissionResource.DEPLOYMENT,
            PermissionResource.USER,
            PermissionResource.API_KEY,
        ]

        for resource in (
            admin_resources
        ):
            for action in [
                PermissionAction.CREATE,
                PermissionAction.READ,
                PermissionAction.UPDATE,
                PermissionAction.DELETE,
                PermissionAction.EXECUTE,
            ]:
                permissions.append(
                    allow(
                        resource,
                        action,
                    )
                )

        permissions.append(
            allow(
                PermissionResource.DEPLOYMENT,
                PermissionAction.DEPLOY,
            )
        )

        return permissions

    if role == TenantRole.DEVELOPER:
        developer_resources = [
            PermissionResource.PROJECT,
            PermissionResource.AGENT,
            PermissionResource.WORKFLOW,
            PermissionResource.SANDBOX,
        ]

        for resource in (
            developer_resources
        ):
            for action in [
                PermissionAction.CREATE,
                PermissionAction.READ,
                PermissionAction.UPDATE,
                PermissionAction.EXECUTE,
            ]:
                permissions.append(
                    allow(
                        resource,
                        action,
                    )
                )

        return permissions

    if role == TenantRole.OPERATOR:
        operator_resources = [
            PermissionResource.DEPLOYMENT,
            PermissionResource.WORKFLOW,
            PermissionResource.AUDIT_LOG,
        ]

        for resource in (
            operator_resources
        ):
            for action in [
                PermissionAction.READ,
                PermissionAction.EXECUTE,
            ]:
                permissions.append(
                    allow(
                        resource,
                        action,
                    )
                )

        permissions.append(
            allow(
                PermissionResource.DEPLOYMENT,
                PermissionAction.DEPLOY,
            )
        )

        return permissions

    if role == TenantRole.AUDITOR:
        auditor_resources = [
            PermissionResource.AUDIT_LOG,
            PermissionResource.POLICY,
            PermissionResource.DEPLOYMENT,
        ]

        for resource in (
            auditor_resources
        ):
            permissions.append(
                allow(
                    resource,
                    PermissionAction.READ,
                )
            )

        return permissions

    viewer_resources = [
        PermissionResource.PROJECT,
        PermissionResource.WORKFLOW,
        PermissionResource.DEPLOYMENT,
    ]

    for resource in (
        viewer_resources
    ):
        permissions.append(
            allow(
                resource,
                PermissionAction.READ,
            )
        )

    return permissions


=====================================================
# FACTORIES
=====================================================


def create_tenant_permission(
    tenant_id: str,
    role: TenantRole,
    resource: (
        PermissionResource
    ),
    action: PermissionAction,
    effect: PermissionEffect,
    created_by: str,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
    expires_at: (
        datetime | None
    ) = None,
) -> TenantPermission:
    return TenantPermission(
        permission_id=str(
            uuid.uuid4(),
        ),
        tenant_id=tenant_id,
        role=role,
        resource=resource,
        action=action,
        effect=effect,
        created_by=created_by,
        metadata=(
            metadata or {}
        ),
        created_at=(
            datetime.now(
                UTC,
            )
        ),
        expires_at=expires_at,
    )