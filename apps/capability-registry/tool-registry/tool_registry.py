from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

import structlog
import yaml

from tool_registry.tool_validator import (
    ToolValidationResult,
)
from tool_registry.tool_validator import (
    ToolValidationStatus,
)
from tool_registry.tool_validator import (
    ToolValidator,
)
from tool_registry.tool_validator import (
    create_tool_validator,
)


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class RegisteredTool:

    tool_id: str

    tool_name: str

    tool_type: str

    status: str

    runtime: str

    entrypoint: str

    version: str

    supported_regions: list[str]

    supported_models: list[str]

    required_permissions: list[str]

    resource_limits: dict[str, int]

    retry_policy: dict[str, Any]

    observability: dict[str, bool]

    tags: dict[str, str]

    registered_at: datetime

    updated_at: datetime

    def activate(self) -> None:

        self.status = "active"

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def disable(self) -> None:

        self.status = "disabled"

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def degrade(self) -> None:

        self.status = "degraded"

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "tool_id": self.tool_id,
            "tool_name": (
                self.tool_name
            ),
            "tool_type": (
                self.tool_type
            ),
            "status": self.status,
            "runtime": self.runtime,
            "entrypoint": (
                self.entrypoint
            ),
            "version": self.version,
            "supported_regions": (
                self.supported_regions
            ),
            "supported_models": (
                self.supported_models
            ),
            "required_permissions": (
                self.required_permissions
            ),
            "resource_limits": (
                self.resource_limits
            ),
            "retry_policy": (
                self.retry_policy
            ),
            "observability": (
                self.observability
            ),
            "tags": self.tags,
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
class ToolRegistryMetrics:

    total_registered_tools: int

    active_tools: int

    degraded_tools: int

    disabled_tools: int

    validation_failures: int

    supported_regions: int

    supported_models: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_registered_tools": (
                self.total_registered_tools
            ),
            "active_tools": (
                self.active_tools
            ),
            "degraded_tools": (
                self.degraded_tools
            ),
            "disabled_tools": (
                self.disabled_tools
            ),
            "validation_failures": (
                self.validation_failures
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
class ToolRegistry:

    registry_path: Path

    validator: ToolValidator

    registered_tools: dict[
        str,
        RegisteredTool
    ]

    registry_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    validation_failures: int = 0

    async def load_tools(
        self,
    ) -> None:

        async with self.registry_lock:

            logger.info(
                "Loading tool definitions",
                extra={
                    "registry_path": str(
                        self.registry_path
                    ),
                },
            )

            with self.registry_path.open(
                mode="r",
                encoding="utf-8",
            ) as registry_file:

                configuration = yaml.safe_load(
                    registry_file,
                )

            tool_definitions = (
                configuration.get(
                    "tool_definitions",
                    {},
                )
            )

            loaded_tools: dict[
                str,
                RegisteredTool,
            ] = {}

            for (
                tool_name,
                tool_definition,
            ) in (
                tool_definitions.items()
            ):

                validation_result = (
                    await self.validator
                    .validate_tool(
                        tool_name=(
                            tool_name
                        ),
                    )
                )

                if (
                    validation_result
                    .validation_status
                    == ToolValidationStatus
                    .FAILED
                ):

                    self.validation_failures += 1

                    logger.info(
                        "Tool registration skipped",
                        extra={
                            "tool_name": (
                                tool_name
                            ),
                            "validation_status": (
                                validation_result
                                .validation_status
                                .value
                            ),
                        },
                    )

                    continue

                current_timestamp = (
                    datetime.now(
                        tz=UTC,
                    )
                )

                registered_tool = (
                    RegisteredTool(
                        tool_id=(
                            tool_definition[
                                "tool_id"
                            ]
                        ),
                        tool_name=(
                            tool_definition[
                                "tool_name"
                            ]
                        ),
                        tool_type=(
                            tool_definition[
                                "tool_type"
                            ]
                        ),
                        status=(
                            tool_definition[
                                "status"
                            ]
                        ),
                        runtime=(
                            tool_definition[
                                "runtime"
                            ]
                        ),
                        entrypoint=(
                            tool_definition[
                                "entrypoint"
                            ]
                        ),
                        version=(
                            tool_definition[
                                "version"
                            ]
                        ),
                        supported_regions=(
                            tool_definition[
                                "supported_regions"
                            ]
                        ),
                        supported_models=(
                            tool_definition[
                                "supported_models"
                            ]
                        ),
                        required_permissions=(
                            tool_definition[
                                "required_permissions"
                            ]
                        ),
                        resource_limits=(
                            tool_definition[
                                "resource_limits"
                            ]
                        ),
                        retry_policy=(
                            tool_definition[
                                "retry_policy"
                            ]
                        ),
                        observability=(
                            tool_definition[
                                "observability"
                            ]
                        ),
                        tags=(
                            tool_definition[
                                "tags"
                            ]
                        ),
                        registered_at=(
                            current_timestamp
                        ),
                        updated_at=(
                            current_timestamp
                        ),
                    )
                )

                loaded_tools[
                    registered_tool
                    .tool_id
                ] = registered_tool

                logger.info(
                    "Tool registered",
                    extra={
                        "tool_id": (
                            registered_tool
                            .tool_id
                        ),
                        "tool_name": (
                            registered_tool
                            .tool_name
                        ),
                        "tool_type": (
                            registered_tool
                            .tool_type
                        ),
                    },
                )

            self.registered_tools = (
                loaded_tools
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Tool registry loaded",
                extra={
                    "registered_tools": len(
                        loaded_tools
                    ),
                    "validation_failures": (
                        self
                        .validation_failures
                    ),
                },
            )

    async def get_tool(
        self,
        tool_id: str,
    ) -> RegisteredTool | None:

        async with self.registry_lock:

            tool = (
                self.registered_tools
                .get(
                    tool_id,
                )
            )

            logger.info(
                "Tool retrieved",
                extra={
                    "tool_id": tool_id,
                    "tool_found": (
                        tool is not None
                    ),
                },
            )

            return tool

    async def list_tools(
        self,
        tool_type: str | None = None,
    ) -> list[RegisteredTool]:

        async with self.registry_lock:

            tools = list(
                self.registered_tools
                .values()
            )

            if tool_type is not None:

                tools = [
                    tool
                    for tool in tools
                    if (
                        tool.tool_type
                        == tool_type
                    )
                ]

            logger.info(
                "Tools listed",
                extra={
                    "tool_count": len(
                        tools
                    ),
                    "tool_type": (
                        tool_type
                    ),
                },
            )

            return tools

    async def validate_registered_tool(
        self,
        tool_name: str,
    ) -> ToolValidationResult:

        async with self.registry_lock:

            validation_result = (
                await self.validator
                .validate_tool(
                    tool_name=tool_name,
                )
            )

            logger.info(
                "Registered tool validated",
                extra={
                    "tool_name": (
                        tool_name
                    ),
                    "validation_status": (
                        validation_result
                        .validation_status
                        .value
                    ),
                },
            )

            return validation_result

    async def disable_tool(
        self,
        tool_id: str,
    ) -> bool:

        async with self.registry_lock:

            tool = (
                self.registered_tools
                .get(
                    tool_id,
                )
            )

            if tool is None:

                logger.info(
                    "Tool disable skipped",
                    extra={
                        "tool_id": tool_id,
                        "reason": (
                            "tool_not_found"
                        ),
                    },
                )

                return False

            tool.disable()

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Tool disabled",
                extra={
                    "tool_id": tool_id,
                    "tool_name": (
                        tool.tool_name
                    ),
                },
            )

            return True

    def metrics(
        self,
    ) -> ToolRegistryMetrics:

        active_tools = 0

        degraded_tools = 0

        disabled_tools = 0

        supported_regions: set[
            str
        ] = set()

        supported_models: set[
            str
        ] = set()

        for tool in (
            self.registered_tools
            .values()
        ):

            if tool.status == "active":

                active_tools += 1

            elif (
                tool.status
                == "degraded"
            ):

                degraded_tools += 1

            elif (
                tool.status
                == "disabled"
            ):

                disabled_tools += 1

            for region in (
                tool.supported_regions
            ):

                supported_regions.add(
                    region
                )

            for model in (
                tool.supported_models
            ):

                supported_models.add(
                    model
                )

        return ToolRegistryMetrics(
            total_registered_tools=len(
                self.registered_tools
            ),
            active_tools=active_tools,
            degraded_tools=(
                degraded_tools
            ),
            disabled_tools=(
                disabled_tools
            ),
            validation_failures=(
                self.validation_failures
            ),
            supported_regions=len(
                supported_regions
            ),
            supported_models=len(
                supported_models
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "registry_path": str(
                self.registry_path
            ),
            "registered_tools": {
                tool_id: (
                    tool.snapshot()
                )
                for (
                    tool_id,
                    tool
                ) in (
                    self.registered_tools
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


async def create_tool_registry(
    registry_path: Path,
) -> ToolRegistry:

    validator = (
        await create_tool_validator(
            registry_path=registry_path,
        )
    )

    current_timestamp = datetime.now(
        tz=UTC,
    )

    tool_registry = ToolRegistry(
        registry_path=registry_path,
        validator=validator,
        registered_tools={},
        registry_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    await tool_registry.load_tools()

    logger.info(
        "Tool registry created",
        extra={
            "registry_path": str(
                registry_path
            ),
            "registered_tools": len(
                tool_registry
                .registered_tools
            ),
        },
    )

    return tool_registry