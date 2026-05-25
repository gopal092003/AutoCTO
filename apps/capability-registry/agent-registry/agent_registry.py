from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

import structlog
import yaml

from agent_registry.agent_manifest import (
    AgentExecutionMode,
)
from agent_registry.agent_manifest import (
    AgentIsolationMode,
)
from agent_registry.agent_manifest import (
    AgentManifest,
)
from agent_registry.agent_manifest import (
    AgentRuntimeType,
)
from agent_registry.agent_manifest import (
    AgentStatus,
)
from agent_registry.agent_manifest import (
    create_agent_manifest,
)


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class AgentRegistryMetrics:

    total_registered_agents: int

    active_agents: int

    degraded_agents: int

    suspended_agents: int

    failed_agents: int

    supported_regions: int

    supported_models: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_registered_agents": (
                self.total_registered_agents
            ),
            "active_agents": (
                self.active_agents
            ),
            "degraded_agents": (
                self.degraded_agents
            ),
            "suspended_agents": (
                self.suspended_agents
            ),
            "failed_agents": (
                self.failed_agents
            ),
            "supported_regions": (
                self.supported_regions
            ),
            "supported_models": (
                self.supported_models
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class AgentRegistry:

    manifest_path: Path

    agent_manifests: dict[
        str,
        AgentManifest
    ]

    registry_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def load_manifests(
        self,
    ) -> None:

        async with self.registry_lock:

            logger.info(
                "Loading agent manifests",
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

            manifests = (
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
            ) in manifests.items():

                resource_limits = (
                    manifest_definition.get(
                        "resource_limits",
                        {},
                    )
                )

                observability = (
                    manifest_definition.get(
                        "observability",
                        {},
                    )
                )

                retry_policy = (
                    manifest_definition.get(
                        "retry_policy",
                        {},
                    )
                )

                labels = (
                    manifest_definition.get(
                        "labels",
                        {},
                    )
                )

                metadata = (
                    manifest_definition.get(
                        "metadata",
                        {},
                    )
                )

                current_timestamp = (
                    datetime.now(
                        tz=UTC,
                    )
                )

                manifest = (
                    create_agent_manifest(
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
                            AgentRuntimeType(
                                manifest_definition[
                                    "runtime_type"
                                ]
                            )
                        ),
                        isolation_mode=(
                            AgentIsolationMode(
                                manifest_definition[
                                    "isolation_mode"
                                ]
                            )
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
                            resource_limits
                        ),
                        observability=(
                            observability
                        ),
                        retry_policy=(
                            retry_policy
                        ),
                        labels=labels,
                        metadata=metadata,
                        created_at=(
                            current_timestamp
                        ),
                        updated_at=(
                            current_timestamp
                        ),
                    )
                )

                loaded_manifests[
                    manifest.agent_id
                ] = manifest

                logger.info(
                    "Agent manifest loaded",
                    extra={
                        "agent_id": (
                            manifest.agent_id
                        ),
                        "agent_slug": (
                            manifest.agent_slug
                        ),
                        "execution_mode": (
                            manifest
                            .execution_mode
                            .value
                        ),
                    },
                )

            self.agent_manifests = (
                loaded_manifests
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Agent registry loaded",
                extra={
                    "registered_agents": len(
                        loaded_manifests
                    ),
                },
            )

    async def get_agent(
        self,
        agent_id: str,
    ) -> AgentManifest | None:

        async with self.registry_lock:

            agent_manifest = (
                self.agent_manifests.get(
                    agent_id,
                )
            )

            logger.info(
                "Agent manifest retrieved",
                extra={
                    "agent_id": agent_id,
                    "agent_found": (
                        agent_manifest
                        is not None
                    ),
                },
            )

            return agent_manifest

    async def list_agents(
        self,
        execution_mode: (
            AgentExecutionMode
            | None
        ) = None,
    ) -> list[AgentManifest]:

        async with self.registry_lock:

            manifests = list(
                self.agent_manifests
                .values()
            )

            if (
                execution_mode
                is not None
            ):

                manifests = [
                    manifest
                    for manifest in (
                        manifests
                    )
                    if (
                        manifest
                        .execution_mode
                        == execution_mode
                    )
                ]

            logger.info(
                "Agent manifests listed",
                extra={
                    "agent_count": len(
                        manifests
                    ),
                    "execution_mode": (
                        execution_mode
                        .value
                        if (
                            execution_mode
                            is not None
                        )
                        else None
                    ),
                },
            )

            return manifests

    async def deactivate_agent(
        self,
        agent_id: str,
    ) -> bool:

        async with self.registry_lock:

            agent_manifest = (
                self.agent_manifests.get(
                    agent_id,
                )
            )

            if agent_manifest is None:

                logger.info(
                    "Agent deactivation skipped",
                    extra={
                        "agent_id": agent_id,
                        "reason": (
                            "agent_not_found"
                        ),
                    },
                )

                return False

            agent_manifest.disable()

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Agent deactivated",
                extra={
                    "agent_id": (
                        agent_manifest
                        .agent_id
                    ),
                    "agent_slug": (
                        agent_manifest
                        .agent_slug
                    ),
                },
            )

            return True

    async def degrade_agent(
        self,
        agent_id: str,
    ) -> bool:

        async with self.registry_lock:

            agent_manifest = (
                self.agent_manifests.get(
                    agent_id,
                )
            )

            if agent_manifest is None:

                logger.info(
                    "Agent degradation skipped",
                    extra={
                        "agent_id": agent_id,
                        "reason": (
                            "agent_not_found"
                        ),
                    },
                )

                return False

            agent_manifest.degrade()

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Agent degraded",
                extra={
                    "agent_id": (
                        agent_manifest
                        .agent_id
                    ),
                    "agent_slug": (
                        agent_manifest
                        .agent_slug
                    ),
                },
            )

            return True

    def metrics(
        self,
    ) -> AgentRegistryMetrics:

        active_agents = 0

        degraded_agents = 0

        suspended_agents = 0

        failed_agents = 0

        supported_regions: set[
            str
        ] = set()

        supported_models: set[
            str
        ] = set()

        for manifest in (
            self.agent_manifests
            .values()
        ):

            if (
                manifest.status
                == AgentStatus.ACTIVE
            ):

                active_agents += 1

            elif (
                manifest.status
                == AgentStatus.DEGRADED
            ):

                degraded_agents += 1

            elif (
                manifest.status
                == AgentStatus.SUSPENDED
            ):

                suspended_agents += 1

            elif (
                manifest.status
                == AgentStatus.FAILED
            ):

                failed_agents += 1

            for region in (
                manifest
                .supported_regions
            ):

                supported_regions.add(
                    region
                )

            for model in (
                manifest
                .supported_models
            ):

                supported_models.add(
                    model
                )

        return AgentRegistryMetrics(
            total_registered_agents=len(
                self.agent_manifests
            ),
            active_agents=active_agents,
            degraded_agents=(
                degraded_agents
            ),
            suspended_agents=(
                suspended_agents
            ),
            failed_agents=failed_agents,
            supported_regions=len(
                supported_regions
            ),
            supported_models=len(
                supported_models
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "manifest_path": str(
                self.manifest_path
            ),
            "agent_manifests": {
                agent_id: (
                    manifest.snapshot()
                )
                for (
                    agent_id,
                    manifest
                ) in (
                    self.agent_manifests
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


async def create_agent_registry(
    manifest_path: Path,
) -> AgentRegistry:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    registry = AgentRegistry(
        manifest_path=manifest_path,
        agent_manifests={},
        registry_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    await registry.load_manifests()

    logger.info(
        "Agent registry created",
        extra={
            "manifest_path": str(
                manifest_path
            ),
            "registered_agents": len(
                registry
                .agent_manifests
            ),
        },
    )

    return registry