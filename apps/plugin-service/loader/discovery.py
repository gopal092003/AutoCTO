from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

import structlog

from registry.registry import (
    PluginRegistration,
)
from registry.registry import (
    PluginRuntime,
)
from registry.registry import (
    PluginStatus,
)
from registry.registry import (
    PluginType,
)


logger = structlog.get_logger(__name__)


class DiscoveryStrategy(str, Enum):

    TENANT_AWARE = "tenant_aware"

    RUNTIME_AWARE = "runtime_aware"

    REGION_AWARE = "region_aware"

    MODEL_AWARE = "model_aware"

    FAILOVER = "failover"


class DiscoveryStatus(str, Enum):

    DISCOVERED = "discovered"

    DEGRADED = "degraded"

    UNAVAILABLE = "unavailable"

    FAILED = "failed"


@dataclass(slots=True)
class PluginDiscoveryResult:

    plugin_id: str | None

    plugin_slug: str | None

    plugin_name: str | None

    plugin_type: str | None

    runtime: str | None

    current_version: str | None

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
            "plugin_id": (
                self.plugin_id
            ),
            "plugin_slug": (
                self.plugin_slug
            ),
            "plugin_name": (
                self.plugin_name
            ),
            "plugin_type": (
                self.plugin_type
            ),
            "runtime": self.runtime,
            "current_version": (
                self.current_version
            ),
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
class DiscoveryMetrics:

    total_discoveries: int

    successful_discoveries: int

    failed_discoveries: int

    degraded_discoveries: int

    active_plugins: int

    registered_plugins: int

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
            "active_plugins": (
                self.active_plugins
            ),
            "registered_plugins": (
                self
                .registered_plugins
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PluginDiscovery:

    plugins: dict[
        str,
        PluginRegistration
    ]

    discovery_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    total_discoveries: int = 0

    successful_discoveries: int = 0

    failed_discoveries: int = 0

    degraded_discoveries: int = 0

    async def register_plugin(
        self,
        plugin: PluginRegistration,
    ) -> None:

        async with self.discovery_lock:

            self.plugins[
                plugin.plugin_id
            ] = plugin

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Plugin registered for discovery",
                extra={
                    "plugin_id": (
                        plugin.plugin_id
                    ),
                    "plugin_slug": (
                        plugin.plugin_slug
                    ),
                },
            )

    async def discover_plugin(
        self,
        tenant_id: str,
        plugin_type: PluginType,
        runtime: (
            PluginRuntime
            | None
        ) = None,
        region: str | None = None,
        model: str | None = None,
    ) -> PluginDiscoveryResult:

        async with self.discovery_lock:

            logger.info(
                "Discovering plugin",
                extra={
                    "tenant_id": (
                        tenant_id
                    ),
                    "plugin_type": (
                        plugin_type
                        .value
                    ),
                    "runtime": (
                        runtime.value
                        if (
                            runtime
                            is not None
                        )
                        else None
                    ),
                },
            )

            self.total_discoveries += 1

            matching_plugins = [
                plugin
                for plugin in (
                    self.plugins.values()
                )
                if (
                    plugin.tenant_id
                    == tenant_id
                )
                and (
                    plugin.plugin_type
                    == plugin_type
                )
                and (
                    plugin.status
                    == PluginStatus
                    .ACTIVE
                )
            ]

            if runtime is not None:

                matching_plugins = [
                    plugin
                    for plugin in (
                        matching_plugins
                    )
                    if (
                        plugin.runtime
                        == runtime
                    )
                ]

            if not matching_plugins:

                self.failed_discoveries += 1

                logger.info(
                    "Plugin discovery failed",
                    extra={
                        "tenant_id": (
                            tenant_id
                        ),
                        "plugin_type": (
                            plugin_type
                            .value
                        ),
                        "reason": (
                            "no_matching_plugins"
                        ),
                    },
                )

                return (
                    PluginDiscoveryResult(
                        plugin_id=None,
                        plugin_slug=None,
                        plugin_name=None,
                        plugin_type=(
                            plugin_type
                            .value
                        ),
                        runtime=None,
                        current_version=None,
                        discovery_strategy=(
                            DiscoveryStrategy
                            .TENANT_AWARE
                        ),
                        discovery_status=(
                            DiscoveryStatus
                            .UNAVAILABLE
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
                            "failure_reason": (
                                "no_matching_plugins"
                            ),
                        },
                    )
                )

            selected_plugin = (
                matching_plugins[0]
            )

            discovery_strategy = (
                DiscoveryStrategy
                .TENANT_AWARE
            )

            if runtime is not None:

                discovery_strategy = (
                    DiscoveryStrategy
                    .RUNTIME_AWARE
                )

            if region is not None:

                regional_matches = [
                    plugin
                    for plugin in (
                        matching_plugins
                    )
                    if (
                        region
                        in plugin
                        .supported_regions
                    )
                ]

                if regional_matches:

                    selected_plugin = (
                        regional_matches[0]
                    )

                    discovery_strategy = (
                        DiscoveryStrategy
                        .REGION_AWARE
                    )

            if model is not None:

                model_matches = [
                    plugin
                    for plugin in (
                        matching_plugins
                    )
                    if (
                        model
                        in plugin
                        .supported_models
                    )
                ]

                if model_matches:

                    selected_plugin = (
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
                selected_plugin.status
                == PluginStatus
                .DEGRADED
            ):

                discovery_status = (
                    DiscoveryStatus
                    .DEGRADED
                )

                self.degraded_discoveries += 1

            self.successful_discoveries += 1

            discovery_result = (
                PluginDiscoveryResult(
                    plugin_id=(
                        selected_plugin
                        .plugin_id
                    ),
                    plugin_slug=(
                        selected_plugin
                        .plugin_slug
                    ),
                    plugin_name=(
                        selected_plugin
                        .plugin_name
                    ),
                    plugin_type=(
                        selected_plugin
                        .plugin_type
                        .value
                    ),
                    runtime=(
                        selected_plugin
                        .runtime
                        .value
                    ),
                    current_version=(
                        selected_plugin
                        .current_version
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
                        "tenant_id": (
                            tenant_id
                        ),
                        "organization_id": (
                            selected_plugin
                            .organization_id
                        ),
                    },
                )
            )

            logger.info(
                "Plugin discovered",
                extra={
                    "plugin_id": (
                        selected_plugin
                        .plugin_id
                    ),
                    "strategy": (
                        discovery_strategy
                        .value
                    ),
                },
            )

            return discovery_result

    async def list_plugins(
        self,
    ) -> list[PluginRegistration]:

        async with self.discovery_lock:

            plugins = list(
                self.plugins.values()
            )

            logger.info(
                "Discovery plugins listed",
                extra={
                    "plugin_count": (
                        len(plugins)
                    ),
                },
            )

            return plugins

    def metrics(
        self,
    ) -> DiscoveryMetrics:

        active_plugins = sum(
            1
            for plugin in (
                self.plugins.values()
            )
            if (
                plugin.status
                == PluginStatus
                .ACTIVE
            )
        )

        return DiscoveryMetrics(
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
            active_plugins=(
                active_plugins
            ),
            registered_plugins=len(
                self.plugins
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "plugins": {
                plugin_id: (
                    plugin.snapshot()
                )
                for (
                    plugin_id,
                    plugin
                ) in (
                    self.plugins.items()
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


def create_plugin_discovery(
) -> PluginDiscovery:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    discovery = PluginDiscovery(
        plugins={},
        discovery_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Plugin discovery created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return discovery