from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

import structlog
import yaml

from agent_registry.agent_manifest import (
    AgentExecutionMode,
)
from agent_registry.agent_manifest import (
    AgentManifest,
)
from agent_registry.agent_manifest import (
    AgentStatus,
)


logger = structlog.get_logger(__name__)


class DiscoveryStrategy(str, Enum):

    CAPABILITY_MATCH = (
        "capability_match"
    )

    REGION_AWARE = "region_aware"

    MODEL_AWARE = "model_aware"

    LOAD_BALANCED = (
        "load_balanced"
    )

    FAILOVER = "failover"


class DiscoveryStatus(str, Enum):

    DISCOVERED = "discovered"

    DEGRADED = "degraded"

    UNAVAILABLE = "unavailable"

    FAILED = "failed"


@dataclass(slots=True)
class AgentDiscoveryResult:

    agent_id: str | None

    agent_slug: str | None

    capability_id: str | None

    execution_mode: str | None

    runtime_type: str | None

    endpoint: str | None

    discovery_strategy: (
        DiscoveryStrategy
    )

    discovery_status: (
        DiscoveryStatus
    )

    matched_region: str | None

    matched_model: str | None

    discovered_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "agent_id": self.agent_id,
            "agent_slug": (
                self.agent_slug
            ),
            "capability_id": (
                self.capability_id
            ),
            "execution_mode": (
                self.execution_mode
            ),
            "runtime_type": (
                self.runtime_type
            ),
            "endpoint": self.endpoint,
            "discovery_strategy": (
                self.discovery_strategy
                .value
            ),
            "discovery_status": (
                self.discovery_status
                .value
            ),
            "matched_region": (
                self.matched_region
            ),
            "matched_model": (
                self.matched_model
            ),
            "discovered_at": (
                self.discovered_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class AgentDiscoveryMetrics:

    total_discoveries: int

    successful_discoveries: int

    failed_discoveries: int

    degraded_discoveries: int

    failover_discoveries: int

    registered_agents: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_discoveries": (
                self.total_discoveries
            ),
            "successful_discoveries": (
                self
                .successful_discoveries
            ),
            "failed_discoveries": (
                self.failed_discoveries
            ),
            "degraded_discoveries": (
                self
                .degraded_discoveries
            ),
            "failover_discoveries": (
                self
                .failover_discoveries
            ),
            "registered_agents": (
                self.registered_agents
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class AgentDiscovery:

    manifest_path: Path

    manifests: dict[
        str,
        AgentManifest
    ]

    discovery_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    total_discoveries: int = 0

    successful_discoveries: int = 0

    failed_discoveries: int = 0

    degraded_discoveries: int = 0

    failover_discoveries: int = 0

    async def load_manifests(
        self,
    ) -> None:

        async with self.discovery_lock:

            logger.info(
                "Loading discovery manifests",
                extra={
                    "manifest_path": str(
                        self.manifest_path
                    ),
                },
            )

            with self.manifest_path.open(
                mode="r",
                encoding="utf-8",
            ) as manifest_file:

                configuration = yaml.safe_load(
                    manifest_file,
                )

            manifest_entries = (
                configuration.get(
                    "agent_manifests",
                    {},
                )
            )

            loaded_manifests: dict[
                str,
                AgentManifest,
            ] = {}

            for (
                manifest_name,
                manifest_definition,
            ) in (
                manifest_entries.items()
            ):

                manifest = AgentManifest(
                    agent_id=(
                        manifest_definition[
                            "agent_id"
                        ]
                    ),
                    agent_name=(
                        manifest_definition[
                            "agent_name"
                        ]
                    ),
                    agent_slug=(
                        manifest_definition[
                            "agent_slug"
                        ]
                    ),
                    capability_id=(
                        manifest_definition[
                            "capability_id"
                        ]
                    ),
                    status=AgentStatus(
                        manifest_definition[
                            "status"
                        ]
                    ),
                    execution_mode=(
                        AgentExecutionMode(
                            manifest_definition[
                                "execution_mode"
                            ]
                        )
                    ),
                    runtime_type=(
                        manifest_definition[
                            "runtime_type"
                        ]
                    ),
                    isolation_mode=(
                        manifest_definition[
                            "isolation_mode"
                        ]
                    ),
                    runtime_version=(
                        manifest_definition[
                            "runtime_version"
                        ]
                    ),
                    endpoint=(
                        manifest_definition[
                            "endpoint"
                        ]
                    ),
                    supported_regions=(
                        manifest_definition[
                            "supported_regions"
                        ]
                    ),
                    supported_models=(
                        manifest_definition[
                            "supported_models"
                        ]
                    ),
                    permissions=(
                        manifest_definition[
                            "permissions"
                        ]
                    ),
                    resource_limits=(
                        manifest_definition[
                            "resource_limits"
                        ]
                    ),
                    observability=(
                        manifest_definition[
                            "observability"
                        ]
                    ),
                    retry_policy=(
                        manifest_definition[
                            "retry_policy"
                        ]
                    ),
                    labels=(
                        manifest_definition[
                            "labels"
                        ]
                    ),
                    metadata=(
                        manifest_definition[
                            "metadata"
                        ]
                    ),
                    created_at=datetime.now(
                        tz=UTC,
                    ),
                    updated_at=datetime.now(
                        tz=UTC,
                    ),
                )

                loaded_manifests[
                    manifest.agent_id
                ] = manifest

                logger.info(
                    "Discovery manifest loaded",
                    extra={
                        "agent_id": (
                            manifest.agent_id
                        ),
                        "capability_id": (
                            manifest
                            .capability_id
                        ),
                    },
                )

            self.manifests = (
                loaded_manifests
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Discovery manifests loaded",
                extra={
                    "registered_agents": len(
                        loaded_manifests
                    ),
                },
            )

    async def discover_agent(
        self,
        capability_id: str,
        region: str | None = None,
        model: str | None = None,
        execution_mode: (
            AgentExecutionMode
            | None
        ) = None,
    ) -> AgentDiscoveryResult:

        async with self.discovery_lock:

            logger.info(
                "Discovering agent",
                extra={
                    "capability_id": (
                        capability_id
                    ),
                    "region": region,
                    "model": model,
                },
            )

            self.total_discoveries += 1

            matching_manifests = [
                manifest
                for manifest in (
                    self.manifests
                    .values()
                )
                if (
                    manifest
                    .capability_id
                    == capability_id
                )
                and (
                    manifest.status
                    == AgentStatus.ACTIVE
                )
            ]

            if (
                execution_mode
                is not None
            ):

                matching_manifests = [
                    manifest
                    for manifest in (
                        matching_manifests
                    )
                    if (
                        manifest
                        .execution_mode
                        == execution_mode
                    )
                ]

            if not matching_manifests:

                self.failed_discoveries += 1

                logger.info(
                    "Agent discovery failed",
                    extra={
                        "capability_id": (
                            capability_id
                        ),
                        "reason": (
                            "no_matching_agents"
                        ),
                    },
                )

                return AgentDiscoveryResult(
                    agent_id=None,
                    agent_slug=None,
                    capability_id=(
                        capability_id
                    ),
                    execution_mode=None,
                    runtime_type=None,
                    endpoint=None,
                    discovery_strategy=(
                        DiscoveryStrategy
                        .CAPABILITY_MATCH
                    ),
                    discovery_status=(
                        DiscoveryStatus
                        .UNAVAILABLE
                    ),
                    matched_region=region,
                    matched_model=model,
                    discovered_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "failure_reason": (
                            "no_matching_agents"
                        ),
                    },
                )

            selected_manifest = (
                matching_manifests[0]
            )

            discovery_strategy = (
                DiscoveryStrategy
                .CAPABILITY_MATCH
            )

            if region is not None:

                regional_matches = [
                    manifest
                    for manifest in (
                        matching_manifests
                    )
                    if (
                        region
                        in manifest
                        .supported_regions
                    )
                ]

                if regional_matches:

                    selected_manifest = (
                        regional_matches[0]
                    )

                    discovery_strategy = (
                        DiscoveryStrategy
                        .REGION_AWARE
                    )

            if model is not None:

                model_matches = [
                    manifest
                    for manifest in (
                        matching_manifests
                    )
                    if (
                        model
                        in manifest
                        .supported_models
                    )
                ]

                if model_matches:

                    selected_manifest = (
                        model_matches[0]
                    )

                    discovery_strategy = (
                        DiscoveryStrategy
                        .MODEL_AWARE
                    )

            discovery_status = (
                DiscoveryStatus
                .DISCOVERED
            )

            if (
                selected_manifest.status
                == AgentStatus.DEGRADED
            ):

                discovery_status = (
                    DiscoveryStatus
                    .DEGRADED
                )

                self.degraded_discoveries += 1

            self.successful_discoveries += 1

            result = (
                AgentDiscoveryResult(
                    agent_id=(
                        selected_manifest
                        .agent_id
                    ),
                    agent_slug=(
                        selected_manifest
                        .agent_slug
                    ),
                    capability_id=(
                        selected_manifest
                        .capability_id
                    ),
                    execution_mode=(
                        selected_manifest
                        .execution_mode
                        .value
                    ),
                    runtime_type=(
                        selected_manifest
                        .runtime_type
                    ),
                    endpoint=(
                        selected_manifest
                        .endpoint
                    ),
                    discovery_strategy=(
                        discovery_strategy
                    ),
                    discovery_status=(
                        discovery_status
                    ),
                    matched_region=(
                        region
                    ),
                    matched_model=model,
                    discovered_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "runtime_version": (
                            selected_manifest
                            .runtime_version
                        ),
                        "isolation_mode": (
                            selected_manifest
                            .isolation_mode
                        ),
                    },
                )
            )

            logger.info(
                "Agent discovered",
                extra={
                    "agent_id": (
                        selected_manifest
                        .agent_id
                    ),
                    "capability_id": (
                        capability_id
                    ),
                    "strategy": (
                        discovery_strategy
                        .value
                    ),
                },
            )

            return result

    async def list_agents(
        self,
    ) -> list[AgentManifest]:

        async with self.discovery_lock:

            manifests = list(
                self.manifests
                .values()
            )

            logger.info(
                "Discovery agents listed",
                extra={
                    "agent_count": len(
                        manifests
                    ),
                },
            )

            return manifests

    def metrics(
        self,
    ) -> AgentDiscoveryMetrics:

        degraded_agents = sum(
            1
            for manifest in (
                self.manifests
                .values()
            )
            if (
                manifest.status
                == AgentStatus.DEGRADED
            )
        )

        return AgentDiscoveryMetrics(
            total_discoveries=(
                self.total_discoveries
            ),
            successful_discoveries=(
                self
                .successful_discoveries
            ),
            failed_discoveries=(
                self.failed_discoveries
            ),
            degraded_discoveries=(
                self
                .degraded_discoveries
            ),
            failover_discoveries=(
                self
                .failover_discoveries
            ),
            registered_agents=len(
                self.manifests
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "manifest_path": str(
                self.manifest_path
            ),
            "registered_agents": {
                agent_id: (
                    manifest.snapshot()
                )
                for (
                    agent_id,
                    manifest
                ) in (
                    self.manifests
                    .items()
                )
            },
            "metrics": (
                self.metrics()
                .snapshot()
            ),
            "created_at": (
                self.created_at
                .isoformat()
            ),
            "updated_at": (
                self.updated_at
                .isoformat()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


async def create_agent_discovery(
    manifest_path: Path,
) -> AgentDiscovery:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    discovery = AgentDiscovery(
        manifest_path=manifest_path,
        manifests={},
        discovery_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    await discovery.load_manifests()

    logger.info(
        "Agent discovery created",
        extra={
            "manifest_path": str(
                manifest_path
            ),
        },
    )

    return discovery