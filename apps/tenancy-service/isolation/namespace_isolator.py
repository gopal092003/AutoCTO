from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import re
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

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# NAMESPACE STATUS
=====================================================


class NamespaceStatus(
    str,
    Enum,
):
    PENDING = "pending"

    ACTIVE = "active"

    DEGRADED = "degraded"

    TERMINATED = "terminated"

    FAILED = "failed"


=====================================================
# NETWORK POLICY MODE
=====================================================


class NetworkPolicyMode(
    str,
    Enum,
):
    STRICT = "strict"

    STANDARD = "standard"

    PERMISSIVE = "permissive"


=====================================================
# NAMESPACE PROFILE
=====================================================


@dataclass(slots=True)
class NamespaceProfile:
    namespace: str

    tenant_id: str

    organization_id: str

    region: str

    status: NamespaceStatus

    network_policy_mode: (
        NetworkPolicyMode
    )

    labels: dict[str, str]

    annotations: dict[str, str]

    resource_quotas: dict[
        str,
        Any,
    ]

    metadata: dict[str, Any]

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
            "namespace": (
                self.namespace
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "region": (
                self.region
            ),
            "status": (
                self.status.value
            ),
            "network_policy_mode": (
                self.network_policy_mode.value
            ),
            "labels": (
                self.labels
            ),
            "annotations": (
                self.annotations
            ),
            "resource_quotas": (
                self.resource_quotas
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
            "namespace": (
                self.namespace
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "status": (
                self.status.value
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
            NamespaceStatus.ACTIVE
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
            NamespaceStatus.DEGRADED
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
            NamespaceStatus.FAILED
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
            NamespaceStatus.TERMINATED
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
# NAMESPACE ISOLATION RESULT
=====================================================


@dataclass(slots=True)
class NamespaceIsolationResult:
    tenant_id: str

    namespace: str

    success: bool

    network_policy_mode: (
        NetworkPolicyMode
    )

    isolated_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "namespace": (
                self.namespace
            ),
            "success": (
                self.success
            ),
            "network_policy_mode": (
                self.network_policy_mode.value
            ),
            "isolated_at": (
                self.isolated_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# NAMESPACE ISOLATOR
=====================================================


@dataclass(slots=True)
class NamespaceIsolator:
    namespaces: dict[
        str,
        NamespaceProfile
    ] | None = None

    isolation_lock: (
        asyncio.Lock | None
    ) = None

    default_network_policy_mode: (
        NetworkPolicyMode
    ) = (
        NetworkPolicyMode.STRICT
    )

    def __post_init__(
        self,
    ) -> None:
        if self.namespaces is None:
            self.namespaces = {}

        if (
            self.isolation_lock
            is None
        ):
            self.isolation_lock = (
                asyncio.Lock()
            )

    =================================================
    # ISOLATION OPERATIONS
    =================================================

    async def isolate_tenant(
        self,
        tenant: Tenant,
    ) -> (
        NamespaceIsolationResult
    ):
        logger.info(
            "namespace_isolation_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
                "tenant_slug": (
                    tenant.slug
                ),
            },
        )

        async with (
            self.isolation_lock
        ):
            namespace = (
                self._build_namespace(
                    tenant,
                )
            )

            labels = (
                self._build_labels(
                    tenant,
                )
            )

            annotations = (
                self._build_annotations(
                    tenant,
                )
            )

            resource_quotas = (
                self._build_resource_quotas(
                    tenant,
                )
            )

            profile = (
                NamespaceProfile(
                    namespace=namespace,
                    tenant_id=(
                        tenant.tenant_id
                    ),
                    organization_id=(
                        tenant.organization_id
                    ),
                    region=(
                        tenant.region
                    ),
                    status=(
                        NamespaceStatus.PENDING
                    ),
                    network_policy_mode=(
                        self.default_network_policy_mode
                    ),
                    labels=labels,
                    annotations=(
                        annotations
                    ),
                    resource_quotas=(
                        resource_quotas
                    ),
                    metadata={
                        "tenant_slug": (
                            tenant.slug
                        ),
                        "tenant_tier": (
                            tenant.tier.value
                        ),
                    },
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

            await self._apply_namespace(
                profile,
            )

            await self._apply_network_policies(
                profile,
            )

            await self._apply_resource_quotas(
                profile,
            )

            profile.activate()

            self.namespaces[
                tenant.tenant_id
            ] = profile

        result = (
            NamespaceIsolationResult(
                tenant_id=(
                    tenant.tenant_id
                ),
                namespace=(
                    profile.namespace
                ),
                success=True,
                network_policy_mode=(
                    profile.network_policy_mode
                ),
                isolated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "labels": (
                        profile.labels
                    ),
                    "resource_quotas": (
                        profile.resource_quotas
                    ),
                },
            )
        )

        logger.info(
            "namespace_isolation_completed",
            extra={
                "profile": (
                    profile.snapshot()
                ),
            },
        )

        return result

    async def terminate_namespace(
        self,
        tenant_id: str,
    ) -> bool:
        logger.info(
            "namespace_termination_started",
            extra={
                "tenant_id": (
                    tenant_id
                ),
            },
        )

        profile = (
            self.namespaces.get(
                tenant_id,
            )
        )

        if profile is None:
            return False

        profile.terminate()

        del self.namespaces[
            tenant_id
        ]

        logger.info(
            "namespace_termination_completed",
            extra={
                "tenant_id": (
                    tenant_id
                ),
            },
        )

        return True

    async def get_namespace(
        self,
        tenant_id: str,
    ) -> (
        NamespaceProfile | None
    ):
        return (
            self.namespaces.get(
                tenant_id,
            )
        )

    async def list_namespaces(
        self,
    ) -> list[NamespaceProfile]:
        return list(
            self.namespaces.values()
        )

    =================================================
    # POLICY OPERATIONS
    =================================================

    async def update_network_policy_mode(
        self,
        tenant_id: str,
        mode: NetworkPolicyMode,
    ) -> (
        NamespaceProfile
    ):
        profile = (
            self.namespaces.get(
                tenant_id,
            )
        )

        if profile is None:
            raise ValueError(
                (
                    "namespace_profile_not_found:"
                    f"{tenant_id}"
                )
            )

        profile.network_policy_mode = (
            mode
        )

        profile.updated_at = (
            datetime.now(
                UTC,
            )
        )

        logger.info(
            "namespace_network_policy_updated",
            extra={
                "tenant_id": (
                    tenant_id
                ),
                "mode": (
                    mode.value
                ),
            },
        )

        return profile

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        active_count = len(
            [
                namespace
                for namespace in (
                    self.namespaces.values()
                )
                if (
                    namespace.status
                    == NamespaceStatus.ACTIVE
                )
            ]
        )

        return {
            "service": (
                "namespace_isolator"
            ),
            "namespace_count": len(
                self.namespaces,
            ),
            "active_namespace_count": (
                active_count
            ),
            "default_network_policy_mode": (
                self.default_network_policy_mode.value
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

    async def _apply_namespace(
        self,
        profile: NamespaceProfile,
    ) -> None:
        logger.info(
            "namespace_apply_started",
            extra={
                "namespace": (
                    profile.namespace
                ),
            },
        )

        await asyncio.sleep(
            0,
        )

    async def _apply_network_policies(
        self,
        profile: NamespaceProfile,
    ) -> None:
        logger.info(
            "namespace_network_policy_apply_started",
            extra={
                "namespace": (
                    profile.namespace
                ),
                "mode": (
                    profile.network_policy_mode.value
                ),
            },
        )

        await asyncio.sleep(
            0,
        )

    async def _apply_resource_quotas(
        self,
        profile: NamespaceProfile,
    ) -> None:
        logger.info(
            "namespace_resource_quota_apply_started",
            extra={
                "namespace": (
                    profile.namespace
                ),
            },
        )

        await asyncio.sleep(
            0,
        )

    def _build_namespace(
        self,
        tenant: Tenant,
    ) -> str:
        normalized_slug = re.sub(
            r"[^a-z0-9-]",
            "-",
            tenant.slug.lower(),
        )

        normalized_slug = (
            normalized_slug.strip(
                "-",
            )
        )

        return (
            f"tenant-{normalized_slug}"
        )

    def _build_labels(
        self,
        tenant: Tenant,
    ) -> dict[str, str]:
        return {
            "tenant-id": (
                tenant.tenant_id
            ),
            "organization-id": (
                tenant.organization_id
            ),
            "tenant-tier": (
                tenant.tier.value
            ),
            "region": (
                tenant.region
            ),
            "managed-by": (
                "autocto"
            ),
        }

    def _build_annotations(
        self,
        tenant: Tenant,
    ) -> dict[str, str]:
        return {
            "tenant-slug": (
                tenant.slug
            ),
            "isolation-mode": (
                tenant.isolation_mode.value
            ),
            "created-at": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _build_resource_quotas(
        self,
        tenant: Tenant,
    ) -> dict[str, Any]:
        return {
            "max_projects": (
                tenant.quotas.max_projects
            ),
            "max_agents": (
                tenant.quotas.max_agents
            ),
            "max_workflows": (
                tenant.quotas.max_workflows
            ),
            "max_storage_gb": (
                tenant.quotas.max_storage_gb
            ),
            "max_concurrent_executions": (
                tenant.quotas.max_concurrent_executions
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_namespace_isolator(
    default_network_policy_mode: (
        NetworkPolicyMode
    ) = (
        NetworkPolicyMode.STRICT
    ),
) -> NamespaceIsolator:
    return NamespaceIsolator(
        default_network_policy_mode=(
            default_network_policy_mode
        ),
    )