from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

import structlog

from src.domain.Capability import (
    Capability,
)
from src.domain.Capability import (
    CapabilityStatus,
)
from src.domain.Capability import (
    CapabilityType,
)


logger = structlog.get_logger(__name__)


class CapabilityResolutionStrategy(str, Enum):

    EXACT_MATCH = "exact_match"

    VERSION_AWARE = "version_aware"

    REGION_AWARE = "region_aware"

    MODEL_AWARE = "model_aware"

    FALLBACK = "fallback"


class CapabilityResolutionStatus(str, Enum):

    RESOLVED = "resolved"

    FALLBACK_RESOLVED = (
        "fallback_resolved"
    )

    NOT_FOUND = "not_found"

    REJECTED = "rejected"

    FAILED = "failed"


@dataclass(slots=True)
class CapabilityResolutionResult:

    capability_id: str | None

    capability_slug: str

    capability_version: str | None

    capability_type: str | None

    resolution_strategy: (
        CapabilityResolutionStrategy
    )

    resolution_status: (
        CapabilityResolutionStatus
    )

    organization_id: str | None

    project_id: str | None

    matched_region: str | None

    matched_model: str | None

    resolved_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "capability_id": (
                self.capability_id
            ),
            "capability_slug": (
                self.capability_slug
            ),
            "capability_version": (
                self.capability_version
            ),
            "capability_type": (
                self.capability_type
            ),
            "resolution_strategy": (
                self.resolution_strategy
                .value
            ),
            "resolution_status": (
                self.resolution_status
                .value
            ),
            "organization_id": (
                self.organization_id
            ),
            "project_id": (
                self.project_id
            ),
            "matched_region": (
                self.matched_region
            ),
            "matched_model": (
                self.matched_model
            ),
            "resolved_at": (
                self.resolved_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class CapabilityResolverMetrics:

    total_resolutions: int

    successful_resolutions: int

    failed_resolutions: int

    fallback_resolutions: int

    rejected_resolutions: int

    registered_capabilities: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_resolutions": (
                self.total_resolutions
            ),
            "successful_resolutions": (
                self.successful_resolutions
            ),
            "failed_resolutions": (
                self.failed_resolutions
            ),
            "fallback_resolutions": (
                self.fallback_resolutions
            ),
            "rejected_resolutions": (
                self.rejected_resolutions
            ),
            "registered_capabilities": (
                self.registered_capabilities
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class CapabilityResolver:

    capabilities: dict[
        str,
        Capability
    ]

    resolver_lock: asyncio.Lock

    total_resolutions: int = 0

    successful_resolutions: int = 0

    failed_resolutions: int = 0

    fallback_resolutions: int = 0

    rejected_resolutions: int = 0

    async def register_capability(
        self,
        capability: Capability,
    ) -> None:

        async with self.resolver_lock:

            self.capabilities[
                capability.capability_id
            ] = capability

            logger.info(
                "Capability registered in resolver",
                extra={
                    "capability_id": (
                        capability
                        .capability_id
                    ),
                    "capability_slug": (
                        capability
                        .capability_slug
                    ),
                    "capability_type": (
                        capability
                        .capability_type
                        .value
                    ),
                },
            )

    async def resolve_capability(
        self,
        capability_slug: str,
        capability_type: (
            CapabilityType
            | None
        ) = None,
        version: str | None = None,
        region: str | None = None,
        model: str | None = None,
        organization_id: (
            str
            | None
        ) = None,
        project_id: (
            str
            | None
        ) = None,
    ) -> (
        CapabilityResolutionResult
    ):

        async with self.resolver_lock:

            logger.info(
                "Resolving capability",
                extra={
                    "capability_slug": (
                        capability_slug
                    ),
                    "capability_type": (
                        capability_type.value
                        if (
                            capability_type
                            is not None
                        )
                        else None
                    ),
                    "version": version,
                    "region": region,
                    "model": model,
                },
            )

            self.total_resolutions += 1

            try:

                matching_capabilities = [
                    capability
                    for capability in (
                        self.capabilities
                        .values()
                    )
                    if (
                        capability
                        .capability_slug
                        == capability_slug
                    )
                    and (
                        capability.status
                        == CapabilityStatus
                        .ACTIVE
                    )
                ]

                if capability_type is not None:

                    matching_capabilities = [
                        capability
                        for capability in (
                            matching_capabilities
                        )
                        if (
                            capability
                            .capability_type
                            == capability_type
                        )
                    ]

                if not matching_capabilities:

                    self.failed_resolutions += 1

                    logger.info(
                        "Capability resolution failed",
                        extra={
                            "capability_slug": (
                                capability_slug
                            ),
                            "reason": (
                                "capability_not_found"
                            ),
                        },
                    )

                    return (
                        CapabilityResolutionResult(
                            capability_id=None,
                            capability_slug=(
                                capability_slug
                            ),
                            capability_version=None,
                            capability_type=None,
                            resolution_strategy=(
                                CapabilityResolutionStrategy
                                .EXACT_MATCH
                            ),
                            resolution_status=(
                                CapabilityResolutionStatus
                                .NOT_FOUND
                            ),
                            organization_id=(
                                organization_id
                            ),
                            project_id=(
                                project_id
                            ),
                            matched_region=None,
                            matched_model=None,
                            resolved_at=(
                                datetime.now(
                                    tz=UTC,
                                )
                            ),
                            metadata={
                                "reason": (
                                    "capability_not_found"
                                ),
                            },
                        )
                    )

                resolution_strategy = (
                    CapabilityResolutionStrategy
                    .EXACT_MATCH
                )

                resolved_capability = (
                    matching_capabilities[0]
                )

                if version is not None:

                    version_matches = [
                        capability
                        for capability in (
                            matching_capabilities
                        )
                        if (
                            capability.version
                            == version
                        )
                    ]

                    if version_matches:

                        resolved_capability = (
                            version_matches[0]
                        )

                        resolution_strategy = (
                            CapabilityResolutionStrategy
                            .VERSION_AWARE
                        )

                if region is not None:

                    region_matches = [
                        capability
                        for capability in (
                            matching_capabilities
                        )
                        if (
                            region
                            in capability
                            .supported_regions
                        )
                    ]

                    if region_matches:

                        resolved_capability = (
                            region_matches[0]
                        )

                        resolution_strategy = (
                            CapabilityResolutionStrategy
                            .REGION_AWARE
                        )

                if model is not None:

                    model_matches = [
                        capability
                        for capability in (
                            matching_capabilities
                        )
                        if (
                            model
                            in capability
                            .supported_models
                        )
                    ]

                    if model_matches:

                        resolved_capability = (
                            model_matches[0]
                        )

                        resolution_strategy = (
                            CapabilityResolutionStrategy
                            .MODEL_AWARE
                        )

                fallback_resolution = (
                    resolved_capability
                    not in (
                        matching_capabilities
                    )
                )

                resolution_status = (
                    CapabilityResolutionStatus
                    .RESOLVED
                )

                if fallback_resolution:

                    resolution_status = (
                        CapabilityResolutionStatus
                        .FALLBACK_RESOLVED
                    )

                    self.fallback_resolutions += 1

                self.successful_resolutions += 1

                result = (
                    CapabilityResolutionResult(
                        capability_id=(
                            resolved_capability
                            .capability_id
                        ),
                        capability_slug=(
                            resolved_capability
                            .capability_slug
                        ),
                        capability_version=(
                            resolved_capability
                            .version
                        ),
                        capability_type=(
                            resolved_capability
                            .capability_type
                            .value
                        ),
                        resolution_strategy=(
                            resolution_strategy
                        ),
                        resolution_status=(
                            resolution_status
                        ),
                        organization_id=(
                            organization_id
                        ),
                        project_id=(
                            project_id
                        ),
                        matched_region=(
                            region
                        ),
                        matched_model=(
                            model
                        ),
                        resolved_at=(
                            datetime.now(
                                tz=UTC,
                            )
                        ),
                        metadata={
                            "runtime": (
                                resolved_capability
                                .runtime
                            ),
                            "entrypoint": (
                                resolved_capability
                                .entrypoint
                            ),
                        },
                    )
                )

                logger.info(
                    "Capability resolved",
                    extra={
                        "capability_id": (
                            resolved_capability
                            .capability_id
                        ),
                        "capability_slug": (
                            resolved_capability
                            .capability_slug
                        ),
                        "resolution_strategy": (
                            resolution_strategy
                            .value
                        ),
                    },
                )

                return result

            except Exception as error:

                self.failed_resolutions += 1

                logger.info(
                    "Capability resolution error",
                    extra={
                        "capability_slug": (
                            capability_slug
                        ),
                        "error": str(error),
                    },
                )

                return (
                    CapabilityResolutionResult(
                        capability_id=None,
                        capability_slug=(
                            capability_slug
                        ),
                        capability_version=None,
                        capability_type=None,
                        resolution_strategy=(
                            CapabilityResolutionStrategy
                            .FALLBACK
                        ),
                        resolution_status=(
                            CapabilityResolutionStatus
                            .FAILED
                        ),
                        organization_id=(
                            organization_id
                        ),
                        project_id=(
                            project_id
                        ),
                        matched_region=(
                            region
                        ),
                        matched_model=model,
                        resolved_at=(
                            datetime.now(
                                tz=UTC,
                            )
                        ),
                        metadata={
                            "error": str(
                                error
                            ),
                        },
                    )
                )

    async def list_capabilities(
        self,
    ) -> list[Capability]:

        async with self.resolver_lock:

            capabilities = list(
                self.capabilities
                .values()
            )

            logger.info(
                "Capabilities listed",
                extra={
                    "capability_count": len(
                        capabilities
                    ),
                },
            )

            return capabilities

    def metrics(
        self,
    ) -> CapabilityResolverMetrics:

        return (
            CapabilityResolverMetrics(
                total_resolutions=(
                    self.total_resolutions
                ),
                successful_resolutions=(
                    self
                    .successful_resolutions
                ),
                failed_resolutions=(
                    self
                    .failed_resolutions
                ),
                fallback_resolutions=(
                    self
                    .fallback_resolutions
                ),
                rejected_resolutions=(
                    self
                    .rejected_resolutions
                ),
                registered_capabilities=len(
                    self.capabilities
                ),
            )
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "capabilities": {
                capability_id: (
                    capability.snapshot()
                )
                for (
                    capability_id,
                    capability
                ) in (
                    self.capabilities
                    .items()
                )
            },
            "metrics": (
                self.metrics()
                .snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_capability_resolver(
) -> CapabilityResolver:

    resolver = CapabilityResolver(
        capabilities={},
        resolver_lock=asyncio.Lock(),
    )

    logger.info(
        "Capability resolver created",
        extra={},
    )

    return resolver