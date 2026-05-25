from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import hashlib
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

=====================================================
# DOMAIN IMPORTS
=====================================================

from src.domain.Tenant import (
    Tenant,
)
from src.domain.Tenant import (
    TenantIsolationMode,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# DATA FENCE STATUS
=====================================================


class DataFenceStatus(
    str,
    Enum,
):
    INITIALIZING = "initializing"

    ACTIVE = "active"

    DEGRADED = "degraded"

    FAILED = "failed"

    TERMINATED = "terminated"


=====================================================
# DATA ACCESS POLICY
=====================================================


class DataAccessPolicy(
    str,
    Enum,
):
    STRICT = "strict"

    SCOPED = "scoped"

    SHARED = "shared"

    AUDITED = "audited"


=====================================================
# DATA CLASSIFICATION
=====================================================


class DataClassification(
    str,
    Enum,
):
    PUBLIC = "public"

    INTERNAL = "internal"

    CONFIDENTIAL = (
        "confidential"
    )

    RESTRICTED = "restricted"


=====================================================
# DATA FENCE PROFILE
=====================================================


@dataclass(slots=True)
class DataFenceProfile:
    fence_id: str

    tenant_id: str

    organization_id: str

    isolation_mode: (
        TenantIsolationMode
    )

    access_policy: (
        DataAccessPolicy
    )

    classification: (
        DataClassification
    )

    storage_prefix: str

    encryption_key_id: str

    allowed_regions: list[str]

    allowed_services: list[str]

    denied_services: list[str]

    metadata: dict[str, Any]

    status: DataFenceStatus

    created_at: datetime

    updated_at: datetime

    terminated_at: (
        datetime | None
    ) = None

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "fence_id": (
                self.fence_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "isolation_mode": (
                self.isolation_mode.value
            ),
            "access_policy": (
                self.access_policy.value
            ),
            "classification": (
                self.classification.value
            ),
            "storage_prefix": (
                self.storage_prefix
            ),
            "encryption_key_id": (
                self.encryption_key_id
            ),
            "allowed_regions": (
                self.allowed_regions
            ),
            "allowed_services": (
                self.allowed_services
            ),
            "denied_services": (
                self.denied_services
            ),
            "metadata": (
                self.metadata
            ),
            "status": (
                self.status.value
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "terminated_at": (
                self.terminated_at.isoformat()
                if self.terminated_at
                else None
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "fence_id": (
                self.fence_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "access_policy": (
                self.access_policy.value
            ),
            "classification": (
                self.classification.value
            ),
            "status": (
                self.status.value
            ),
        }

    =================================================
    # STATUS OPERATIONS
    =================================================

    def activate(
        self,
    ) -> None:
        self.status = (
            DataFenceStatus.ACTIVE
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def degrade(
        self,
    ) -> None:
        self.status = (
            DataFenceStatus.DEGRADED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def fail(
        self,
    ) -> None:
        self.status = (
            DataFenceStatus.FAILED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def terminate(
        self,
    ) -> None:
        self.status = (
            DataFenceStatus.TERMINATED
        )

        self.terminated_at = (
            datetime.now(
                UTC,
            )
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )


=====================================================
# DATA ACCESS DECISION
=====================================================


@dataclass(slots=True)
class DataAccessDecision:
    tenant_id: str

    resource: str

    action: str

    allowed: bool

    reason: str

    evaluated_at: datetime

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
            "action": (
                self.action
            ),
            "allowed": (
                self.allowed
            ),
            "reason": (
                self.reason
            ),
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# DATA FENCE MANAGER
=====================================================


@dataclass(slots=True)
class DataFenceManager:
    active_fences: dict[
        str,
        DataFenceProfile
    ] | None = None

    fence_lock: (
        asyncio.Lock | None
    ) = None

    def __post_init__(
        self,
    ) -> None:
        if (
            self.active_fences
            is None
        ):
            self.active_fences = {}

        if (
            self.fence_lock
            is None
        ):
            self.fence_lock = (
                asyncio.Lock()
            )

    =================================================
    # FENCE OPERATIONS
    =================================================

    async def provision_fence(
        self,
        tenant: Tenant,
    ) -> DataFenceProfile:
        logger.info(
            "data_fence_provision_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
            },
        )

        async with (
            self.fence_lock
        ):
            profile = (
                DataFenceProfile(
                    fence_id=(
                        self._build_fence_id(
                            tenant,
                        )
                    ),
                    tenant_id=(
                        tenant.tenant_id
                    ),
                    organization_id=(
                        tenant.organization_id
                    ),
                    isolation_mode=(
                        tenant.isolation_mode
                    ),
                    access_policy=(
                        self._resolve_access_policy(
                            tenant,
                        )
                    ),
                    classification=(
                        self._resolve_classification(
                            tenant,
                        )
                    ),
                    storage_prefix=(
                        self._build_storage_prefix(
                            tenant,
                        )
                    ),
                    encryption_key_id=(
                        self._build_encryption_key_id(
                            tenant,
                        )
                    ),
                    allowed_regions=[
                        tenant.region,
                    ],
                    allowed_services=(
                        self._allowed_services(
                            tenant,
                        )
                    ),
                    denied_services=(
                        self._denied_services(
                            tenant,
                        )
                    ),
                    metadata={
                        "tenant_slug": (
                            tenant.slug
                        ),
                        "tenant_tier": (
                            tenant.tier.value
                        ),
                    },
                    status=(
                        DataFenceStatus.INITIALIZING
                    ),
                    created_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                    updated_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

            await self._apply_encryption(
                profile,
            )

            await self._apply_service_boundaries(
                profile,
            )

            await self._apply_storage_controls(
                profile,
            )

            profile.activate()

            self.active_fences[
                tenant.tenant_id
            ] = profile

        logger.info(
            "data_fence_provision_completed",
            extra={
                "profile": (
                    profile.snapshot()
                ),
            },
        )

        return profile

    async def evaluate_access(
        self,
        tenant_id: str,
        resource: str,
        action: str,
        region: str,
        service: str,
    ) -> (
        DataAccessDecision
    ):
        logger.info(
            "data_fence_access_evaluation_started",
            extra={
                "tenant_id": (
                    tenant_id
                ),
                "resource": (
                    resource
                ),
                "action": (
                    action
                ),
            },
        )

        profile = (
            self.active_fences.get(
                tenant_id,
            )
        )

        if profile is None:
            return DataAccessDecision(
                tenant_id=tenant_id,
                resource=resource,
                action=action,
                allowed=False,
                reason=(
                    "data_fence_not_found"
                ),
                evaluated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={},
            )

        if (
            region
            not in profile.allowed_regions
        ):
            return DataAccessDecision(
                tenant_id=tenant_id,
                resource=resource,
                action=action,
                allowed=False,
                reason=(
                    "region_not_allowed"
                ),
                evaluated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "requested_region": (
                        region
                    ),
                },
            )

        if (
            service
            in profile.denied_services
        ):
            return DataAccessDecision(
                tenant_id=tenant_id,
                resource=resource,
                action=action,
                allowed=False,
                reason=(
                    "service_denied"
                ),
                evaluated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "service": (
                        service
                    ),
                },
            )

        decision = (
            DataAccessDecision(
                tenant_id=tenant_id,
                resource=resource,
                action=action,
                allowed=True,
                reason=(
                    "access_allowed"
                ),
                evaluated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "service": (
                        service
                    ),
                    "classification": (
                        profile.classification.value
                    ),
                },
            )
        )

        logger.info(
            "data_fence_access_evaluation_completed",
            extra={
                "tenant_id": (
                    tenant_id
                ),
                "allowed": (
                    decision.allowed
                ),
            },
        )

        return decision

    async def terminate_fence(
        self,
        tenant_id: str,
    ) -> bool:
        logger.info(
            "data_fence_termination_started",
            extra={
                "tenant_id": (
                    tenant_id
                ),
            },
        )

        profile = (
            self.active_fences.get(
                tenant_id,
            )
        )

        if profile is None:
            return False

        profile.terminate()

        del self.active_fences[
            tenant_id
        ]

        logger.info(
            "data_fence_termination_completed",
            extra={
                "tenant_id": (
                    tenant_id
                ),
            },
        )

        return True

    async def get_fence(
        self,
        tenant_id: str,
    ) -> (
        DataFenceProfile | None
    ):
        return (
            self.active_fences.get(
                tenant_id,
            )
        )

    async def list_fences(
        self,
    ) -> list[
        DataFenceProfile
    ]:
        return list(
            self.active_fences.values()
        )

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        active_count = len(
            [
                fence
                for fence in (
                    self.active_fences.values()
                )
                if (
                    fence.status
                    == DataFenceStatus.ACTIVE
                )
            ]
        )

        return {
            "service": (
                "data_fence_manager"
            ),
            "active_fence_count": (
                active_count
            ),
            "tenant_count": len(
                self.active_fences,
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

    async def _apply_encryption(
        self,
        profile: (
            DataFenceProfile
        ),
    ) -> None:
        logger.info(
            "data_fence_encryption_apply_started",
            extra={
                "tenant_id": (
                    profile.tenant_id
                ),
            },
        )

        await asyncio.sleep(
            0,
        )

    async def _apply_service_boundaries(
        self,
        profile: (
            DataFenceProfile
        ),
    ) -> None:
        logger.info(
            "data_fence_service_boundary_apply_started",
            extra={
                "tenant_id": (
                    profile.tenant_id
                ),
            },
        )

        await asyncio.sleep(
            0,
        )

    async def _apply_storage_controls(
        self,
        profile: (
            DataFenceProfile
        ),
    ) -> None:
        logger.info(
            "data_fence_storage_control_apply_started",
            extra={
                "tenant_id": (
                    profile.tenant_id
                ),
            },
        )

        await asyncio.sleep(
            0,
        )

    def _resolve_access_policy(
        self,
        tenant: Tenant,
    ) -> (
        DataAccessPolicy
    ):
        if (
            tenant.isolation_mode
            == TenantIsolationMode.DEDICATED
        ):
            return (
                DataAccessPolicy.STRICT
            )

        if (
            tenant.isolation_mode
            == TenantIsolationMode.HYBRID
        ):
            return (
                DataAccessPolicy.SCOPED
            )

        return (
            DataAccessPolicy.AUDITED
        )

    def _resolve_classification(
        self,
        tenant: Tenant,
    ) -> (
        DataClassification
    ):
        if (
            tenant.isolation_mode
            == TenantIsolationMode.DEDICATED
        ):
            return (
                DataClassification.RESTRICTED
            )

        if (
            tenant.isolation_mode
            == TenantIsolationMode.HYBRID
        ):
            return (
                DataClassification.CONFIDENTIAL
            )

        return (
            DataClassification.INTERNAL
        )

    def _allowed_services(
        self,
        tenant: Tenant,
    ) -> list[str]:
        return [
            "deployment-service",
            "policy-engine",
            "audit-service",
            "sandbox-runtime",
            "workflow-engine",
        ]

    def _denied_services(
        self,
        tenant: Tenant,
    ) -> list[str]:
        if (
            tenant.isolation_mode
            == TenantIsolationMode.DEDICATED
        ):
            return [
                "shared-analytics",
                "shared-cache",
            ]

        return []

    def _build_fence_id(
        self,
        tenant: Tenant,
    ) -> str:
        digest = hashlib.sha256(
            tenant.tenant_id.encode(
                "utf-8",
            )
        ).hexdigest()[:16]

        return (
            f"fence-{digest}"
        )

    def _build_storage_prefix(
        self,
        tenant: Tenant,
    ) -> str:
        return (
            f"tenants/"
            f"{tenant.organization_id}/"
            f"{tenant.tenant_id}"
        )

    def _build_encryption_key_id(
        self,
        tenant: Tenant,
    ) -> str:
        digest = hashlib.sha256(
            tenant.organization_id.encode(
                "utf-8",
            )
        ).hexdigest()[:12]

        return (
            f"kms-{digest}"
        )


=====================================================
# FACTORY
=====================================================


def create_data_fence_manager(
) -> DataFenceManager:
    return (
        DataFenceManager()
    )