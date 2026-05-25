from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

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
# DATABASE ROLE
=====================================================


class DatabaseRole(
    str,
    Enum,
):
    PRIMARY = "primary"

    REPLICA = "replica"

    ANALYTICS = "analytics"


=====================================================
# DATABASE ENGINE
=====================================================


class DatabaseEngine(
    str,
    Enum,
):
    POSTGRESQL = "postgresql"

    MYSQL = "mysql"

    SQLITE = "sqlite"

    MONGODB = "mongodb"


=====================================================
# DATABASE NODE
=====================================================


@dataclass(slots=True)
class DatabaseNode:
    node_id: str

    role: DatabaseRole

    engine: DatabaseEngine

    hostname: str

    port: int

    database_name: str

    region: str

    weight: int

    max_connections: int

    active_connections: int

    healthy: bool

    metadata: dict[str, Any]

    created_at: datetime

    updated_at: datetime

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "node_id": (
                self.node_id
            ),
            "role": (
                self.role.value
            ),
            "engine": (
                self.engine.value
            ),
            "hostname": (
                self.hostname
            ),
            "port": (
                self.port
            ),
            "database_name": (
                self.database_name
            ),
            "region": (
                self.region
            ),
            "weight": (
                self.weight
            ),
            "max_connections": (
                self.max_connections
            ),
            "active_connections": (
                self.active_connections
            ),
            "healthy": (
                self.healthy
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

    def connection_uri(
        self,
        username: str,
        password: str,
    ) -> str:
        if (
            self.engine
            == DatabaseEngine.POSTGRESQL
        ):
            return (
                "postgresql://"
                f"{username}:{password}"
                f"@{self.hostname}:{self.port}"
                f"/{self.database_name}"
            )

        if (
            self.engine
            == DatabaseEngine.MYSQL
        ):
            return (
                "mysql://"
                f"{username}:{password}"
                f"@{self.hostname}:{self.port}"
                f"/{self.database_name}"
            )

        if (
            self.engine
            == DatabaseEngine.MONGODB
        ):
            return (
                "mongodb://"
                f"{username}:{password}"
                f"@{self.hostname}:{self.port}"
                f"/{self.database_name}"
            )

        return (
            f"sqlite:///{self.database_name}"
        )


=====================================================
# ROUTING DECISION
=====================================================


@dataclass(slots=True)
class RoutingDecision:
    tenant_id: str

    selected_node: DatabaseNode

    operation: str

    routing_reason: str

    routed_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "selected_node": (
                self.selected_node.serialize()
            ),
            "operation": (
                self.operation
            ),
            "routing_reason": (
                self.routing_reason
            ),
            "routed_at": (
                self.routed_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "tenant_id": (
                self.tenant_id
            ),
            "node_id": (
                self.selected_node.node_id
            ),
            "operation": (
                self.operation
            ),
            "region": (
                self.selected_node.region
            ),
        }


=====================================================
# TENANT DATABASE ROUTER
=====================================================


@dataclass(slots=True)
class TenantDatabaseRouter:
    database_nodes: list[
        DatabaseNode
    ]

    enable_region_affinity: (
        bool
    ) = True

    enable_read_replicas: (
        bool
    ) = True

    =================================================
    # ROUTING OPERATIONS
    =================================================

    async def route_read(
        self,
        tenant: Tenant,
    ) -> RoutingDecision:
        logger.info(
            "tenant_database_read_route_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
            },
        )

        candidate_nodes = (
            self._filter_nodes(
                tenant=tenant,
                preferred_roles=[
                    DatabaseRole.REPLICA,
                    DatabaseRole.PRIMARY,
                ],
            )
        )

        selected_node = (
            self._select_node(
                tenant=tenant,
                candidate_nodes=(
                    candidate_nodes
                ),
            )
        )

        decision = RoutingDecision(
            tenant_id=(
                tenant.tenant_id
            ),
            selected_node=(
                selected_node
            ),
            operation="read",
            routing_reason=(
                "read_replica_selected"
                if (
                    selected_node.role
                    == DatabaseRole.REPLICA
                )
                else "primary_selected"
            ),
            routed_at=(
                datetime.now(
                    UTC,
                )
            ),
            metadata={
                "tenant_region": (
                    tenant.region
                ),
            },
        )

        logger.info(
            "tenant_database_read_route_completed",
            extra={
                "decision": (
                    decision.snapshot()
                ),
            },
        )

        return decision

    async def route_write(
        self,
        tenant: Tenant,
    ) -> RoutingDecision:
        logger.info(
            "tenant_database_write_route_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
            },
        )

        candidate_nodes = (
            self._filter_nodes(
                tenant=tenant,
                preferred_roles=[
                    DatabaseRole.PRIMARY,
                ],
            )
        )

        selected_node = (
            self._select_node(
                tenant=tenant,
                candidate_nodes=(
                    candidate_nodes
                ),
            )
        )

        decision = RoutingDecision(
            tenant_id=(
                tenant.tenant_id
            ),
            selected_node=(
                selected_node
            ),
            operation="write",
            routing_reason=(
                "primary_write_node_selected"
            ),
            routed_at=(
                datetime.now(
                    UTC,
                )
            ),
            metadata={
                "tenant_region": (
                    tenant.region
                ),
            },
        )

        logger.info(
            "tenant_database_write_route_completed",
            extra={
                "decision": (
                    decision.snapshot()
                ),
            },
        )

        return decision

    async def route_analytics(
        self,
        tenant: Tenant,
    ) -> RoutingDecision:
        logger.info(
            "tenant_database_analytics_route_started",
            extra={
                "tenant_id": (
                    tenant.tenant_id
                ),
            },
        )

        candidate_nodes = (
            self._filter_nodes(
                tenant=tenant,
                preferred_roles=[
                    DatabaseRole.ANALYTICS,
                    DatabaseRole.REPLICA,
                ],
            )
        )

        selected_node = (
            self._select_node(
                tenant=tenant,
                candidate_nodes=(
                    candidate_nodes
                ),
            )
        )

        decision = RoutingDecision(
            tenant_id=(
                tenant.tenant_id
            ),
            selected_node=(
                selected_node
            ),
            operation="analytics",
            routing_reason=(
                "analytics_node_selected"
            ),
            routed_at=(
                datetime.now(
                    UTC,
                )
            ),
            metadata={
                "tenant_region": (
                    tenant.region
                ),
            },
        )

        logger.info(
            "tenant_database_analytics_route_completed",
            extra={
                "decision": (
                    decision.snapshot()
                ),
            },
        )

        return decision

    =================================================
    # NODE MANAGEMENT
    =================================================

    async def add_node(
        self,
        node: DatabaseNode,
    ) -> None:
        logger.info(
            "tenant_database_node_add_started",
            extra={
                "node_id": (
                    node.node_id
                ),
            },
        )

        self.database_nodes.append(
            node,
        )

        logger.info(
            "tenant_database_node_add_completed",
            extra={
                "node_id": (
                    node.node_id
                ),
            },
        )

    async def healthy_nodes(
        self,
    ) -> list[DatabaseNode]:
        return [
            node
            for node in (
                self.database_nodes
            )
            if node.healthy
        ]

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        healthy_node_count = len(
            [
                node
                for node in (
                    self.database_nodes
                )
                if node.healthy
            ]
        )

        return {
            "service": (
                "tenant_database_router"
            ),
            "database_node_count": len(
                self.database_nodes,
            ),
            "healthy_node_count": (
                healthy_node_count
            ),
            "enable_region_affinity": (
                self.enable_region_affinity
            ),
            "enable_read_replicas": (
                self.enable_read_replicas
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

    def _filter_nodes(
        self,
        tenant: Tenant,
        preferred_roles: list[
            DatabaseRole
        ],
    ) -> list[DatabaseNode]:
        candidate_nodes = [
            node
            for node in (
                self.database_nodes
            )
            if (
                node.role
                in preferred_roles
                and node.healthy
            )
        ]

        if (
            tenant.isolation_mode
            == TenantIsolationMode.DEDICATED
        ):
            dedicated_nodes = [
                node
                for node in (
                    candidate_nodes
                )
                if (
                    node.metadata.get(
                        "tenant_id",
                    )
                    == tenant.tenant_id
                )
            ]

            if dedicated_nodes:
                candidate_nodes = (
                    dedicated_nodes
                )

        if (
            self.enable_region_affinity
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
                candidate_nodes = (
                    regional_nodes
                )

        return candidate_nodes

    def _select_node(
        self,
        tenant: Tenant,
        candidate_nodes: list[
            DatabaseNode
        ],
    ) -> DatabaseNode:
        if not candidate_nodes:
            raise RuntimeError(
                (
                    "no_database_nodes_available"
                )
            )

        consistent_hash = int(
            hashlib.sha256(
                tenant.tenant_id.encode(
                    "utf-8",
                )
            ).hexdigest(),
            16,
        )

        sorted_nodes = sorted(
            candidate_nodes,
            key=lambda node: (
                node.active_connections
                / max(
                    node.max_connections,
                    1,
                )
            ),
        )

        selected_index = (
            consistent_hash
            % len(sorted_nodes)
        )

        return sorted_nodes[
            selected_index
        ]


=====================================================
# FACTORIES
=====================================================


def create_database_node(
    node_id: str,
    role: DatabaseRole,
    engine: DatabaseEngine,
    hostname: str,
    port: int,
    database_name: str,
    region: str,
    weight: int = 1,
    max_connections: int = 100,
    active_connections: int = 0,
    healthy: bool = True,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
) -> DatabaseNode:
    now = datetime.now(
        UTC,
    )

    return DatabaseNode(
        node_id=node_id,
        role=role,
        engine=engine,
        hostname=hostname,
        port=port,
        database_name=database_name,
        region=region,
        weight=weight,
        max_connections=(
            max_connections
        ),
        active_connections=(
            active_connections
        ),
        healthy=healthy,
        metadata=(
            metadata or {}
        ),
        created_at=now,
        updated_at=now,
    )


def create_tenant_database_router(
    database_nodes: (
        list[DatabaseNode]
        | None
    ) = None,
    enable_region_affinity: bool = True,
    enable_read_replicas: bool = True,
) -> TenantDatabaseRouter:
    return TenantDatabaseRouter(
        database_nodes=(
            database_nodes
            or []
        ),
        enable_region_affinity=(
            enable_region_affinity
        ),
        enable_read_replicas=(
            enable_read_replicas
        ),
    )