from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

import structlog

from registry.versioning import (
    CompatibilityMode,
)
from registry.versioning import (
    PluginVersion,
)
from registry.versioning import (
    PluginVersionRegistry,
)
from registry.versioning import (
    ReleaseChannel,
)
from registry.versioning import (
    VersionStatus,
)
from registry.versioning import (
    create_plugin_version_registry,
)


logger = structlog.get_logger(__name__)


class PluginStatus(str, Enum):

    PENDING = "pending"

    ACTIVE = "active"

    DEGRADED = "degraded"

    DISABLED = "disabled"

    FAILED = "failed"

    ARCHIVED = "archived"


class PluginType(str, Enum):

    TOOL = "tool"

    CONNECTOR = "connector"

    RUNTIME = "runtime"

    OBSERVABILITY = "observability"

    SECURITY = "security"

    AI = "ai"


class PluginRuntime(str, Enum):

    PYTHON = "python"

    WASM = "wasm"

    CONTAINER = "container"

    REMOTE = "remote"


@dataclass(slots=True)
class PluginRegistration:

    plugin_id: str

    plugin_name: str

    plugin_slug: str

    plugin_type: PluginType

    runtime: PluginRuntime

    status: PluginStatus

    tenant_id: str

    organization_id: str

    current_version: str

    entrypoint: str

    checksum: str

    description: str

    permissions: list[str]

    supported_regions: list[str]

    supported_models: list[str]

    tags: dict[str, str]

    metadata: dict[str, str]

    registered_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.status = (
            PluginStatus.ACTIVE
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def degrade(self) -> None:

        self.status = (
            PluginStatus.DEGRADED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def disable(self) -> None:

        self.status = (
            PluginStatus.DISABLED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(self) -> None:

        self.status = (
            PluginStatus.FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def archive(self) -> None:

        self.status = (
            PluginStatus.ARCHIVED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "plugin_id": self.plugin_id,
            "plugin_name": (
                self.plugin_name
            ),
            "plugin_slug": (
                self.plugin_slug
            ),
            "plugin_type": (
                self.plugin_type
                .value
            ),
            "runtime": (
                self.runtime.value
            ),
            "status": (
                self.status.value
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "current_version": (
                self.current_version
            ),
            "entrypoint": (
                self.entrypoint
            ),
            "checksum": self.checksum,
            "description": (
                self.description
            ),
            "permissions": (
                self.permissions
            ),
            "supported_regions": (
                self.supported_regions
            ),
            "supported_models": (
                self.supported_models
            ),
            "tags": self.tags,
            "metadata": self.metadata,
            "registered_at": (
                self.registered_at
                .isoformat()
            ),
            "updated_at": (
                self.updated_at
                .isoformat()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PluginRegistryMetrics:

    total_plugins: int

    active_plugins: int

    degraded_plugins: int

    disabled_plugins: int

    failed_plugins: int

    archived_plugins: int

    total_versions: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_plugins": (
                self.total_plugins
            ),
            "active_plugins": (
                self.active_plugins
            ),
            "degraded_plugins": (
                self
                .degraded_plugins
            ),
            "disabled_plugins": (
                self
                .disabled_plugins
            ),
            "failed_plugins": (
                self.failed_plugins
            ),
            "archived_plugins": (
                self
                .archived_plugins
            ),
            "total_versions": (
                self.total_versions
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PluginRegistry:

    version_registry: (
        PluginVersionRegistry
    )

    plugins: dict[
        str,
        PluginRegistration
    ]

    registry_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def register_plugin(
        self,
        plugin_name: str,
        plugin_slug: str,
        plugin_type: PluginType,
        runtime: PluginRuntime,
        tenant_id: str,
        organization_id: str,
        semantic_version: str,
        release_channel: (
            ReleaseChannel
        ),
        compatibility_mode: (
            CompatibilityMode
        ),
        entrypoint: str,
        checksum: str,
        artifact_uri: str,
        runtime_version: str,
        sdk_version: str,
        api_version: str,
        description: str,
        permissions: list[str],
        supported_regions: (
            list[str]
        ),
        supported_models: (
            list[str]
        ),
        tags: (
            dict[str, str]
            | None
        ) = None,
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> PluginRegistration:

        async with self.registry_lock:

            logger.info(
                "Registering plugin",
                extra={
                    "plugin_name": (
                        plugin_name
                    ),
                    "tenant_id": (
                        tenant_id
                    ),
                    "runtime": (
                        runtime.value
                    ),
                },
            )

            current_timestamp = (
                datetime.now(
                    tz=UTC,
                )
            )

            plugin_id = str(
                uuid4()
            )

            plugin = PluginRegistration(
                plugin_id=plugin_id,
                plugin_name=plugin_name,
                plugin_slug=plugin_slug,
                plugin_type=plugin_type,
                runtime=runtime,
                status=(
                    PluginStatus
                    .PENDING
                ),
                tenant_id=tenant_id,
                organization_id=(
                    organization_id
                ),
                current_version=(
                    semantic_version
                ),
                entrypoint=entrypoint,
                checksum=checksum,
                description=description,
                permissions=permissions,
                supported_regions=(
                    supported_regions
                ),
                supported_models=(
                    supported_models
                ),
                tags=tags or {},
                metadata=metadata or {},
                registered_at=(
                    current_timestamp
                ),
                updated_at=(
                    current_timestamp
                ),
            )

            plugin.activate()

            self.plugins[
                plugin.plugin_id
            ] = plugin

            await self.version_registry.register_version(
                plugin_id=plugin_id,
                plugin_name=plugin_name,
                semantic_version=(
                    semantic_version
                ),
                release_channel=(
                    release_channel
                ),
                compatibility_mode=(
                    compatibility_mode
                ),
                checksum=checksum,
                artifact_uri=(
                    artifact_uri
                ),
                runtime_version=(
                    runtime_version
                ),
                sdk_version=(
                    sdk_version
                ),
                api_version=(
                    api_version
                ),
                migration_required=False,
                breaking_changes=False,
                supported_platforms=[
                    runtime.value
                ],
                dependencies=[],
                labels=tags or {},
                metadata=metadata or {},
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Plugin registered",
                extra={
                    "plugin_id": (
                        plugin.plugin_id
                    ),
                    "plugin_slug": (
                        plugin.plugin_slug
                    ),
                    "version": (
                        semantic_version
                    ),
                },
            )

            return plugin

    async def update_plugin_version(
        self,
        plugin_id: str,
        semantic_version: str,
        release_channel: (
            ReleaseChannel
        ),
        compatibility_mode: (
            CompatibilityMode
        ),
        checksum: str,
        artifact_uri: str,
        runtime_version: str,
        sdk_version: str,
        api_version: str,
        migration_required: bool,
        breaking_changes: bool,
    ) -> PluginVersion:

        async with self.registry_lock:

            plugin = self.plugins.get(
                plugin_id,
            )

            if plugin is None:

                raise ValueError(
                    "Plugin not found"
                )

            logger.info(
                "Updating plugin version",
                extra={
                    "plugin_id": (
                        plugin_id
                    ),
                    "semantic_version": (
                        semantic_version
                    ),
                },
            )

            plugin.current_version = (
                semantic_version
            )

            plugin.updated_at = (
                datetime.now(
                    tz=UTC,
                )
            )

            plugin_version = (
                await self
                .version_registry
                .register_version(
                    plugin_id=plugin_id,
                    plugin_name=(
                        plugin
                        .plugin_name
                    ),
                    semantic_version=(
                        semantic_version
                    ),
                    release_channel=(
                        release_channel
                    ),
                    compatibility_mode=(
                        compatibility_mode
                    ),
                    checksum=checksum,
                    artifact_uri=(
                        artifact_uri
                    ),
                    runtime_version=(
                        runtime_version
                    ),
                    sdk_version=(
                        sdk_version
                    ),
                    api_version=(
                        api_version
                    ),
                    migration_required=(
                        migration_required
                    ),
                    breaking_changes=(
                        breaking_changes
                    ),
                    supported_platforms=[
                        plugin
                        .runtime
                        .value
                    ],
                    dependencies=[],
                    labels=(
                        plugin.tags
                    ),
                    metadata=(
                        plugin.metadata
                    ),
                )
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Plugin version updated",
                extra={
                    "plugin_id": (
                        plugin_id
                    ),
                    "version_id": (
                        plugin_version
                        .version_id
                    ),
                },
            )

            return plugin_version

    async def get_plugin(
        self,
        plugin_id: str,
    ) -> (
        PluginRegistration
        | None
    ):

        async with self.registry_lock:

            plugin = self.plugins.get(
                plugin_id,
            )

            logger.info(
                "Plugin retrieved",
                extra={
                    "plugin_id": (
                        plugin_id
                    ),
                    "plugin_found": (
                        plugin
                        is not None
                    ),
                },
            )

            return plugin

    async def list_plugins(
        self,
        tenant_id: str | None = None,
        plugin_type: (
            PluginType
            | None
        ) = None,
    ) -> list[PluginRegistration]:

        async with self.registry_lock:

            plugins = list(
                self.plugins.values()
            )

            if tenant_id is not None:

                plugins = [
                    plugin
                    for plugin in (
                        plugins
                    )
                    if (
                        plugin.tenant_id
                        == tenant_id
                    )
                ]

            if plugin_type is not None:

                plugins = [
                    plugin
                    for plugin in (
                        plugins
                    )
                    if (
                        plugin.plugin_type
                        == plugin_type
                    )
                ]

            logger.info(
                "Plugins listed",
                extra={
                    "plugin_count": (
                        len(plugins)
                    ),
                    "tenant_id": (
                        tenant_id
                    ),
                    "plugin_type": (
                        plugin_type
                        .value
                        if (
                            plugin_type
                            is not None
                        )
                        else None
                    ),
                },
            )

            return plugins

    async def disable_plugin(
        self,
        plugin_id: str,
    ) -> bool:

        async with self.registry_lock:

            plugin = self.plugins.get(
                plugin_id,
            )

            if plugin is None:

                logger.info(
                    "Plugin disable skipped",
                    extra={
                        "plugin_id": (
                            plugin_id
                        ),
                        "reason": (
                            "plugin_not_found"
                        ),
                    },
                )

                return False

            plugin.disable()

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Plugin disabled",
                extra={
                    "plugin_id": (
                        plugin_id
                    ),
                    "plugin_slug": (
                        plugin
                        .plugin_slug
                    ),
                },
            )

            return True

    def metrics(
        self,
    ) -> PluginRegistryMetrics:

        active_plugins = 0

        degraded_plugins = 0

        disabled_plugins = 0

        failed_plugins = 0

        archived_plugins = 0

        for plugin in (
            self.plugins.values()
        ):

            if (
                plugin.status
                == PluginStatus.ACTIVE
            ):

                active_plugins += 1

            elif (
                plugin.status
                == PluginStatus
                .DEGRADED
            ):

                degraded_plugins += 1

            elif (
                plugin.status
                == PluginStatus
                .DISABLED
            ):

                disabled_plugins += 1

            elif (
                plugin.status
                == PluginStatus.FAILED
            ):

                failed_plugins += 1

            elif (
                plugin.status
                == PluginStatus
                .ARCHIVED
            ):

                archived_plugins += 1

        return PluginRegistryMetrics(
            total_plugins=len(
                self.plugins
            ),
            active_plugins=(
                active_plugins
            ),
            degraded_plugins=(
                degraded_plugins
            ),
            disabled_plugins=(
                disabled_plugins
            ),
            failed_plugins=(
                failed_plugins
            ),
            archived_plugins=(
                archived_plugins
            ),
            total_versions=len(
                self
                .version_registry
                .versions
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
            "version_registry": (
                self
                .version_registry
                .snapshot()
            ),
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


def create_plugin_registry(
) -> PluginRegistry:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    registry = PluginRegistry(
        version_registry=(
            create_plugin_version_registry()
        ),
        plugins={},
        registry_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Plugin registry created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return registry