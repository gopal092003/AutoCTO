from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

import structlog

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
class PermissionCheckResult:

    authorized: bool

    evaluated_role: str

    evaluated_scope: str

    evaluated_resource: str

    evaluated_action: str

    matched_rule_id: str | None

    matched_effect: str | None

    evaluated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "authorized": (
                self.authorized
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
            "matched_rule_id": (
                self.matched_rule_id
            ),
            "matched_effect": (
                self.matched_effect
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

    total_checks: int

    authorized_checks: int

    denied_checks: int

    inherited_checks: int

    failed_checks: int

    registered_rules: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_checks": (
                self.total_checks
            ),
            "authorized_checks": (
                self.authorized_checks
            ),
            "denied_checks": (
                self.denied_checks
            ),
            "inherited_checks": (
                self.inherited_checks
            ),
            "failed_checks": (
                self.failed_checks
            ),
            "registered_rules": (
                self.registered_rules
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PermissionChecker:

    permission_matrix: (
        PermissionMatrix
    )

    checker_lock: asyncio.Lock

    total_checks: int = 0

    authorized_checks: int = 0

    denied_checks: int = 0

    inherited_checks: int = 0

    failed_checks: int = 0

    async def check_permission(
        self,
        role: RegistryRole,
        scope: PermissionScope,
        resource: PermissionResource,
        action: PermissionAction,
        context: (
            dict[str, str]
            | None
        ) = None,
    ) -> PermissionCheckResult:

        async with self.checker_lock:

            logger.info(
                "Checking permission",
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

            self.total_checks += 1

            try:

                matching_rules = [
                    rule
                    for rule in (
                        self
                        .permission_matrix
                        .rules
                    )
                    if rule.matches(
                        role=role,
                        scope=scope,
                        resource=resource,
                        action=action,
                    )
                ]

                matched_rule: (
                    PermissionRule
                    | None
                ) = None

                authorized = False

                matched_effect: (
                    str
                    | None
                ) = None

                if matching_rules:

                    deny_rules = [
                        rule
                        for rule in (
                            matching_rules
                        )
                        if (
                            rule.effect
                            == PermissionEffect
                            .DENY
                        )
                    ]

                    if deny_rules:

                        matched_rule = (
                            deny_rules[0]
                        )

                        authorized = False

                        matched_effect = (
                            PermissionEffect
                            .DENY
                            .value
                        )

                        self.denied_checks += 1

                    else:

                        allow_rules = [
                            rule
                            for rule in (
                                matching_rules
                            )
                            if (
                                rule.effect
                                == PermissionEffect
                                .ALLOW
                            )
                        ]

                        if allow_rules:

                            matched_rule = (
                                allow_rules[0]
                            )

                            authorized = True

                            matched_effect = (
                                PermissionEffect
                                .ALLOW
                                .value
                            )

                            self.authorized_checks += 1

                        else:

                            inherit_rules = [
                                rule
                                for rule in (
                                    matching_rules
                                )
                                if (
                                    rule.effect
                                    == PermissionEffect
                                    .INHERIT
                                )
                            ]

                            if inherit_rules:

                                matched_rule = (
                                    inherit_rules[
                                        0
                                    ]
                                )

                                authorized = False

                                matched_effect = (
                                    PermissionEffect
                                    .INHERIT
                                    .value
                                )

                                self.inherited_checks += 1

                else:

                    self.denied_checks += 1

                result = (
                    PermissionCheckResult(
                        authorized=(
                            authorized
                        ),
                        evaluated_role=(
                            role.value
                        ),
                        evaluated_scope=(
                            scope.value
                        ),
                        evaluated_resource=(
                            resource.value
                        ),
                        evaluated_action=(
                            action.value
                        ),
                        matched_rule_id=(
                            matched_rule
                            .rule_id
                            if (
                                matched_rule
                                is not None
                            )
                            else None
                        ),
                        matched_effect=(
                            matched_effect
                        ),
                        evaluated_at=(
                            datetime.now(
                                tz=UTC,
                            )
                        ),
                        metadata={
                            "matrix_id": (
                                self
                                .permission_matrix
                                .matrix_id
                            ),
                            "context_size": str(
                                len(
                                    context
                                    or {}
                                )
                            ),
                        },
                    )
                )

                logger.info(
                    "Permission evaluated",
                    extra={
                        "authorized": (
                            authorized
                        ),
                        "role": (
                            role.value
                        ),
                        "resource": (
                            resource.value
                        ),
                        "action": (
                            action.value
                        ),
                        "matched_rule_id": (
                            matched_rule
                            .rule_id
                            if (
                                matched_rule
                                is not None
                            )
                            else None
                        ),
                    },
                )

                return result

            except Exception as error:

                self.failed_checks += 1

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

    async def validate_permissions(
        self,
        role: RegistryRole,
        scope: PermissionScope,
        permission_requests: list[
            tuple[
                PermissionResource,
                PermissionAction,
            ]
        ],
    ) -> bool:

        async with self.checker_lock:

            logger.info(
                "Validating permission batch",
                extra={
                    "role": role.value,
                    "scope": scope.value,
                    "permission_count": len(
                        permission_requests
                    ),
                },
            )

            for (
                resource,
                action,
            ) in permission_requests:

                result = (
                    await self
                    .check_permission(
                        role=role,
                        scope=scope,
                        resource=resource,
                        action=action,
                    )
                )

                if (
                    not result.authorized
                ):

                    logger.info(
                        "Permission batch validation failed",
                        extra={
                            "role": (
                                role.value
                            ),
                            "resource": (
                                resource
                                .value
                            ),
                            "action": (
                                action
                                .value
                            ),
                        },
                    )

                    return False

            logger.info(
                "Permission batch validated",
                extra={
                    "role": role.value,
                    "permission_count": len(
                        permission_requests
                    ),
                },
            )

            return True

    def metrics(
        self,
    ) -> PermissionCheckerMetrics:

        return (
            PermissionCheckerMetrics(
                total_checks=(
                    self.total_checks
                ),
                authorized_checks=(
                    self
                    .authorized_checks
                ),
                denied_checks=(
                    self.denied_checks
                ),
                inherited_checks=(
                    self
                    .inherited_checks
                ),
                failed_checks=(
                    self.failed_checks
                ),
                registered_rules=len(
                    self
                    .permission_matrix
                    .rules
                ),
            )
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "permission_matrix": (
                self.permission_matrix
                .snapshot()
            ),
            "metrics": (
                self.metrics()
                .snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_permission_checker(
    permission_matrix: (
        PermissionMatrix
    ),
) -> PermissionChecker:

    checker = PermissionChecker(
        permission_matrix=(
            permission_matrix
        ),
        checker_lock=asyncio.Lock(),
    )

    logger.info(
        "Permission checker created",
        extra={
            "matrix_id": (
                permission_matrix
                .matrix_id
            ),
            "registered_rules": len(
                permission_matrix
                .rules
            ),
        },
    )

    return checker