from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

import structlog


logger = structlog.get_logger(__name__)


class VersionStatus(str, Enum):

    DRAFT = "draft"

    ACTIVE = "active"

    DEPRECATED = "deprecated"

    ARCHIVED = "archived"

    FAILED = "failed"


class CompatibilityMode(str, Enum):

    STRICT = "strict"

    BACKWARD = "backward"

    FORWARD = "forward"

    FULL = "full"


class ReleaseChannel(str, Enum):

    STABLE = "stable"

    BETA = "beta"

    CANARY = "canary"

    EXPERIMENTAL = "experimental"


@dataclass(slots=True)
class PluginVersion:

    version_id: str

    plugin_id: str

    plugin_name: str

    semantic_version: str

    release_channel: ReleaseChannel

    compatibility_mode: (
        CompatibilityMode
    )

    status: VersionStatus

    checksum: str

    artifact_uri: str

    runtime_version: str

    sdk_version: str

    api_version: str

    migration_required: bool

    breaking_changes: bool

    supported_platforms: list[str]

    dependencies: list[str]

    labels: dict[str, str]

    metadata: dict[str, str]

    released_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.status = (
            VersionStatus.ACTIVE
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def deprecate(self) -> None:

        self.status = (
            VersionStatus
            .DEPRECATED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def archive(self) -> None:

        self.status = (
            VersionStatus.ARCHIVED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(self) -> None:

        self.status = (
            VersionStatus.FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "version_id": (
                self.version_id
            ),
            "plugin_id": self.plugin_id,
            "plugin_name": (
                self.plugin_name
            ),
            "semantic_version": (
                self.semantic_version
            ),
            "release_channel": (
                self.release_channel
                .value
            ),
            "compatibility_mode": (
                self.compatibility_mode
                .value
            ),
            "status": (
                self.status.value
            ),
            "checksum": self.checksum,
            "artifact_uri": (
                self.artifact_uri
            ),
            "runtime_version": (
                self.runtime_version
            ),
            "sdk_version": (
                self.sdk_version
            ),
            "api_version": (
                self.api_version
            ),
            "migration_required": (
                self.migration_required
            ),
            "breaking_changes": (
                self.breaking_changes
            ),
            "supported_platforms": (
                self
                .supported_platforms
            ),
            "dependencies": (
                self.dependencies
            ),
            "labels": self.labels,
            "metadata": self.metadata,
            "released_at": (
                self.released_at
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
class VersionCompatibilityResult:

    source_version: str

    target_version: str

    compatible: bool

    compatibility_mode: (
        CompatibilityMode
    )

    migration_required: bool

    breaking_changes: bool

    validated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "source_version": (
                self.source_version
            ),
            "target_version": (
                self.target_version
            ),
            "compatible": (
                self.compatible
            ),
            "compatibility_mode": (
                self.compatibility_mode
                .value
            ),
            "migration_required": (
                self.migration_required
            ),
            "breaking_changes": (
                self.breaking_changes
            ),
            "validated_at": (
                self.validated_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class VersionRegistryMetrics:

    total_versions: int

    active_versions: int

    deprecated_versions: int

    archived_versions: int

    failed_versions: int

    stable_versions: int

    beta_versions: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_versions": (
                self.total_versions
            ),
            "active_versions": (
                self.active_versions
            ),
            "deprecated_versions": (
                self
                .deprecated_versions
            ),
            "archived_versions": (
                self
                .archived_versions
            ),
            "failed_versions": (
                self.failed_versions
            ),
            "stable_versions": (
                self.stable_versions
            ),
            "beta_versions": (
                self.beta_versions
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PluginVersionRegistry:

    versions: dict[
        str,
        PluginVersion
    ]

    registry_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    async def register_version(
        self,
        plugin_id: str,
        plugin_name: str,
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
        supported_platforms: (
            list[str]
        ),
        dependencies: list[str],
        labels: (
            dict[str, str]
            | None
        ) = None,
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> PluginVersion:

        async with self.registry_lock:

            logger.info(
                "Registering plugin version",
                extra={
                    "plugin_id": (
                        plugin_id
                    ),
                    "semantic_version": (
                        semantic_version
                    ),
                },
            )

            current_timestamp = (
                datetime.now(
                    tz=UTC,
                )
            )

            plugin_version = (
                PluginVersion(
                    version_id=str(
                        uuid4()
                    ),
                    plugin_id=plugin_id,
                    plugin_name=(
                        plugin_name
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
                    status=(
                        VersionStatus
                        .DRAFT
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
                    supported_platforms=(
                        supported_platforms
                    ),
                    dependencies=(
                        dependencies
                    ),
                    labels=labels or {},
                    metadata=(
                        metadata or {}
                    ),
                    released_at=(
                        current_timestamp
                    ),
                    updated_at=(
                        current_timestamp
                    ),
                )
            )

            plugin_version.activate()

            self.versions[
                plugin_version.version_id
            ] = plugin_version

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Plugin version registered",
                extra={
                    "version_id": (
                        plugin_version
                        .version_id
                    ),
                    "plugin_id": (
                        plugin_id
                    ),
                    "release_channel": (
                        release_channel
                        .value
                    ),
                },
            )

            return plugin_version

    async def validate_compatibility(
        self,
        source_version: str,
        target_version: str,
    ) -> (
        VersionCompatibilityResult
    ):

        async with self.registry_lock:

            logger.info(
                "Validating plugin compatibility",
                extra={
                    "source_version": (
                        source_version
                    ),
                    "target_version": (
                        target_version
                    ),
                },
            )

            source_plugin = (
                self
                ._find_version_by_semantic(
                    semantic_version=(
                        source_version
                    ),
                )
            )

            target_plugin = (
                self
                ._find_version_by_semantic(
                    semantic_version=(
                        target_version
                    ),
                )
            )

            if (
                source_plugin is None
                or target_plugin
                is None
            ):

                logger.info(
                    "Compatibility validation failed",
                    extra={
                        "source_found": (
                            source_plugin
                            is not None
                        ),
                        "target_found": (
                            target_plugin
                            is not None
                        ),
                    },
                )

                return (
                    VersionCompatibilityResult(
                        source_version=(
                            source_version
                        ),
                        target_version=(
                            target_version
                        ),
                        compatible=False,
                        compatibility_mode=(
                            CompatibilityMode
                            .STRICT
                        ),
                        migration_required=True,
                        breaking_changes=True,
                        validated_at=(
                            datetime.now(
                                tz=UTC,
                            )
                        ),
                        metadata={
                            "reason": (
                                "version_not_found"
                            ),
                        },
                    )
                )

            compatible = (
                source_plugin
                .api_version
                == target_plugin
                .api_version
            )

            compatibility_result = (
                VersionCompatibilityResult(
                    source_version=(
                        source_version
                    ),
                    target_version=(
                        target_version
                    ),
                    compatible=(
                        compatible
                    ),
                    compatibility_mode=(
                        target_plugin
                        .compatibility_mode
                    ),
                    migration_required=(
                        target_plugin
                        .migration_required
                    ),
                    breaking_changes=(
                        target_plugin
                        .breaking_changes
                    ),
                    validated_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "runtime_version": (
                            target_plugin
                            .runtime_version
                        ),
                        "api_version": (
                            target_plugin
                            .api_version
                        ),
                    },
                )
            )

            logger.info(
                "Compatibility validated",
                extra={
                    "compatible": (
                        compatible
                    ),
                    "source_version": (
                        source_version
                    ),
                    "target_version": (
                        target_version
                    ),
                },
            )

            return compatibility_result

    def _find_version_by_semantic(
        self,
        semantic_version: str,
    ) -> (
        PluginVersion
        | None
    ):

        for version in (
            self.versions.values()
        ):

            if (
                version
                .semantic_version
                == semantic_version
            ):

                return version

        return None

    async def get_version(
        self,
        version_id: str,
    ) -> (
        PluginVersion
        | None
    ):

        async with self.registry_lock:

            version = (
                self.versions.get(
                    version_id,
                )
            )

            logger.info(
                "Plugin version retrieved",
                extra={
                    "version_id": (
                        version_id
                    ),
                    "version_found": (
                        version
                        is not None
                    ),
                },
            )

            return version

    async def list_versions(
        self,
        plugin_id: str | None = None,
    ) -> list[PluginVersion]:

        async with self.registry_lock:

            versions = list(
                self.versions.values()
            )

            if plugin_id is not None:

                versions = [
                    version
                    for version in (
                        versions
                    )
                    if (
                        version.plugin_id
                        == plugin_id
                    )
                ]

            logger.info(
                "Plugin versions listed",
                extra={
                    "plugin_id": (
                        plugin_id
                    ),
                    "version_count": (
                        len(versions)
                    ),
                },
            )

            return versions

    def metrics(
        self,
    ) -> VersionRegistryMetrics:

        active_versions = 0

        deprecated_versions = 0

        archived_versions = 0

        failed_versions = 0

        stable_versions = 0

        beta_versions = 0

        for version in (
            self.versions.values()
        ):

            if (
                version.status
                == VersionStatus.ACTIVE
            ):

                active_versions += 1

            elif (
                version.status
                == VersionStatus
                .DEPRECATED
            ):

                deprecated_versions += 1

            elif (
                version.status
                == VersionStatus
                .ARCHIVED
            ):

                archived_versions += 1

            elif (
                version.status
                == VersionStatus.FAILED
            ):

                failed_versions += 1

            if (
                version.release_channel
                == ReleaseChannel
                .STABLE
            ):

                stable_versions += 1

            elif (
                version.release_channel
                == ReleaseChannel.BETA
            ):

                beta_versions += 1

        return VersionRegistryMetrics(
            total_versions=len(
                self.versions
            ),
            active_versions=(
                active_versions
            ),
            deprecated_versions=(
                deprecated_versions
            ),
            archived_versions=(
                archived_versions
            ),
            failed_versions=(
                failed_versions
            ),
            stable_versions=(
                stable_versions
            ),
            beta_versions=(
                beta_versions
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "versions": {
                version_id: (
                    version.snapshot()
                )
                for (
                    version_id,
                    version
                ) in (
                    self.versions.items()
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


def create_plugin_version_registry(
) -> PluginVersionRegistry:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    registry = PluginVersionRegistry(
        versions={},
        registry_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Plugin version registry created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return registry