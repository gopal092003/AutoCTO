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
# =====================================================

import yaml

=====================================================
# DOMAIN IMPORTS
# =====================================================

from src.domain.TenantPermission import (
    PermissionAction,
)
from src.domain.TenantPermission import (
    PermissionEffect,
)
from src.domain.TenantPermission import (
    PermissionResource,
)
from src.domain.TenantPermission import (
    TenantPermission,
)
from src.domain.TenantPermission import (
    TenantRole,
)

=====================================================
# LOGGER
# =====================================================

logger = logging.getLogger(__name__)

=====================================================
# RBAC DECISION
# =====================================================


@dataclass(slots=True)
class RbacDecision:
    allowed: bool

    tenant_id: str

    role: TenantRole

    resource: (
        PermissionResource
    )

    action: PermissionAction

    matched_permission: (
        TenantPermission | None
    )

    evaluated_at: datetime

    reason: str

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "allowed": (
                self.allowed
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
            "matched_permission": (
                self.matched_permission.serialize()
                if (
                    self.matched_permission
                )
                else None
            ),
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
            "reason": (
                self.reason
            ),
            "metadata": (
                self.metadata
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "allowed": (
                self.allowed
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
        }


=====================================================
# RBAC ENGINE
# =====================================================


@dataclass(slots=True)
class RbacEngine:
    permission_matrix_path: Path

    permission_cache: dict[
        str,
        Any,
    ] | None = None

    evaluation_lock: (
        asyncio.Lock | None
    ) = None

    audit_decisions: bool = True

    def __post_init__(
        self,
    ) -> None:
        if (
            self.permission_cache
            is None
        ):
            self.permission_cache = {}

        if (
            self.evaluation_lock
            is None
        ):
            self.evaluation_lock = (
                asyncio.Lock()
            )

    =================================================
    # MATRIX OPERATIONS
    =================================================

    async def load_permission_matrix(
        self,
    ) -> dict[str, Any]:
        logger.info(
            "rbac_permission_matrix_load_started",
            extra={
                "path": str(
                    self.permission_matrix_path,
                ),
            },
        )

        cache_key = str(
            self.permission_matrix_path,
        )

        if (
            cache_key
            in self.permission_cache
        ):
            return self.permission_cache[
                cache_key
            ]

        if not (
            self.permission_matrix_path.exists()
        ):
            raise FileNotFoundError(
                (
                    "permission_matrix_not_found:"
                    f"{self.permission_matrix_path}"
                )
            )

        async with (
            self.evaluation_lock
        ):
            with open(
                self.permission_matrix_path,
                mode="r",
                encoding="utf-8",
            ) as file:
                matrix = yaml.safe_load(
                    file,
                )

            self.permission_cache[
                cache_key
            ] = matrix

        logger.info(
            "rbac_permission_matrix_load_completed",
        )

        return matrix

    async def reload_permission_matrix(
        self,
    ) -> dict[str, Any]:
        cache_key = str(
            self.permission_matrix_path,
        )

        self.permission_cache.pop(
            cache_key,
            None,
        )

        return (
            await self.load_permission_matrix()
        )

    =================================================
    # AUTHORIZATION OPERATIONS
    =================================================

    async def authorize(
        self,
        tenant_id: str,
        role: TenantRole,
        resource: (
            PermissionResource
        ),
        action: PermissionAction,
        permissions: list[
            TenantPermission
        ],
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> RbacDecision:
        logger.info(
            "rbac_authorization_started",
            extra={
                "tenant_id": (
                    tenant_id
                ),
                "role": (
                    role.value
                ),
                "resource": (
                    resource.value
                ),
                "action": (
                    action.value
                ),
            },
        )

        matrix = (
            await self.load_permission_matrix()
        )

        matched_permission = (
            await self._match_permission(
                role=role,
                resource=resource,
                action=action,
                permissions=permissions,
            )
        )

        if (
            matched_permission
            is not None
            and matched_permission.is_expired()
        ):
            matched_permission = None

        if (
            matched_permission
            and matched_permission.effect
            == PermissionEffect.ALLOW
        ):
            allowed = True

            reason = (
                "permission_granted"
            )

        else:
            allowed = False

            reason = (
                "permission_denied"
            )

        role_matrix = (
            matrix.get(
                "roles",
                {},
            ).get(
                role.value,
                {},
            )
        )

        if not (
            await self._matrix_allows(
                role_matrix=role_matrix,
                resource=resource,
                action=action,
            )
        ):
            allowed = False

            reason = (
                "permission_not_allowed_by_matrix"
            )

        decision = RbacDecision(
            allowed=allowed,
            tenant_id=tenant_id,
            role=role,
            resource=resource,
            action=action,
            matched_permission=(
                matched_permission
            ),
            evaluated_at=(
                datetime.now(
                    UTC,
                )
            ),
            reason=reason,
            metadata=(
                metadata or {}
            ),
        )

        if self.audit_decisions:
            logger.info(
                "rbac_authorization_completed",
                extra={
                    "decision": (
                        decision.snapshot()
                    ),
                },
            )

        return decision

    =================================================
    # ROLE OPERATIONS
    =================================================

    async def role_permissions(
        self,
        role: TenantRole,
    ) -> dict[str, Any]:
        matrix = (
            await self.load_permission_matrix()
        )

        return (
            matrix.get(
                "roles",
                {},
            ).get(
                role.value,
                {},
            )
        )

    async def allowed_actions(
        self,
        role: TenantRole,
        resource: (
            PermissionResource
        ),
    ) -> list[str]:
        permissions = (
            await self.role_permissions(
                role,
            )
        )

        return (
            permissions.get(
                "permissions",
                {},
            ).get(
                resource.value,
                [],
            )
        )

    =================================================
    # POLICY VALIDATION
    =================================================

    async def validate_permission(
        self,
        permission: (
            TenantPermission
        ),
    ) -> dict[str, Any]:
        matrix = (
            await self.load_permission_matrix()
        )

        role_matrix = (
            matrix.get(
                "roles",
                {},
            ).get(
                permission.role.value,
                {},
            )
        )

        allowed_resources = (
            role_matrix.get(
                "permissions",
                {},
            )
        )

        errors = []

        if (
            permission.resource.value
            not in allowed_resources
        ):
            errors.append(
                (
                    "resource_not_allowed_for_role"
                )
            )

        else:
            allowed_actions = (
                allowed_resources.get(
                    permission.resource.value,
                    [],
                )
            )

            if (
                permission.action.value
                not in allowed_actions
            ):
                errors.append(
                    (
                        "action_not_allowed_for_role"
                    )
                )

        return {
            "valid": (
                len(errors) == 0
            ),
            "errors": errors,
            "validated_at": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        matrix = (
            await self.load_permission_matrix()
        )

        return {
            "service": (
                "rbac_engine"
            ),
            "permission_matrix_version": (
                matrix.get(
                    "version",
                )
            ),
            "audit_decisions": (
                self.audit_decisions
            ),
            "cached_matrices": list(
                self.permission_cache.keys()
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

    async def _match_permission(
        self,
        role: TenantRole,
        resource: (
            PermissionResource
        ),
        action: PermissionAction,
        permissions: list[
            TenantPermission
        ],
    ) -> (
        TenantPermission | None
    ):
        for permission in (
            permissions
        ):
            if (
                permission.role
                != role
            ):
                continue

            if (
                permission.matches(
                    resource=resource,
                    action=action,
                )
            ):
                return permission

        return None

    async def _matrix_allows(
        self,
        role_matrix: dict[
            str,
            Any,
        ],
        resource: (
            PermissionResource
        ),
        action: PermissionAction,
    ) -> bool:
        permissions = (
            role_matrix.get(
                "permissions",
                {},
            )
        )

        allowed_actions = (
            permissions.get(
                resource.value,
                [],
            )
        )

        return (
            action.value
            in allowed_actions
        )


=====================================================
# FACTORY
# =====================================================


def create_rbac_engine(
    permission_matrix_path: str,
    audit_decisions: bool = True,
) -> RbacEngine:
    return RbacEngine(
        permission_matrix_path=Path(
            permission_matrix_path,
        ),
        audit_decisions=(
            audit_decisions
        ),
    )