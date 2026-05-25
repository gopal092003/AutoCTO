from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

import structlog

from permission_matrix.matrix_loader import (
    MatrixLoader,
)
from permission_matrix.matrix_loader import (
    create_matrix_loader,
)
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


logger = structlog.get_logger(__name__)


@dataclass(slots=True)
class PermissionEvaluationResult:

    authorized: bool

    matched_rule_id: str | None

    matched_effect: str | None

    evaluated_role: str

    evaluated_scope: str

    evaluated_resource: str

    evaluated_action: str

    evaluated_conditions: dict[
        str,
        str,
    ]

    evaluated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "authorized": (
                self.authorized
            ),
            "matched_rule_id": (
                self.matched_rule_id
            ),
            "matched_effect": (
                self.matched_effect
            ),
            "evaluated_role": (
                self.evaluated_role
            ),
            "evaluated_scope": (
                self.evaluated_scope
            ),
            "evaluated_resource": (
                self.evaluated_resource
            ),
            "evaluated_action": (
                self.evaluated_action
            ),
            "evaluated_conditions": (
                self.evaluated_conditions
            ),
            "evaluated_at": (
                self.evaluated_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PermissionCheckerMetrics:

    total_evaluations: int

    authorized_evaluations: int

    denied_evaluations: int

    inherited_evaluations: int

    failed_evaluations: int

    loaded_rules: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_evaluations": (
                self.total_evaluations
            ),
            "authorized_evaluations": (
                self
                .authorized_evaluations
            ),
            "denied_evaluations": (
                self
                .denied_evaluations
            ),
            "inherited_evaluations": (
                self
                .inherited_evaluations
            ),
            "failed_evaluations": (
                self.failed_evaluations
            ),
            "loaded_rules": (
                self.loaded_rules
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PermissionChecker:

    matrix_loader: MatrixLoader

    permission_matrix: (
        PermissionMatrix
    )

    checker_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    total_evaluations: int = 0

    authorized_evaluations: int = 0

    denied_evaluations: int = 0

    inherited_evaluations: int = 0

    failed_evaluations: int = 0

    async def evaluate_permission(
        self,
        role: RegistryRole,
        scope: PermissionScope,
        resource: PermissionResource,
        action: PermissionAction,
        conditions: (
            dict[str, str]
            | None
        ) = None,
    ) -> (
        PermissionEvaluationResult
    ):

        async with self.checker_lock:

            logger.info(
                "Evaluating permission",
                extra={
                    "role": role.value,
                    "scope": scope.value,
                    "resource": (
                        resource.value
                    ),
                    "action": (
                        action.value
                    ),
                },
            )

            self.total_evaluations += 1

            try:

                evaluated_conditions = (
                    conditions or {}
                )

                matching_rules = (
                    self
                    ._find_matching_rules(
                        role=role,
                        scope=scope,
                        resource=resource,
                        action=action,
                    )
                )

                if not matching_rules:

                    self.denied_evaluations += 1

                    logger.info(
                        "Permission denied",
                        extra={
                            "role": (
                                role.value
                            ),
                            "resource": (
                                resource
                                .value
                            ),
                            "reason": (
                                "no_matching_rules"
                            ),
                        },
                    )

                    return (
                        PermissionEvaluationResult(
                            authorized=False,
                            matched_rule_id=None,
                            matched_effect=None,
                            evaluated_role=(
                                role.value
                            ),
                            evaluated_scope=(
                                scope.value
                            ),
                            evaluated_resource=(
                                resource
                                .value
                            ),
                            evaluated_action=(
                                action
                                .value
                            ),
                            evaluated_conditions=(
                                evaluated_conditions
                            ),
                            evaluated_at=(
                                datetime.now(
                                    tz=UTC,
                                )
                            ),
                            metadata={
                                "evaluation_reason": (
                                    "no_matching_rules"
                                ),
                            },
                        )
                    )

                deny_rule = (
                    self
                    ._resolve_deny_rule(
                        matching_rules=(
                            matching_rules
                        ),
                        conditions=(
                            evaluated_conditions
                        ),
                    )
                )

                if deny_rule is not None:

                    self.denied_evaluations += 1

                    logger.info(
                        "Permission denied by rule",
                        extra={
                            "rule_id": (
                                deny_rule
                                .rule_id
                            ),
                            "role": (
                                role.value
                            ),
                        },
                    )

                    return (
                        PermissionEvaluationResult(
                            authorized=False,
                            matched_rule_id=(
                                deny_rule
                                .rule_id
                            ),
                            matched_effect=(
                                PermissionEffect
                                .DENY
                                .value
                            ),
                            evaluated_role=(
                                role.value
                            ),
                            evaluated_scope=(
                                scope.value
                            ),
                            evaluated_resource=(
                                resource
                                .value
                            ),
                            evaluated_action=(
                                action
                                .value
                            ),
                            evaluated_conditions=(
                                evaluated_conditions
                            ),
                            evaluated_at=(
                                datetime.now(
                                    tz=UTC,
                                )
                            ),
                            metadata={
                                "evaluation_reason": (
                                    "deny_override"
                                ),
                            },
                        )
                    )

                allow_rule = (
                    self
                    ._resolve_allow_rule(
                        matching_rules=(
                            matching_rules
                        ),
                        conditions=(
                            evaluated_conditions
                        ),
                    )
                )

                if allow_rule is not None:

                    self.authorized_evaluations += 1

                    logger.info(
                        "Permission authorized",
                        extra={
                            "rule_id": (
                                allow_rule
                                .rule_id
                            ),
                            "role": (
                                role.value
                            ),
                        },
                    )

                    return (
                        PermissionEvaluationResult(
                            authorized=True,
                            matched_rule_id=(
                                allow_rule
                                .rule_id
                            ),
                            matched_effect=(
                                PermissionEffect
                                .ALLOW
                                .value
                            ),
                            evaluated_role=(
                                role.value
                            ),
                            evaluated_scope=(
                                scope.value
                            ),
                            evaluated_resource=(
                                resource
                                .value
                            ),
                            evaluated_action=(
                                action
                                .value
                            ),
                            evaluated_conditions=(
                                evaluated_conditions
                            ),
                            evaluated_at=(
                                datetime.now(
                                    tz=UTC,
                                )
                            ),
                            metadata={
                                "evaluation_reason": (
                                    "allow_rule"
                                ),
                            },
                        )
                    )

                self.inherited_evaluations += 1

                logger.info(
                    "Permission inherited",
                    extra={
                        "role": role.value,
                        "resource": (
                            resource.value
                        ),
                    },
                )

                return (
                    PermissionEvaluationResult(
                        authorized=False,
                        matched_rule_id=None,
                        matched_effect=(
                            PermissionEffect
                            .INHERIT
                            .value
                        ),
                        evaluated_role=(
                            role.value
                        ),
                        evaluated_scope=(
                            scope.value
                        ),
                        evaluated_resource=(
                            resource
                            .value
                        ),
                        evaluated_action=(
                            action.value
                        ),
                        evaluated_conditions=(
                            evaluated_conditions
                        ),
                        evaluated_at=(
                            datetime.now(
                                tz=UTC,
                            )
                        ),
                        metadata={
                            "evaluation_reason": (
                                "inheritance_resolution"
                            ),
                        },
                    )
                )

            except Exception as error:

                self.failed_evaluations += 1

                logger.info(
                    "Permission evaluation failed",
                    extra={
                        "role": role.value,
                        "resource": (
                            resource.value
                        ),
                        "action": (
                            action.value
                        ),
                        "error": str(error),
                    },
                )

                raise

    def _find_matching_rules(
        self,
        role: RegistryRole,
        scope: PermissionScope,
        resource: PermissionResource,
        action: PermissionAction,
    ) -> list[PermissionRule]:

        matching_rules: list[
            PermissionRule
        ] = []

        for rule in (
            self.permission_matrix
            .rules
        ):

            if (
                rule.role == role
                and rule.scope == scope
                and rule.resource
                == resource
                and rule.action
                == action
            ):

                matching_rules.append(
                    rule
                )

        return matching_rules

    def _resolve_deny_rule(
        self,
        matching_rules: list[
            PermissionRule
        ],
        conditions: dict[
            str,
            str,
        ],
    ) -> (
        PermissionRule
        | None
    ):

        for rule in matching_rules:

            if (
                rule.effect
                == PermissionEffect
                .DENY
            ):

                if (
                    self
                    ._validate_conditions(
                        rule_conditions=(
                            rule
                            .conditions
                        ),
                        provided_conditions=(
                            conditions
                        ),
                    )
                ):

                    return rule

        return None

    def _resolve_allow_rule(
        self,
        matching_rules: list[
            PermissionRule
        ],
        conditions: dict[
            str,
            str,
        ],
    ) -> (
        PermissionRule
        | None
    ):

        for rule in matching_rules:

            if (
                rule.effect
                == PermissionEffect
                .ALLOW
            ):

                if (
                    self
                    ._validate_conditions(
                        rule_conditions=(
                            rule
                            .conditions
                        ),
                        provided_conditions=(
                            conditions
                        ),
                    )
                ):

                    return rule

        return None

    def _validate_conditions(
        self,
        rule_conditions: dict[
            str,
            str,
        ],
        provided_conditions: dict[
            str,
            str,
        ],
    ) -> bool:

        if not rule_conditions:

            return True

        for (
            condition_key,
            condition_value,
        ) in (
            rule_conditions.items()
        ):

            provided_value = (
                provided_conditions.get(
                    condition_key,
                )
            )

            if (
                provided_value
                != condition_value
            ):

                return False

        return True

    async def reload_matrix(
        self,
    ) -> None:

        async with self.checker_lock:

            logger.info(
                "Reloading permission matrix",
                extra={},
            )

            reloaded_matrix = (
                await self
                .matrix_loader
                .reload_matrix()
            )

            self.permission_matrix = (
                reloaded_matrix
            )

            self.updated_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Permission matrix reloaded",
                extra={
                    "loaded_rules": len(
                        reloaded_matrix
                        .rules
                    ),
                },
            )

    def metrics(
        self,
    ) -> PermissionCheckerMetrics:

        return PermissionCheckerMetrics(
            total_evaluations=(
                self.total_evaluations
            ),
            authorized_evaluations=(
                self
                .authorized_evaluations
            ),
            denied_evaluations=(
                self
                .denied_evaluations
            ),
            inherited_evaluations=(
                self
                .inherited_evaluations
            ),
            failed_evaluations=(
                self.failed_evaluations
            ),
            loaded_rules=len(
                self.permission_matrix
                .rules
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "matrix_loader": (
                self.matrix_loader
                .snapshot()
            ),
            "permission_matrix": (
                self.permission_matrix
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


async def create_permission_checker(
    matrix_path: Path,
) -> PermissionChecker:

    matrix_loader = (
        await create_matrix_loader(
            matrix_path=matrix_path,
        )
    )

    permission_matrix = (
        await matrix_loader
        .get_matrix()
    )

    if permission_matrix is None:

        raise RuntimeError(
            "Permission matrix could not be loaded"
        )

    current_timestamp = datetime.now(
        tz=UTC,
    )

    checker = PermissionChecker(
        matrix_loader=matrix_loader,
        permission_matrix=(
            permission_matrix
        ),
        checker_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Permission checker created",
        extra={
            "matrix_path": str(
                matrix_path
            ),
            "loaded_rules": len(
                permission_matrix
                .rules
            ),
        },
    )

    return checker