from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import os
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import aiofiles
import yaml

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENVIRONMENT CONFIGURATION
=====================================================


@dataclass(slots=True)
class EnvironmentConfiguration:
    environment_name: str

    variables: dict[str, str]

    secrets: dict[str, str]

    metadata: dict[str, Any]

    created_at: datetime

    updated_at: datetime

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "environment_name": (
                self.environment_name
            ),
            "variables": (
                self.variables
            ),
            "secrets": {
                key: "***REDACTED***"
                for key in (
                    self.secrets.keys()
                )
            },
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

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "environment_name": (
                self.environment_name
            ),
            "variable_count": len(
                self.variables,
            ),
            "secret_count": len(
                self.secrets,
            ),
        }


=====================================================
# ENVIRONMENT MANAGER
=====================================================


@dataclass(slots=True)
class EnvironmentManager:
    environments_directory: Path

    cache: dict[
        str,
        EnvironmentConfiguration
    ] | None = None

    def __post_init__(
        self,
    ) -> None:
        if self.cache is None:
            self.cache = {}

    =================================================
    # ENVIRONMENT OPERATIONS
    =================================================

    async def load_environment(
        self,
        environment_name: str,
    ) -> EnvironmentConfiguration:
        logger.info(
            "environment_load_started",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        if (
            environment_name
            in self.cache
        ):
            logger.info(
                "environment_cache_hit",
                extra={
                    "environment_name": (
                        environment_name
                    ),
                },
            )

            return self.cache[
                environment_name
            ]

        config_path = (
            self.environments_directory
            / f"{environment_name}.yaml"
        )

        if not config_path.exists():
            raise FileNotFoundError(
                (
                    "environment_configuration_not_found:"
                    f"{environment_name}"
                )
            )

        async with aiofiles.open(
            config_path,
            mode="r",
            encoding="utf-8",
        ) as file:
            raw_content = (
                await file.read()
            )

        payload = yaml.safe_load(
            raw_content,
        )

        environment = (
            EnvironmentConfiguration(
                environment_name=(
                    environment_name
                ),
                variables=(
                    payload.get(
                        "variables",
                        {},
                    )
                ),
                secrets=(
                    payload.get(
                        "secrets",
                        {},
                    )
                ),
                metadata=(
                    payload.get(
                        "metadata",
                        {},
                    )
                ),
                created_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                updated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        self.cache[
            environment_name
        ] = environment

        logger.info(
            "environment_load_completed",
            extra={
                "environment": (
                    environment.snapshot()
                ),
            },
        )

        return environment

    async def save_environment(
        self,
        environment: (
            EnvironmentConfiguration
        ),
    ) -> None:
        logger.info(
            "environment_save_started",
            extra={
                "environment_name": (
                    environment.environment_name
                ),
            },
        )

        self.environments_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        config_path = (
            self.environments_directory
            / (
                f"{environment.environment_name}"
                ".yaml"
            )
        )

        payload = {
            "variables": (
                environment.variables
            ),
            "secrets": (
                environment.secrets
            ),
            "metadata": (
                environment.metadata
            ),
        }

        async with aiofiles.open(
            config_path,
            mode="w",
            encoding="utf-8",
        ) as file:
            await file.write(
                yaml.safe_dump(
                    payload,
                    sort_keys=True,
                )
            )

        environment.updated_at = (
            datetime.now(
                UTC,
            )
        )

        self.cache[
            environment.environment_name
        ] = environment

        logger.info(
            "environment_save_completed",
            extra={
                "environment": (
                    environment.snapshot()
                ),
            },
        )

    async def delete_environment(
        self,
        environment_name: str,
    ) -> bool:
        logger.info(
            "environment_delete_started",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        config_path = (
            self.environments_directory
            / f"{environment_name}.yaml"
        )

        if config_path.exists():
            config_path.unlink()

        self.cache.pop(
            environment_name,
            None,
        )

        logger.info(
            "environment_delete_completed",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        return True

    async def list_environments(
        self,
    ) -> list[str]:
        logger.info(
            "environment_list_started",
        )

        self.environments_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        environments = []

        for config_path in (
            self.environments_directory.glob(
                "*.yaml",
            )
        ):
            environments.append(
                config_path.stem,
            )

        environments.sort()

        logger.info(
            "environment_list_completed",
            extra={
                "environment_count": len(
                    environments,
                ),
            },
        )

        return environments

    async def merge_environment_variables(
        self,
        environment_name: str,
        overrides: (
            dict[str, str]
            | None
        ) = None,
    ) -> dict[str, str]:
        environment = (
            await self.load_environment(
                environment_name,
            )
        )

        merged = dict(
            environment.variables,
        )

        for (
            key,
            value,
        ) in (
            environment.secrets.items()
        ):
            merged[key] = value

        if overrides:
            merged.update(
                overrides,
            )

        return merged

    async def export_to_os_environment(
        self,
        environment_name: str,
        overrides: (
            dict[str, str]
            | None
        ) = None,
    ) -> None:
        logger.info(
            "environment_export_started",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        merged = (
            await self.merge_environment_variables(
                environment_name=(
                    environment_name
                ),
                overrides=overrides,
            )
        )

        for key, value in (
            merged.items()
        ):
            os.environ[key] = value

        logger.info(
            "environment_export_completed",
            extra={
                "environment_name": (
                    environment_name
                ),
                "variable_count": len(
                    merged,
                ),
            },
        )

    async def reload_environment(
        self,
        environment_name: str,
    ) -> EnvironmentConfiguration:
        logger.info(
            "environment_reload_started",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        self.cache.pop(
            environment_name,
            None,
        )

        return (
            await self.load_environment(
                environment_name,
            )
        )

    async def validate_environment(
        self,
        environment_name: str,
        required_variables: (
            list[str]
            | None
        ) = None,
    ) -> dict[str, Any]:
        logger.info(
            "environment_validation_started",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        environment = (
            await self.load_environment(
                environment_name,
            )
        )

        merged = (
            await self.merge_environment_variables(
                environment_name,
            )
        )

        missing_variables = []

        for variable in (
            required_variables
            or []
        ):
            if variable not in merged:
                missing_variables.append(
                    variable,
                )

        validation_result = {
            "environment_name": (
                environment_name
            ),
            "valid": (
                len(
                    missing_variables,
                )
                == 0
            ),
            "missing_variables": (
                missing_variables
            ),
            "validated_at": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

        logger.info(
            "environment_validation_completed",
            extra={
                "validation_result": (
                    validation_result
                ),
            },
        )

        return validation_result

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        environments = (
            await self.list_environments()
        )

        return {
            "service": (
                "environment_manager"
            ),
            "environments_directory": str(
                self.environments_directory,
            ),
            "cached_environments": list(
                self.cache.keys()
            ),
            "available_environments": (
                environments
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# FACTORIES
=====================================================


def create_environment_configuration(
    environment_name: str,
    variables: (
        dict[str, str]
        | None
    ) = None,
    secrets: (
        dict[str, str]
        | None
    ) = None,
    metadata: (
        dict[str, Any]
        | None
    ) = None,
) -> EnvironmentConfiguration:
    now = datetime.now(
        UTC,
    )

    return EnvironmentConfiguration(
        environment_name=(
            environment_name
        ),
        variables=(
            variables or {}
        ),
        secrets=(
            secrets or {}
        ),
        metadata=(
            metadata or {}
        ),
        created_at=now,
        updated_at=now,
    )


def create_environment_manager(
    environments_directory: str = (
        "/tmp/autocto-environments"
    ),
) -> EnvironmentManager:
    return EnvironmentManager(
        environments_directory=Path(
            environments_directory,
        ),
    )