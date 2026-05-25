from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

=====================================================
# APPLICATION IMPORTS
=====================================================

from src.application.assign_project import (
    ProjectAssignment,
)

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
# PROJECT ISOLATION STATUS
=====================================================


class ProjectIsolationStatus(
    str,
    Enum,
):
    INITIALIZING = "initializing"

    ACTIVE = "active"

    DEGRADED = "degraded"

    FAILED = "failed"

    TERMINATED = "terminated"


=====================================================
# PROJECT ISOLATION STRATEGY
=====================================================


class ProjectIsolationStrategy(
    str,
    Enum,
):
    CONTAINER = "container"

    NAMESPACE = "namespace"

    FILESYSTEM = "filesystem"

    NETWORK = "network"

    SANDBOX = "sandbox"

    VM = "vm"

    DEDICATED_NODE = (
        "dedicated_node"
    )


=====================================================
# PROJECT ISOLATION PROFILE
=====================================================


@dataclass(slots=True)
class ProjectIsolationProfile:
    profile_id: str

    tenant_id: str

    project_id: str

    assignment_id: str

    status: (
        ProjectIsolationStatus
    )

    isolation_mode: (
        TenantIsolationMode
    )

    strategies: list[
        ProjectIsolationStrategy
    ]

    namespace: str

    sandbox_id: str

    network_segment: str

    filesystem_root: str

    runtime_pool: str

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
            "profile_id": (
                self.profile_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "assignment_id": (
                self.assignment_id
            ),
            "status": (
                self.status.value
            ),
            "isolation_mode": (
                self.isolation_mode.value
            ),
            "strategies": [
                strategy.value
                for strategy in (
                    self.strategies
                )
            ],
            "namespace": (
                self.namespace
            ),
            "sandbox_id": (
                self.sandbox_id
            ),
            "network_segment": (
                self.network_segment
            ),
            "filesystem_root": (
                self.filesystem_root
            ),
            "runtime_pool": (
                self.runtime_pool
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
            "profile_id": (
                self.profile_id
            ),
            "project_id": (
                self.project_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "status": (
                self.status.value
            ),
            "sandbox_id": (
                self.sandbox_id
            ),
        }

    =================================================
    # STATUS OPERATIONS
    =================================================

    def activate(
        self,
    ) -> None:
        self.status = (
            ProjectIsolationStatus.ACTIVE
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
            ProjectIsolationStatus.DEGRADED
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
            ProjectIsolationStatus.FAILED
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
            ProjectIsolationStatus.TERMINATED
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
# PROJECT ISOLATION RESULT
=====================================================


@dataclass(slots=True)
class ProjectIsolationResult:
    tenant_id: str

    project_id: str

    profile_id: str

    success: bool

    strategies: list[
        ProjectIsolationStrategy
    ]

    isolated_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "profile_id": (
                self.profile_id
            ),
            "success": (
                self.success
            ),
            "strategies": [
                strategy.value
                for strategy in (
                    self.strategies
                )
            ],
            "isolated_at": (
                self.isolated_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# PROJECT ISOLATION SERVICE
=====================================================


@dataclass(slots=True)
class ProjectIsolationService:
    active_profiles: dict[
        str,
        ProjectIsolationProfile
    ] | None = None

    isolation_lock: (
        asyncio.Lock | None
    ) = None

    def __post_init__(
        self,
    ) -> None:
        if (
            self.active_profiles
            is None
        ):
            self.active_profiles = {}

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

    async def isolate_project(
        self,
        tenant: Tenant,
        assignment: (
            ProjectAssignment
        ),
    ) -> (
        ProjectIsolationResult
    ):
        logger.info(
            "project_isolation_started",
            extra={
                "project_id": (
                    assignment.project_id
                ),
                "tenant_id": (
                    tenant.tenant_id
                ),
            },
        )

        async with (
            self.isolation_lock
        ):
            namespace = (
                self._build_namespace(
                    tenant=tenant,
                    assignment=assignment,
                )
            )

            sandbox_id = (
                self._build_sandbox_id(
                    tenant=tenant,
                    assignment=assignment,
                )
            )

            network_segment = (
                self._build_network_segment(
                    tenant=tenant,
                    assignment=assignment,
                )
            )

            filesystem_root = (
                self._build_filesystem_root(
                    tenant=tenant,
                    assignment=assignment,
                )
            )

            runtime_pool = (
                self._build_runtime_pool(
                    tenant=tenant,
                )
            )

            strategies = (
                self._resolve_strategies(
                    tenant,
                )
            )

            profile = (
                ProjectIsolationProfile(
                    profile_id=str(
                        uuid.uuid4(),
                    ),
                    tenant_id=(
                        tenant.tenant_id
                    ),
                    project_id=(
                        assignment.project_id
                    ),
                    assignment_id=(
                        assignment.assignment_id
                    ),
                    status=(
                        ProjectIsolationStatus.INITIALIZING
                    ),
                    isolation_mode=(
                        tenant.isolation_mode
                    ),
                    strategies=(
                        strategies
                    ),
                    namespace=(
                        namespace
                    ),
                    sandbox_id=(
                        sandbox_id
                    ),
                    network_segment=(
                        network_segment
                    ),
                    filesystem_root=(
                        filesystem_root
                    ),
                    runtime_pool=(
                        runtime_pool
                    ),
                    metadata={
                        "environment": (
                            assignment.environment
                        ),
                        "region": (
                            assignment.region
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

            for strategy in (
                strategies
            ):
                await self._apply_strategy(
                    profile=profile,
                    strategy=strategy,
                )

            profile.activate()

            self.active_profiles[
                assignment.project_id
            ] = profile

        result = (
            ProjectIsolationResult(
                tenant_id=(
                    tenant.tenant_id
                ),
                project_id=(
                    assignment.project_id
                ),
                profile_id=(
                    profile.profile_id
                ),
                success=True,
                strategies=(
                    strategies
                ),
                isolated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "namespace": (
                        profile.namespace
                    ),
                    "sandbox_id": (
                        profile.sandbox_id
                    ),
                },
            )
        )

        logger.info(
            "project_isolation_completed",
            extra={
                "profile": (
                    profile.snapshot()
                ),
            },
        )

        return result

    async def terminate_isolation(
        self,
        project_id: str,
    ) -> bool:
        logger.info(
            "project_isolation_termination_started",
            extra={
                "project_id": (
                    project_id
                ),
            },
        )

        profile = (
            self.active_profiles.get(
                project_id,
            )
        )

        if profile is None:
            return False

        profile.terminate()

        del self.active_profiles[
            project_id
        ]

        logger.info(
            "project_isolation_termination_completed",
            extra={
                "project_id": (
                    project_id
                ),
            },
        )

        return True

    async def get_profile(
        self,
        project_id: str,
    ) -> (
        ProjectIsolationProfile
        | None
    ):
        return (
            self.active_profiles.get(
                project_id,
            )
        )

    async def list_profiles(
        self,
    ) -> list[
        ProjectIsolationProfile
    ]:
        return list(
            self.active_profiles.values()
        )

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "project_isolation_service"
            ),
            "active_profile_count": len(
                self.active_profiles,
            ),
            "active_project_ids": list(
                self.active_profiles.keys()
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

    def _resolve_strategies(
        self,
        tenant: Tenant,
    ) -> list[
        ProjectIsolationStrategy
    ]:
        if (
            tenant.isolation_mode
            == TenantIsolationMode.SHARED
        ):
            return [
                ProjectIsolationStrategy.NAMESPACE,
                ProjectIsolationStrategy.FILESYSTEM,
                ProjectIsolationStrategy.SANDBOX,
            ]

        if (
            tenant.isolation_mode
            == TenantIsolationMode.HYBRID
        ):
            return [
                ProjectIsolationStrategy.CONTAINER,
                ProjectIsolationStrategy.NAMESPACE,
                ProjectIsolationStrategy.NETWORK,
                ProjectIsolationStrategy.SANDBOX,
            ]

        return [
            ProjectIsolationStrategy.CONTAINER,
            ProjectIsolationStrategy.VM,
            ProjectIsolationStrategy.NETWORK,
            ProjectIsolationStrategy.DEDICATED_NODE,
            ProjectIsolationStrategy.SANDBOX,
        ]

    async def _apply_strategy(
        self,
        profile: (
            ProjectIsolationProfile
        ),
        strategy: (
            ProjectIsolationStrategy
        ),
    ) -> None:
        logger.info(
            "project_isolation_strategy_applied",
            extra={
                "profile_id": (
                    profile.profile_id
                ),
                "strategy": (
                    strategy.value
                ),
            },
        )

        await asyncio.sleep(
            0,
        )

    def _build_namespace(
        self,
        tenant: Tenant,
        assignment: (
            ProjectAssignment
        ),
    ) -> str:
        return (
            f"tenant-{tenant.slug}"
            f"-project-{assignment.project_id}"
        )

    def _build_sandbox_id(
        self,
        tenant: Tenant,
        assignment: (
            ProjectAssignment
        ),
    ) -> str:
        return (
            f"sandbox-"
            f"{tenant.slug}-"
            f"{assignment.project_id}"
        )

    def _build_network_segment(
        self,
        tenant: Tenant,
        assignment: (
            ProjectAssignment
        ),
    ) -> str:
        return (
            f"net-"
            f"{assignment.region}-"
            f"{tenant.slug}"
        )

    def _build_filesystem_root(
        self,
        tenant: Tenant,
        assignment: (
            ProjectAssignment
        ),
    ) -> str:
        return (
            f"/srv/tenants/"
            f"{tenant.tenant_id}/"
            f"projects/"
            f"{assignment.project_id}"
        )

    def _build_runtime_pool(
        self,
        tenant: Tenant,
    ) -> str:
        if (
            tenant.isolation_mode
            == TenantIsolationMode.DEDICATED
        ):
            return (
                f"dedicated-runtime-"
                f"{tenant.slug}"
            )

        if (
            tenant.isolation_mode
            == TenantIsolationMode.HYBRID
        ):
            return (
                f"hybrid-runtime-"
                f"{tenant.region}"
            )

        return (
            f"shared-runtime-"
            f"{tenant.region}"
        )


=====================================================
# FACTORY
=====================================================


def create_project_isolation_service(
) -> ProjectIsolationService:
    return (
        ProjectIsolationService()
    )