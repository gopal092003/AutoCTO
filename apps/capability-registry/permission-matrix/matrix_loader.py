from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

import structlog
import yaml

from src.domain.PermissionMatrix import (
    PermissionAction,
)
from src.domain.PermissionMatrix import (
    PermissionEffect,
)
from src.domain.PermissionMatrix import (
    PermissionMatrix,
)
from src.domain.PermissionMatrix import (
    PermissionResource,
)
from src.domain.PermissionMatrix import (
    PermissionRule,
)
from src.domain.PermissionMatrix import (
    PermissionScope,
)
from src.domain.PermissionMatrix import (
    RegistryRole,
)
from src.domain.PermissionMatrix import (
    create_permission_matrix,
)
from src.domain.PermissionMatrix import (
    create_permission_rule,
)


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class MatrixLoaderMetrics:

    total_loads: int

    successful_loads: int

    failed_loads: int

    loaded_rules: int

    loaded_roles: int

    loaded_resources: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_loads": (
                self.total_loads
            ),
            "successful_loads": (
                self.successful_loads
            ),
            "failed_loads": (
                self.failed_loads
            ),
            "loaded_rules": (
                self.loaded_rules
            ),
            "loaded_roles": (
                self.loaded_roles
            ),
            "loaded_resources": (
                self.loaded_resources
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class MatrixLoader:

    matrix_path: Path

    loaded_matrix: (
        PermissionMatrix
        | None
    )

    loader_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    total_loads: int = 0

    successful_loads: int = 0

    failed_loads: int = 0

    async def load_matrix(
        self,
    ) -> PermissionMatrix:

        async with self.loader_lock:

            logger.info(
                "Loading permission matrix",
                extra={
                    "matrix_path": str(
                        self.matrix_path
                    ),
                },
            )

            self.total_loads += 1

            try:

                with self.matrix_path.open(
                    mode="r",
                    encoding="utf-8",
                ) as matrix_file:

                    configuration = yaml.safe_load(
                        matrix_file,
                    )

                matrix_metadata = (
                    configuration.get(
                        "matrix_metadata",
                        {},
                    )
                )

                permission_rules = (
                    configuration.get(
                        "permission_rules",
                        [],
                    )
                )

                loaded_rules: list[
                    PermissionRule
                ] = []

                for (
                    rule_definition
                ) in permission_rules:

                    role_value = (
                        rule_definition.get(
                            "role",
                        )
                    )

                    scope_value = (
                        rule_definition.get(
                            "scope",
                        )
                    )

                    resource_value = (
                        rule_definition.get(
                            "resource",
                        )
                    )

                    effect_value = (
                        rule_definition.get(
                            "effect",
                        )
                    )

                    actions = (
                        rule_definition.get(
                            "actions",
                        )
                    )

                    if actions is None:

                        single_action = (
                            rule_definition.get(
                                "action",
                            )
                        )

                        actions = [
                            single_action
                        ]

                    for action_value in (
                        actions
                    ):

                        normalized_role = (
                            role_value
                        )

                        normalized_scope = (
                            scope_value
                        )

                        normalized_resource = (
                            resource_value
                        )

                        normalized_action = (
                            action_value
                        )

                        if (
                            normalized_role
                            == "*"
                        ):

                            normalized_role = (
                                RegistryRole
                                .PLATFORM_ADMIN
                                .value
                            )

                        if (
                            normalized_scope
                            == "*"
                        ):

                            normalized_scope = (
                                PermissionScope
                                .GLOBAL
                                .value
                            )

                        if (
                            normalized_resource
                            == "*"
                        ):

                            normalized_resource = (
                                PermissionResource
                                .REGISTRY
                                .value
                            )

                        if (
                            normalized_action
                            == "*"
                        ):

                            normalized_action = (
                                PermissionAction
                                .MANAGE
                                .value
                            )

                        permission_rule = (
                            create_permission_rule(
                                role=(
                                    RegistryRole(
                                        normalized_role
                                    )
                                ),
                                scope=(
                                    PermissionScope(
                                        normalized_scope
                                    )
                                ),
                                resource=(
                                    PermissionResource(
                                        normalized_resource
                                    )
                                ),
                                action=(
                                    PermissionAction(
                                        normalized_action
                                    )
                                ),
                                effect=(
                                    PermissionEffect(
                                        effect_value
                                    )
                                ),
                                conditions=(
                                    rule_definition.get(
                                        "conditions",
                                        {},
                                    )
                                ),
                                metadata=(
                                    rule_definition.get(
                                        "metadata",
                                        {},
                                    )
                                ),
                            )
                        )

                        loaded_rules.append(
                            permission_rule
                        )

                        logger.info(
                            "Permission rule loaded",
                            extra={
                                "role": (
                                    normalized_role
                                ),
                                "scope": (
                                    normalized_scope
                                ),
                                "resource": (
                                    normalized_resource
                                ),
                                "action": (
                                    normalized_action
                                ),
                                "effect": (
                                    effect_value
                                ),
                            },
                        )

                permission_matrix = (
                    create_permission_matrix(
                        matrix_name=(
                            matrix_metadata.get(
                                "matrix_name",
                                "default-matrix",
                            )
                        ),
                        version=(
                            matrix_metadata.get(
                                "matrix_version",
                                "1.0.0",
                            )
                        ),
                        rules=loaded_rules,
                        metadata={
                            "matrix_owner": (
                                matrix_metadata.get(
                                    "matrix_owner",
                                    "unknown",
                                )
                            ),
                            "enforcement_mode": (
                                matrix_metadata.get(
                                    "enforcement_mode",
                                    "strict",
                                )
                            ),
                        },
                    )
                )

                self.loaded_matrix = (
                    permission_matrix
                )

                self.updated_at = datetime.now(
                    tz=UTC,
                )

                self.successful_loads += 1

                logger.info(
                    "Permission matrix loaded",
                    extra={
                        "matrix_name": (
                            permission_matrix
                            .matrix_name
                        ),
                        "loaded_rules": len(
                            loaded_rules
                        ),
                    },
                )

                return permission_matrix

            except Exception as error:

                self.failed_loads += 1

                logger.info(
                    "Permission matrix load failed",
                    extra={
                        "matrix_path": str(
                            self.matrix_path
                        ),
                        "error": str(error),
                    },
                )

                raise

    async def reload_matrix(
        self,
    ) -> PermissionMatrix:

        async with self.loader_lock:

            logger.info(
                "Reloading permission matrix",
                extra={
                    "matrix_path": str(
                        self.matrix_path
                    ),
                },
            )

            return await self.load_matrix()

    async def get_matrix(
        self,
    ) -> (
        PermissionMatrix
        | None
    ):

        async with self.loader_lock:

            logger.info(
                "Retrieving loaded matrix",
                extra={
                    "matrix_loaded": (
                        self.loaded_matrix
                        is not None
                    ),
                },
            )

            return self.loaded_matrix

    def metrics(
        self,
    ) -> MatrixLoaderMetrics:

        loaded_rules = 0

        loaded_roles = 0

        loaded_resources = 0

        if (
            self.loaded_matrix
            is not None
        ):

            loaded_rules = len(
                self.loaded_matrix
                .rules
            )

            loaded_roles = len(
                {
                    rule.role
                    for rule in (
                        self.loaded_matrix
                        .rules
                    )
                }
            )

            loaded_resources = len(
                {
                    rule.resource
                    for rule in (
                        self.loaded_matrix
                        .rules
                    )
                }
            )

        return MatrixLoaderMetrics(
            total_loads=(
                self.total_loads
            ),
            successful_loads=(
                self.successful_loads
            ),
            failed_loads=(
                self.failed_loads
            ),
            loaded_rules=loaded_rules,
            loaded_roles=loaded_roles,
            loaded_resources=(
                loaded_resources
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "matrix_path": str(
                self.matrix_path
            ),
            "loaded_matrix": (
                self.loaded_matrix
                .snapshot()
                if (
                    self.loaded_matrix
                    is not None
                )
                else None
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


async def create_matrix_loader(
    matrix_path: Path,
) -> MatrixLoader:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    loader = MatrixLoader(
        matrix_path=matrix_path,
        loaded_matrix=None,
        loader_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    await loader.load_matrix()

    logger.info(
        "Matrix loader created",
        extra={
            "matrix_path": str(
                matrix_path
            ),
        },
    )

    return loader