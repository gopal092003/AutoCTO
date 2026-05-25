from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

import structlog

from loader.discovery import (
    DiscoveryStatus,
)
from loader.discovery import (
    PluginDiscovery,
)
from registry.registry import (
    PluginRegistration,
)
from registry.registry import (
    PluginRuntime,
)
from registry.registry import (
    PluginStatus,
)


logger = structlog.get_logger(__name__)


class LoaderStatus(str, Enum):

    PENDING = "pending"

    LOADING = "loading"

    ACTIVE = "active"

    DEGRADED = "degraded"

    UNLOADED = "unloaded"

    FAILED = "failed"


class LoadStrategy(str, Enum):

    EAGER = "eager"

    LAZY = "lazy"

    ON_DEMAND = "on_demand"

    PREWARMED = "prewarmed"


class RuntimeBinding(str, Enum):

    LOCAL = "local"

    SANDBOX = "sandbox"

    WASM = "wasm"

    REMOTE = "remote"


@dataclass(slots=True)
class LoadedPlugin:

    load_id: str

    plugin_id: str

    plugin_slug: str

    tenant_id: str

    runtime: PluginRuntime

    runtime_binding: RuntimeBinding

    load_strategy: LoadStrategy

    status: LoaderStatus

    current_version: str

    entrypoint: str

    checksum: str

    active_sessions: int

    total_invocations: int

    failed_invocations: int

    average_latency_ms: float

    labels: dict[str, str]

    metadata: dict[str, str]

    loaded_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.status = (
            LoaderStatus.ACTIVE
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def degrade(self) -> None:

        self.status = (
            LoaderStatus.DEGRADED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def unload(self) -> None:

        self.status = (
            LoaderStatus.UNLOADED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(self) -> None:

        self.status = (
            LoaderStatus.FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def record_invocation(
        self,
        latency_ms: float,
        successful: bool,
    ) -> None:

        self.total_invocations += 1

        self.average_latency_ms = (
            (
                self.average_latency_ms
                + latency_ms
            )
            / 2
        )

        if not successful:

            self.failed_invocations += 1

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "load_id": self.load_id,
            "plugin_id": self.plugin_id,
            "plugin_slug": (
                self.plugin_slug
            ),
            "tenant_id": self.tenant_id,
            "runtime": (
                self.runtime.value
            ),
            "runtime_binding": (
                self.runtime_binding
                .value
            ),
            "load_strategy": (
                self.load_strategy
                .value
            ),
            "status": (
                self.status.value
            ),
            "current_version": (
                self.current_version
            ),
            "entrypoint": (
                self.entrypoint
            ),
            "checksum": self.checksum,
            "active_sessions": (
                self.active_sessions
            ),
            "total_invocations": (
                self.total_invocations
            ),
            "failed_invocations": (
                self.failed_invocations
            ),
            "average_latency_ms": (
                self.average_latency_ms
            ),
            "labels": self.labels,
            "metadata": self.metadata,
            "loaded_at": (
                self.loaded_at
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
class PluginLoadResult:

    load_id: str | None

    plugin_id: str | None

    plugin_slug: str | None

    runtime_binding: str | None

    status: LoaderStatus

    successful: bool

    loaded_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "load_id": self.load_id,
            "plugin_id": self.plugin_id,
            "plugin_slug": (
                self.plugin_slug
            ),
            "runtime_binding": (
                self.runtime_binding
            ),
            "status": (
                self.status.value
            ),
            "successful": (
                self.successful
            ),
            "loaded_at": (
                self.loaded_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class LoaderMetrics:

    total_loaded_plugins: int

    active_plugins: int

    degraded_plugins: int

    failed_plugins: int

    unloaded_plugins: int

    total_invocations: int

    failed_invocations: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_loaded_plugins": (
                self
                .total_loaded_plugins
            ),
            "active_plugins": (
                self.active_plugins
            ),
            "degraded_plugins": (
                self.degraded_plugins
            ),
            "failed_plugins": (
                self.failed_plugins
            ),
            "unloaded_plugins": (
                self.unloaded_plugins
            ),
            "total_invocations": (
                self.total_invocations
            ),
            "failed_invocations": (
                self.failed_invocations
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PluginLoader:

    discovery: PluginDiscovery

    loaded_plugins: dict[
        str,
        LoadedPlugin
    ]

    loader_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def load_plugin(
        self,
        plugin: PluginRegistration,
        runtime_binding: (
            RuntimeBinding
        ),
        load_strategy: (
            LoadStrategy
        ),
    ) -> PluginLoadResult:

        async with self.loader_lock:

            logger.info(
                "Loading plugin",
                extra={
                    "plugin_id": (
                        plugin.plugin_id
                    ),
                    "plugin_slug": (
                        plugin.plugin_slug
                    ),
                    "runtime_binding": (
                        runtime_binding
                        .value
                    ),
                },
            )

            if (
                plugin.status
                != PluginStatus.ACTIVE
            ):

                logger.info(
                    "Plugin load rejected",
                    extra={
                        "plugin_id": (
                            plugin.plugin_id
                        ),
                        "status": (
                            plugin.status
                            .value
                        ),
                    },
                )

                return PluginLoadResult(
                    load_id=None,
                    plugin_id=(
                        plugin.plugin_id
                    ),
                    plugin_slug=(
                        plugin.plugin_slug
                    ),
                    runtime_binding=None,
                    status=(
                        LoaderStatus
                        .FAILED
                    ),
                    successful=False,
                    loaded_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "reason": (
                            "plugin_not_active"
                        ),
                    },
                )

            current_timestamp = (
                datetime.now(
                    tz=UTC,
                )
            )

            loaded_plugin = (
                LoadedPlugin(
                    load_id=str(
                        uuid4()
                    ),
                    plugin_id=(
                        plugin.plugin_id
                    ),
                    plugin_slug=(
                        plugin.plugin_slug
                    ),
                    tenant_id=(
                        plugin.tenant_id
                    ),
                    runtime=(
                        plugin.runtime
                    ),
                    runtime_binding=(
                        runtime_binding
                    ),
                    load_strategy=(
                        load_strategy
                    ),
                    status=(
                        LoaderStatus
                        .LOADING
                    ),
                    current_version=(
                        plugin
                        .current_version
                    ),
                    entrypoint=(
                        plugin.entrypoint
                    ),
                    checksum=(
                        plugin.checksum
                    ),
                    active_sessions=0,
                    total_invocations=0,
                    failed_invocations=0,
                    average_latency_ms=0.0,
                    labels=plugin.tags,
                    metadata=(
                        plugin.metadata
                    ),
                    loaded_at=(
                        current_timestamp
                    ),
                    updated_at=(
                        current_timestamp
                    ),
                )
            )

            loaded_plugin.activate()

            self.loaded_plugins[
                loaded_plugin.load_id
            ] = loaded_plugin

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Plugin loaded",
                extra={
                    "load_id": (
                        loaded_plugin
                        .load_id
                    ),
                    "plugin_id": (
                        plugin.plugin_id
                    ),
                },
            )

            return PluginLoadResult(
                load_id=(
                    loaded_plugin.load_id
                ),
                plugin_id=(
                    plugin.plugin_id
                ),
                plugin_slug=(
                    plugin.plugin_slug
                ),
                runtime_binding=(
                    runtime_binding
                    .value
                ),
                status=(
                    LoaderStatus.ACTIVE
                ),
                successful=True,
                loaded_at=(
                    datetime.now(
                        tz=UTC,
                    )
                ),
                metadata={
                    "load_strategy": (
                        load_strategy
                        .value
                    ),
                },
            )

    async def discover_and_load(
        self,
        tenant_id: str,
        plugin_type: str,
        runtime: (
            PluginRuntime
            | None
        ) = None,
    ) -> PluginLoadResult:

        async with self.loader_lock:

            logger.info(
                "Discovering and loading plugin",
                extra={
                    "tenant_id": (
                        tenant_id
                    ),
                    "plugin_type": (
                        plugin_type
                    ),
                },
            )

            discovery_result = (
                await self.discovery
                .discover_plugin(
                    tenant_id=(
                        tenant_id
                    ),
                    plugin_type=plugin_type,
                    runtime=runtime,
                )
            )

            if (
                discovery_result
                .discovery_status
                == DiscoveryStatus
                .UNAVAILABLE
            ):

                logger.info(
                    "Plugin discovery unavailable",
                    extra={
                        "tenant_id": (
                            tenant_id
                        ),
                        "plugin_type": (
                            plugin_type
                        ),
                    },
                )

                return PluginLoadResult(
                    load_id=None,
                    plugin_id=None,
                    plugin_slug=None,
                    runtime_binding=None,
                    status=(
                        LoaderStatus
                        .FAILED
                    ),
                    successful=False,
                    loaded_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "reason": (
                            "plugin_not_discovered"
                        ),
                    },
                )

            plugin = (
                await self
                ._resolve_plugin(
                    plugin_id=(
                        discovery_result
                        .plugin_id
                    ),
                )
            )

            if plugin is None:

                return PluginLoadResult(
                    load_id=None,
                    plugin_id=None,
                    plugin_slug=None,
                    runtime_binding=None,
                    status=(
                        LoaderStatus
                        .FAILED
                    ),
                    successful=False,
                    loaded_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "reason": (
                            "plugin_resolution_failed"
                        ),
                    },
                )

            runtime_binding = (
                self
                ._resolve_runtime_binding(
                    runtime=(
                        plugin.runtime
                    ),
                )
            )

            return await self.load_plugin(
                plugin=plugin,
                runtime_binding=(
                    runtime_binding
                ),
                load_strategy=(
                    LoadStrategy
                    .ON_DEMAND
                ),
            )

    async def unload_plugin(
        self,
        load_id: str,
    ) -> bool:

        async with self.loader_lock:

            loaded_plugin = (
                self.loaded_plugins.get(
                    load_id,
                )
            )

            if loaded_plugin is None:

                logger.info(
                    "Plugin unload skipped",
                    extra={
                        "load_id": (
                            load_id
                        ),
                        "reason": (
                            "load_not_found"
                        ),
                    },
                )

                return False

            loaded_plugin.unload()

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Plugin unloaded",
                extra={
                    "load_id": (
                        load_id
                    ),
                    "plugin_id": (
                        loaded_plugin
                        .plugin_id
                    ),
                },
            )

            return True

    async def record_invocation(
        self,
        load_id: str,
        latency_ms: float,
        successful: bool,
    ) -> bool:

        async with self.loader_lock:

            loaded_plugin = (
                self.loaded_plugins.get(
                    load_id,
                )
            )

            if loaded_plugin is None:

                logger.info(
                    "Invocation record skipped",
                    extra={
                        "load_id": (
                            load_id
                        ),
                        "reason": (
                            "load_not_found"
                        ),
                    },
                )

                return False

            loaded_plugin.record_invocation(
                latency_ms=latency_ms,
                successful=successful,
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Plugin invocation recorded",
                extra={
                    "load_id": (
                        load_id
                    ),
                    "successful": (
                        successful
                    ),
                },
            )

            return True

    async def _resolve_plugin(
        self,
        plugin_id: str | None,
    ) -> (
        PluginRegistration
        | None
    ):

        if plugin_id is None:

            return None

        for plugin in (
            self.discovery
            .plugins
            .values()
        ):

            if (
                plugin.plugin_id
                == plugin_id
            ):

                return plugin

        return None

    def _resolve_runtime_binding(
        self,
        runtime: PluginRuntime,
    ) -> RuntimeBinding:

        if (
            runtime
            == PluginRuntime.WASM
        ):

            return RuntimeBinding.WASM

        if (
            runtime
            == PluginRuntime
            .CONTAINER
        ):

            return RuntimeBinding
            .SANDBOX

        if (
            runtime
            == PluginRuntime
            .REMOTE
        ):

            return RuntimeBinding
            .REMOTE

        return RuntimeBinding.LOCAL

    def metrics(
        self,
    ) -> LoaderMetrics:

        active_plugins = 0

        degraded_plugins = 0

        failed_plugins = 0

        unloaded_plugins = 0

        total_invocations = 0

        failed_invocations = 0

        for loaded_plugin in (
            self.loaded_plugins
            .values()
        ):

            total_invocations += (
                loaded_plugin
                .total_invocations
            )

            failed_invocations += (
                loaded_plugin
                .failed_invocations
            )

            if (
                loaded_plugin.status
                == LoaderStatus.ACTIVE
            ):

                active_plugins += 1

            elif (
                loaded_plugin.status
                == LoaderStatus
                .DEGRADED
            ):

                degraded_plugins += 1

            elif (
                loaded_plugin.status
                == LoaderStatus.FAILED
            ):

                failed_plugins += 1

            elif (
                loaded_plugin.status
                == LoaderStatus
                .UNLOADED
            ):

                unloaded_plugins += 1

        return LoaderMetrics(
            total_loaded_plugins=len(
                self.loaded_plugins
            ),
            active_plugins=(
                active_plugins
            ),
            degraded_plugins=(
                degraded_plugins
            ),
            failed_plugins=(
                failed_plugins
            ),
            unloaded_plugins=(
                unloaded_plugins
            ),
            total_invocations=(
                total_invocations
            ),
            failed_invocations=(
                failed_invocations
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "loaded_plugins": {
                load_id: (
                    plugin.snapshot()
                )
                for (
                    load_id,
                    plugin
                ) in (
                    self.loaded_plugins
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


def create_plugin_loader(
    discovery: PluginDiscovery,
) -> PluginLoader:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    loader = PluginLoader(
        discovery=discovery,
        loaded_plugins={},
        loader_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Plugin loader created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return loader