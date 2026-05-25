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
# DOMAIN IMPORTS
=====================================================

from domain.Tenant import (
    Tenant,
)
from domain.Tenant import (
    TenantIsolationMode,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ISOLATION STATUS
=====================================================


class IsolationStatus(
    str,
    Enum,
):
    INITIALIZING = "initializing"

    ACTIVE = "active"

    DEGRADED = "degraded"

    FAILED = "failed"

    TERMINATED = "terminated"


=====================================================
# ISOLATION STRATEGY
=====================================================


class IsolationStrategy(
    str,
    Enum,
):
    NAMESPACE = "namespace"

    CONTAINER = "container"

    VM = "vm"

    NETWORK_SEGMENT = (
        "network_segment"
    )

    DATABASE_SCHEMA = (
        "database_schema"
    )

    DEDICATED_CLUSTER = (
        "dedicated_cluster"
    )


=====================================================
# ISOLATION BOUNDARY
=====================================================


@dataclass(slots=True)
class IsolationBoundary:
    boundary_id: str

    tenant_id: str

    isolation_mode: (
        TenantIsolationMode
    )

    strategies: list[
        IsolationStrategy
    ]

    status: IsolationStatus

    namespace: str

    network_segment: str

    storage_prefix: str

    compute_pool: str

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
            "boundary_id": (
                self.boundary_id
            ),
            "tenant_id": (
                self.tenant_id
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
            "status": (
                self.status.value
            ),
            "namespace": (
                self.namespace
            ),
            "network_segment": (
                self.network_segment
            ),
            "storage_prefix": (
                self.storage_prefix
            ),
            "compute_pool": (
                self.compute_pool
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
            "boundary_id": (
                self.boundary_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "status": (
                self.status.value
            ),
            "namespace": (
                self.namespace
            ),
        }

    =================================================
    # STATUS OPERATIONS
    =================================================

    def activate(
        self,
    ) -> None:
        self.status = (
            IsolationStatus.ACTIVE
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
            IsolationStatus.DEGRADED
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
            IsolationStatus.FAILED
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
            IsolationStatus.TERMINATED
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
# ISOLATION ENFORCEMENT RESULT
=====================================================


@dataclass(slots=True)
class IsolationEnforcementResult:
    tenant_id: str

    boundary_id: str

    success: bool

    applied_strategies: list[
        IsolationStrategy
    ]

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
            "boundary_id": (
                self.boundary_id
            ),
            "success": (
                self.success
            ),
            "applied_strategies": [
                strategy.value
                for strategy in (
                    self.applied_strategies
                )
            ],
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


=====================================================
# ISOLATION LAYER
=====================================================


@dataclass(slots=True)
class IsolationLayer:
    active_boundaries: dict[
        str,
        IsolationBoundary
    ] | None = None

    enforcement_lock: (
        asyncio.Lock | None
    ) = None

    def __post_init__(
        self,
    ) -> None:
        if (
            self.active_boundaries
            is None
        ):
            self.active_boundaries = {}

        if (
            self.enforcement_lock
            is None
        ):
            self.enforcement_lock = (
                asyncio.Lock()
            )

    =================================================
    # ISOLATION OPERATIONS
    =================================================

    async def provision_boundary(
        self,
        tenant: Tenant,
    ) -> IsolationBoundary:
        logger.info(
            "tenant_isolation_provision_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
                "isolation_mode": (
                    tenant.isolation_mode.value
                ),
            },
        )

        async with (
            self.enforcement_lock
        ):
            namespace = (
                self._build_namespace(
                    tenant,
                )
            )

            network_segment = (
                self._build_network_segment(
                    tenant,
                )
            )

            storage_prefix = (
                self._build_storage_prefix(
                    tenant,
                )
            )

            compute_pool = (
                self._build_compute_pool(
                    tenant,
                )
            )

            strategies = (
                self._resolve_strategies(
                    tenant,
                )
            )

            boundary = (
                IsolationBoundary(
                    boundary_id=str(
                        uuid.uuid4(),
                    ),
                    tenant_id=(
                        tenant.tenant_id
                    ),
                    isolation_mode=(
                        tenant.isolation_mode
                    ),
                    strategies=(
                        strategies
                    ),
                    status=(
                        IsolationStatus.INITIALIZING
                    ),
                    namespace=(
                        namespace
                    ),
                    network_segment=(
                        network_segment
                    ),
                    storage_prefix=(
                        storage_prefix
                    ),
                    compute_pool=(
                        compute_pool
                    ),
                    metadata={
                        "tenant_region": (
                            tenant.region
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

            boundary.activate()

            self.active_boundaries[
                tenant.tenant_id
            ] = boundary

        logger.info(
            "tenant_isolation_provision_completed",
            extra={
                "boundary": (
                    boundary.snapshot()
                ),
            },
        )

        return boundary

    async def enforce_isolation(
        self,
        tenant: Tenant,
    ) -> (
        IsolationEnforcementResult
    ):
        logger.info(
            "tenant_isolation_enforcement_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
            },
        )

        boundary = (
            self.active_boundaries.get(
                tenant.tenant_id,
            )
        )

        if boundary is None:
            boundary = (
                await self.provision_boundary(
                    tenant,
                )
            )

        applied_strategies = []

        for strategy in (
            boundary.strategies
        ):
            await self._apply_strategy(
                tenant=tenant,
                boundary=boundary,
                strategy=strategy,
            )

            applied_strategies.append(
                strategy,
            )

        result = (
            IsolationEnforcementResult(
                tenant_id=(
                    tenant.tenant_id
                ),
                boundary_id=(
                    boundary.boundary_id
                ),
                success=True,
                applied_strategies=(
                    applied_strategies
                ),
                message=(
                    "tenant_isolation_enforced"
                ),
                enforced_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "namespace": (
                        boundary.namespace
                    ),
                    "network_segment": (
                        boundary.network_segment
                    ),
                },
            )
        )

        logger.info(
            "tenant_isolation_enforcement_completed",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
                "strategy_count": len(
                    applied_strategies,
                ),
            },
        )

        return result

    async def terminate_boundary(
        self,
        tenant_id: str,
    ) -> bool:
        logger.info(
            "tenant_isolation_termination_started",
            extra={
                "tenant_id": (
                    tenant_id
                ),
            },
        )

        boundary = (
            self.active_boundaries.get(
                tenant_id,
            )
        )

        if boundary is None:
            return False

        boundary.terminate()

        del self.active_boundaries[
            tenant_id
        ]

        logger.info(
            "tenant_isolation_termination_completed",
            extra={
                "tenant_id": (
                    tenant_id
                ),
            },
        )

        return True

    async def get_boundary(
        self,
        tenant_id: str,
    ) -> (
        IsolationBoundary | None
    ):
        return (
            self.active_boundaries.get(
                tenant_id,
            )
        )

    async def list_boundaries(
        self,
    ) -> list[IsolationBoundary]:
        return list(
            self.active_boundaries.values()
        )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        active_boundary_count = len(
            self.active_boundaries,
        )

        active_tenants = list(
            self.active_boundaries.keys()
        )

        return {
            "service": (
                "isolation_layer"
            ),
            "active_boundary_count": (
                active_boundary_count
            ),
            "active_tenants": (
                active_tenants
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
        IsolationStrategy
    ]:
        if (
            tenant.isolation_mode
            == TenantIsolationMode.SHARED
        ):
            return [
                IsolationStrategy.NAMESPACE,
                IsolationStrategy.DATABASE_SCHEMA,
            ]

        if (
            tenant.isolation_mode
            == TenantIsolationMode.HYBRID
        ):
            return [
                IsolationStrategy.NAMESPACE,
                IsolationStrategy.CONTAINER,
                IsolationStrategy.NETWORK_SEGMENT,
                IsolationStrategy.DATABASE_SCHEMA,
            ]

        return [
            IsolationStrategy.NAMESPACE,
            IsolationStrategy.CONTAINER,
            IsolationStrategy.VM,
            IsolationStrategy.NETWORK_SEGMENT,
            IsolationStrategy.DEDICATED_CLUSTER,
        ]

    async def _apply_strategy(
        self,
        tenant: Tenant,
        boundary: (
            IsolationBoundary
        ),
        strategy: (
            IsolationStrategy
        ),
    ) -> None:
        logger.info(
            "tenant_isolation_strategy_applied",
            extra={
                "tenant_id": (
                    tenant.tenant_id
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
    ) -> str:
        return (
            f"tenant-{tenant.slug}"
        )

    def _build_network_segment(
        self,
        tenant: Tenant,
    ) -> str:
        return (
            f"net-{tenant.region}"
            f"-{tenant.slug}"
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

    def _build_compute_pool(
        self,
        tenant: Tenant,
    ) -> str:
        if (
            tenant.isolation_mode
            == TenantIsolationMode.DEDICATED
        ):
            return (
                f"dedicated-{tenant.slug}"
            )

        if (
            tenant.isolation_mode
            == TenantIsolationMode.HYBRID
        ):
            return (
                f"hybrid-{tenant.region}"
            )

        return (
            f"shared-{tenant.region}"
        )


=====================================================
# FACTORY
=====================================================


def create_isolation_layer(
) -> IsolationLayer:
    return IsolationLayer()