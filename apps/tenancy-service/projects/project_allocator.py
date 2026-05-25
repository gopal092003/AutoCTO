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
from src.application.assign_project import (
    ProjectAssignmentStatus,
)

=====================================================
# DOMAIN IMPORTS
=====================================================

from src.domain.Organization import (
    Organization,
)

from src.domain.Tenant import (
    Tenant,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ALLOCATION STRATEGY
=====================================================


class AllocationStrategy(
    str,
    Enum,
):
    ROUND_ROBIN = (
        "round_robin"
    )

    LEAST_LOADED = (
        "least_loaded"
    )

    REGION_AFFINITY = (
        "region_affinity"
    )

    TENANT_ISOLATION = (
        "tenant_isolation"
    )

    COST_OPTIMIZED = (
        "cost_optimized"
    )


=====================================================
# PROJECT NODE
=====================================================


@dataclass(slots=True)
class ProjectNode:
    node_id: str

    region: str

    environment: str

    max_projects: int

    active_projects: int

    cpu_capacity: float

    memory_capacity_gb: float

    healthy: bool

    dedicated_tenant_id: (
        str | None
    )

    metadata: dict[str, Any]

    created_at: datetime

    updated_at: datetime

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "node_id": (
                self.node_id
            ),
            "region": (
                self.region
            ),
            "environment": (
                self.environment
            ),
            "max_projects": (
                self.max_projects
            ),
            "active_projects": (
                self.active_projects
            ),
            "cpu_capacity": (
                self.cpu_capacity
            ),
            "memory_capacity_gb": (
                self.memory_capacity_gb
            ),
            "healthy": (
                self.healthy
            ),
            "dedicated_tenant_id": (
                self.dedicated_tenant_id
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
        }

    def available_capacity(
        self,
    ) -> int:
        return (
            self.max_projects
            - self.active_projects
        )

    def utilization_percentage(
        self,
    ) -> float:
        if (
            self.max_projects == 0
        ):
            return 0.0

        return (
            self.active_projects
            / self.max_projects
        ) * 100.0

    def can_allocate(
        self,
    ) -> bool:
        return (
            self.healthy
            and self.active_projects
            < self.max_projects
        )


=====================================================
# ALLOCATION RESULT
=====================================================


@dataclass(slots=True)
class AllocationResult:
    allocation_id: str

    assignment_id: str

    node_id: str

    tenant_id: str

    organization_id: str

    strategy: AllocationStrategy

    success: bool

    allocated_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "allocation_id": (
                self.allocation_id
            ),
            "assignment_id": (
                self.assignment_id
            ),
            "node_id": (
                self.node_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "strategy": (
                self.strategy.value
            ),
            "success": (
                self.success
            ),
            "allocated_at": (
                self.allocated_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "allocation_id": (
                self.allocation_id
            ),
            "assignment_id": (
                self.assignment_id
            ),
            "node_id": (
                self.node_id
            ),
            "strategy": (
                self.strategy.value
            ),
        }


=====================================================
# PROJECT ALLOCATOR
=====================================================


@dataclass(slots=True)
class ProjectAllocator:
    allocation_strategy: (
        AllocationStrategy
    ) = (
        AllocationStrategy.LEAST_LOADED
    )

    project_nodes: list[
        ProjectNode
    ] | None = None

    allocation_lock: (
        asyncio.Lock | None
    ) = None

    round_robin_index: int = 0

    def __post_init__(
        self,
    ) -> None:
        if self.project_nodes is None:
            self.project_nodes = []

        if (
            self.allocation_lock
            is None
        ):
            self.allocation_lock = (
                asyncio.Lock()
            )

    =================================================
    # ALLOCATION OPERATIONS
    =================================================

    async def allocate_project(
        self,
        organization: Organization,
        tenant: Tenant,
        assignment: (
            ProjectAssignment
        ),
    ) -> AllocationResult:
        logger.info(
            "project_allocator_started",
            extra={
                "assignment_id": (
                    assignment.assignment_id
                ),
                "tenant_id": (
                    tenant.tenant_id
                ),
            },
        )

        if (
            assignment.status
            != ProjectAssignmentStatus.ASSIGNED
        ):
            raise ValueError(
                (
                    "project_assignment_not_active:"
                    f"{assignment.assignment_id}"
                )
            )

        async with (
            self.allocation_lock
        ):
            candidate_nodes = (
                await self._candidate_nodes(
                    tenant=tenant,
                    assignment=assignment,
                )
            )

            if not candidate_nodes:
                raise RuntimeError(
                    (
                        "no_project_nodes_available"
                    )
                )

            selected_node = (
                await self._select_node(
                    tenant=tenant,
                    candidate_nodes=(
                        candidate_nodes
                    ),
                )
            )

            selected_node.active_projects += (
                1
            )

            selected_node.updated_at = (
                datetime.now(
                    UTC,
                )
            )

            allocation_result = (
                AllocationResult(
                    allocation_id=str(
                        uuid.uuid4(),
                    ),
                    assignment_id=(
                        assignment.assignment_id
                    ),
                    node_id=(
                        selected_node.node_id
                    ),
                    tenant_id=(
                        tenant.tenant_id
                    ),
                    organization_id=(
                        organization.organization_id
                    ),
                    strategy=(
                        self.allocation_strategy
                    ),
                    success=True,
                    allocated_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                    metadata={
                        "node_region": (
                            selected_node.region
                        ),
                        "environment": (
                            selected_node.environment
                        ),
                        "remaining_capacity": (
                            selected_node.available_capacity()
                        ),
                    },
                )
            )

        logger.info(
            "project_allocator_completed",
            extra={
                "allocation": (
                    allocation_result.snapshot()
                ),
            },
        )

        return allocation_result

    =================================================
    # NODE OPERATIONS
    =================================================

    async def add_project_node(
        self,
        node: ProjectNode,
    ) -> None:
        logger.info(
            "project_node_add_started",
            extra={
                "node_id": (
                    node.node_id
                ),
            },
        )

        self.project_nodes.append(
            node,
        )

        logger.info(
            "project_node_add_completed",
            extra={
                "node_id": (
                    node.node_id
                ),
            },
        )

    async def healthy_nodes(
        self,
    ) -> list[ProjectNode]:
        return [
            node
            for node in (
                self.project_nodes
            )
            if node.healthy
        ]

    async def release_allocation(
        self,
        node_id: str,
    ) -> bool:
        logger.info(
            "project_allocation_release_started",
            extra={
                "node_id": node_id,
            },
        )

        for node in (
            self.project_nodes
        ):
            if (
                node.node_id
                == node_id
            ):
                if (
                    node.active_projects
                    > 0
                ):
                    node.active_projects -= (
                        1
                    )

                node.updated_at = (
                    datetime.now(
                        UTC,
                    )
                )

                logger.info(
                    "project_allocation_release_completed",
                    extra={
                        "node_id": (
                            node.node_id
                        ),
                    },
                )

                return True

        return False

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        healthy_node_count = len(
            [
                node
                for node in (
                    self.project_nodes
                )
                if node.healthy
            ]
        )

        return {
            "service": (
                "project_allocator"
            ),
            "allocation_strategy": (
                self.allocation_strategy.value
            ),
            "project_node_count": len(
                self.project_nodes,
            ),
            "healthy_node_count": (
                healthy_node_count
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

    async def _candidate_nodes(
        self,
        tenant: Tenant,
        assignment: (
            ProjectAssignment
        ),
    ) -> list[ProjectNode]:
        candidate_nodes = [
            node
            for node in (
                self.project_nodes
            )
            if node.can_allocate()
        ]

        candidate_nodes = [
            node
            for node in (
                candidate_nodes
            )
            if (
                node.environment
                == assignment.environment
            )
        ]

        regional_nodes = [
            node
            for node in (
                candidate_nodes
            )
            if (
                node.region
                == assignment.region
            )
        ]

        if regional_nodes:
            candidate_nodes = (
                regional_nodes
            )

        dedicated_nodes = [
            node
            for node in (
                candidate_nodes
            )
            if (
                node.dedicated_tenant_id
                == tenant.tenant_id
            )
        ]

        if dedicated_nodes:
            candidate_nodes = (
                dedicated_nodes
            )

        return candidate_nodes

    async def _select_node(
        self,
        tenant: Tenant,
        candidate_nodes: list[
            ProjectNode
        ],
    ) -> ProjectNode:
        if (
            self.allocation_strategy
            == AllocationStrategy.ROUND_ROBIN
        ):
            node = candidate_nodes[
                self.round_robin_index
                % len(candidate_nodes)
            ]

            self.round_robin_index += (
                1
            )

            return node

        if (
            self.allocation_strategy
            == AllocationStrategy.LEAST_LOADED
        ):
            return min(
                candidate_nodes,
                key=lambda node: (
                    node.utilization_percentage()
                ),
            )

        if (
            self.allocation_strategy
            == AllocationStrategy.REGION_AFFINITY
        ):
            regional_nodes = [
                node
                for node in (
                    candidate_nodes
                )
                if (
                    node.region
                    == tenant.region
                )
            ]

            if regional_nodes:
                return min(
                    regional_nodes,
                    key=lambda node: (
                        node.active_projects
                    ),
                )

        if (
            self.allocation_strategy
            == AllocationStrategy.TENANT_ISOLATION
        ):
            dedicated_nodes = [
                node
                for node in (
                    candidate_nodes
                )
                if (
                    node.dedicated_tenant_id
                    == tenant.tenant_id
                )
            ]

            if dedicated_nodes:
                return dedicated_nodes[
                    0
                ]

        return min(
            candidate_nodes,
            key=lambda node: (
                node.active_projects
            ),
        )


=====================================================
# FACTORIES
=====================================================


def create_project_node(
    node_id: str,
    region: str,
    environment: str,
    max_projects: int,
    cpu_capacity: float,
    memory_capacity_gb: float,
    healthy: bool = True,
    dedicated_tenant_id: (
        str | None
    ) = None,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
) -> ProjectNode:
    now = datetime.now(
        UTC,
    )

    return ProjectNode(
        node_id=node_id,
        region=region,
        environment=environment,
        max_projects=max_projects,
        active_projects=0,
        cpu_capacity=(
            cpu_capacity
        ),
        memory_capacity_gb=(
            memory_capacity_gb
        ),
        healthy=healthy,
        dedicated_tenant_id=(
            dedicated_tenant_id
        ),
        metadata=(
            metadata or {}
        ),
        created_at=now,
        updated_at=now,
    )


def create_project_allocator(
    allocation_strategy: (
        AllocationStrategy
    ) = (
        AllocationStrategy.LEAST_LOADED
    ),
    project_nodes: (
        list[ProjectNode]
        | None
    ) = None,
) -> ProjectAllocator:
    return ProjectAllocator(
        allocation_strategy=(
            allocation_strategy
        ),
        project_nodes=(
            project_nodes
            or []
        ),
    )