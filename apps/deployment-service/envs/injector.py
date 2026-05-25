from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
import os
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# LOCAL IMPORTS
=====================================================

from envs.manager import (
    EnvironmentConfiguration,
)
from envs.manager import (
    EnvironmentManager,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# INJECTION RESULT
=====================================================


@dataclass(slots=True)
class EnvironmentInjectionResult:
    environment_name: str

    injected_variables: list[str]

    injected_secret_keys: list[str]

    overridden_variables: list[str]

    skipped_variables: list[str]

    success: bool

    injected_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "environment_name": (
                self.environment_name
            ),
            "injected_variables": (
                self.injected_variables
            ),
            "injected_secret_keys": (
                self.injected_secret_keys
            ),
            "overridden_variables": (
                self.overridden_variables
            ),
            "skipped_variables": (
                self.skipped_variables
            ),
            "success": (
                self.success
            ),
            "injected_at": (
                self.injected_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "environment_name": (
                self.environment_name
            ),
            "injected_variable_count": len(
                self.injected_variables,
            ),
            "injected_secret_count": len(
                self.injected_secret_keys,
            ),
            "override_count": len(
                self.overridden_variables,
            ),
            "skipped_count": len(
                self.skipped_variables,
            ),
            "success": (
                self.success
            ),
        }


=====================================================
# ENVIRONMENT INJECTOR
=====================================================


@dataclass(slots=True)
class EnvironmentInjector:
    environment_manager: (
        EnvironmentManager
    )

    mask_secrets_in_logs: bool = True

    allow_overrides: bool = True

    =================================================
    # INJECTION OPERATIONS
    =================================================

    async def inject_environment(
        self,
        environment_name: str,
        overrides: (
            dict[str, str]
            | None
        ) = None,
        skip_existing: bool = False,
    ) -> (
        EnvironmentInjectionResult
    ):
        logger.info(
            "environment_injection_started",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        environment = (
            await self.environment_manager.load_environment(
                environment_name,
            )
        )

        injected_variables = []
        injected_secret_keys = []
        overridden_variables = []
        skipped_variables = []

        merged_variables = (
            await self.environment_manager.merge_environment_variables(
                environment_name=(
                    environment_name
                ),
                overrides=overrides,
            )
        )

        secret_keys = set(
            environment.secrets.keys(),
        )

        for (
            key,
            value,
        ) in (
            merged_variables.items()
        ):
            if (
                skip_existing
                and key in os.environ
            ):
                skipped_variables.append(
                    key,
                )

                continue

            existing_value = (
                os.environ.get(
                    key,
                )
            )

            if (
                existing_value
                is not None
                and self.allow_overrides
            ):
                overridden_variables.append(
                    key,
                )

            os.environ[key] = value

            if key in secret_keys:
                injected_secret_keys.append(
                    key,
                )

            else:
                injected_variables.append(
                    key,
                )

        result = (
            EnvironmentInjectionResult(
                environment_name=(
                    environment_name
                ),
                injected_variables=(
                    injected_variables
                ),
                injected_secret_keys=(
                    injected_secret_keys
                ),
                overridden_variables=(
                    overridden_variables
                ),
                skipped_variables=(
                    skipped_variables
                ),
                success=True,
                injected_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "skip_existing": (
                        skip_existing
                    ),
                    "override_enabled": (
                        self.allow_overrides
                    ),
                },
            )
        )

        logger.info(
            "environment_injection_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    async def inject_configuration(
        self,
        configuration: (
            EnvironmentConfiguration
        ),
        overrides: (
            dict[str, str]
            | None
        ) = None,
    ) -> (
        EnvironmentInjectionResult
    ):
        logger.info(
            "configuration_injection_started",
            extra={
                "environment_name": (
                    configuration.environment_name
                ),
            },
        )

        variables = dict(
            configuration.variables,
        )

        for (
            key,
            value,
        ) in (
            configuration.secrets.items()
        ):
            variables[key] = value

        if overrides:
            variables.update(
                overrides,
            )

        injected_variables = []
        injected_secret_keys = []
        overridden_variables = []

        secret_keys = set(
            configuration.secrets.keys(),
        )

        for (
            key,
            value,
        ) in variables.items():
            if key in os.environ:
                overridden_variables.append(
                    key,
                )

            os.environ[key] = value

            if key in secret_keys:
                injected_secret_keys.append(
                    key,
                )

            else:
                injected_variables.append(
                    key,
                )

        result = (
            EnvironmentInjectionResult(
                environment_name=(
                    configuration.environment_name
                ),
                injected_variables=(
                    injected_variables
                ),
                injected_secret_keys=(
                    injected_secret_keys
                ),
                overridden_variables=(
                    overridden_variables
                ),
                skipped_variables=[],
                success=True,
                injected_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                metadata={
                    "configuration_mode": True,
                },
            )
        )

        logger.info(
            "configuration_injection_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    =================================================
    # CLEANUP OPERATIONS
    =================================================

    async def clear_environment(
        self,
        environment_name: str,
    ) -> list[str]:
        logger.info(
            "environment_clear_started",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        environment = (
            await self.environment_manager.load_environment(
                environment_name,
            )
        )

        removed_keys = []

        for key in (
            environment.variables.keys()
        ):
            if key in os.environ:
                del os.environ[key]

                removed_keys.append(
                    key,
                )

        for key in (
            environment.secrets.keys()
        ):
            if key in os.environ:
                del os.environ[key]

                removed_keys.append(
                    key,
                )

        logger.info(
            "environment_clear_completed",
            extra={
                "environment_name": (
                    environment_name
                ),
                "removed_key_count": len(
                    removed_keys,
                ),
            },
        )

        return removed_keys

    async def rotate_secret(
        self,
        environment_name: str,
        secret_key: str,
        secret_value: str,
    ) -> (
        EnvironmentInjectionResult
    ):
        logger.info(
            "secret_rotation_started",
            extra={
                "environment_name": (
                    environment_name
                ),
                "secret_key": (
                    secret_key
                ),
            },
        )

        environment = (
            await self.environment_manager.load_environment(
                environment_name,
            )
        )

        environment.secrets[
            secret_key
        ] = secret_value

        environment.updated_at = (
            datetime.now(
                UTC,
            )
        )

        await self.environment_manager.save_environment(
            environment,
        )

        result = (
            await self.inject_configuration(
                configuration=(
                    environment
                ),
            )
        )

        logger.info(
            "secret_rotation_completed",
            extra={
                "environment_name": (
                    environment_name
                ),
                "secret_key": (
                    secret_key
                ),
            },
        )

        return result

    =================================================
    # VALIDATION OPERATIONS
    =================================================

    async def validate_injection(
        self,
        environment_name: str,
    ) -> dict[str, Any]:
        logger.info(
            "environment_injection_validation_started",
            extra={
                "environment_name": (
                    environment_name
                ),
            },
        )

        environment = (
            await self.environment_manager.load_environment(
                environment_name,
            )
        )

        missing_variables = []
        matched_variables = []

        for (
            key,
            value,
        ) in (
            environment.variables.items()
        ):
            current_value = (
                os.environ.get(
                    key,
                )
            )

            if current_value == value:
                matched_variables.append(
                    key,
                )

            else:
                missing_variables.append(
                    key,
                )

        for (
            key,
            value,
        ) in (
            environment.secrets.items()
        ):
            current_value = (
                os.environ.get(
                    key,
                )
            )

            if current_value == value:
                matched_variables.append(
                    key,
                )

            else:
                missing_variables.append(
                    key,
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
            "matched_variables": (
                matched_variables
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
            "environment_injection_validation_completed",
            extra={
                "validation_result": (
                    validation_result
                ),
            },
        )

        return validation_result

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "environment_injector"
            ),
            "mask_secrets_in_logs": (
                self.mask_secrets_in_logs
            ),
            "allow_overrides": (
                self.allow_overrides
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


def create_environment_injector(
    environment_manager: (
        EnvironmentManager
    ),
    mask_secrets_in_logs: bool = True,
    allow_overrides: bool = True,
) -> EnvironmentInjector:
    return EnvironmentInjector(
        environment_manager=(
            environment_manager
        ),
        mask_secrets_in_logs=(
            mask_secrets_in_logs
        ),
        allow_overrides=(
            allow_overrides
        ),
    )