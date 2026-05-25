from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4


class PermissionEffect(str, Enum):

    ALLOW = "allow"

    DENY = "deny"

    INHERIT = "inherit"


class PermissionScope(str, Enum):

    GLOBAL = "global"

    ORGANIZATION = "organization"

    PROJECT = "project"

    TENANT = "tenant"

    CAPABILITY = "capability"


class PermissionResource(str, Enum):

    AGENT = "agent"

    WORKFLOW = "workflow"

    TOOL = "tool"

    MODEL = "model"

    SECRET = "secret"

    DEPLOYMENT = "deployment"

    REGISTRY = "registry"

    BILLING = "billing"

    AUDIT = "audit"

    POLICY = "policy"


class PermissionAction(str, Enum):

    CREATE = "create"

    READ = "read"

    UPDATE = "update"

    DELETE = "delete"

    EXECUTE = "execute"

    APPROVE = "approve"

    DEPLOY = "deploy"

    REGISTER = "register"

    MANAGE = "manage"


class RegistryRole(str, Enum):

    PLATFORM_ADMIN = "platform_admin"

    ORGANIZATION_ADMIN = (
        "organization_admin"
    )

    PROJECT_OWNER = "project_owner"

    AGENT_OPERATOR = "agent_operator"

    AUDITOR = "auditor"

    VIEWER = "viewer"


@dataclass(slots=True)
class PermissionRule:

    rule_id: str

    role: RegistryRole

    scope: PermissionScope

    resource: PermissionResource

    action: PermissionAction

    effect: PermissionEffect

    conditions: dict[str, str]

    metadata: dict[str, str]

    created_at: datetime

    updated_at: datetime

    def allow(self) -> None:

        self.effect = (
            PermissionEffect.ALLOW
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def deny(self) -> None:

        self.effect = (
            PermissionEffect.DENY
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def inherit(self) -> None:

        self.effect = (
            PermissionEffect.INHERIT
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def matches(
        self,
        role: RegistryRole,
        scope: PermissionScope,
        resource: PermissionResource,
        action: PermissionAction,
    ) -> bool:

        return (
            self.role == role
            and self.scope == scope
            and self.resource
            == resource
            and self.action == action
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "rule_id": self.rule_id,
            "role": self.role.value,
            "scope": self.scope.value,
            "resource": (
                self.resource.value
            ),
            "action": (
                self.action.value
            ),
            "effect": (
                self.effect.value
            ),
            "conditions": (
                self.conditions
            ),
            "metadata": self.metadata,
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


@dataclass(slots=True)
class PermissionMatrixMetrics:

    total_rules: int

    allow_rules: int

    deny_rules: int

    inherit_rules: int

    registered_roles: int

    supported_resources: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_rules": (
                self.total_rules
            ),
            "allow_rules": (
                self.allow_rules
            ),
            "deny_rules": (
                self.deny_rules
            ),
            "inherit_rules": (
                self.inherit_rules
            ),
            "registered_roles": (
                self.registered_roles
            ),
            "supported_resources": (
                self.supported_resources
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class PermissionMatrix:

    matrix_id: str

    matrix_name: str

    version: str

    rules: list[PermissionRule]

    metadata: dict[str, str]

    created_at: datetime

    updated_at: datetime

    def add_rule(
        self,
        rule: PermissionRule,
    ) -> None:

        self.rules.append(rule)

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def remove_rule(
        self,
        rule_id: str,
    ) -> bool:

        for index, rule in enumerate(
            self.rules
        ):

            if (
                rule.rule_id
                == rule_id
            ):

                del self.rules[index]

                self.updated_at = (
                    datetime.now(
                        tz=UTC,
                    )
                )

                return True

        return False

    def authorize(
        self,
        role: RegistryRole,
        scope: PermissionScope,
        resource: PermissionResource,
        action: PermissionAction,
    ) -> bool:

        matching_rules = [
            rule
            for rule in self.rules
            if rule.matches(
                role=role,
                scope=scope,
                resource=resource,
                action=action,
            )
        ]

        if not matching_rules:

            return False

        for rule in matching_rules:

            if (
                rule.effect
                == PermissionEffect.DENY
            ):

                return False

        return any(
            rule.effect
            == PermissionEffect.ALLOW
            for rule in matching_rules
        )

    def role_permissions(
        self,
        role: RegistryRole,
    ) -> list[PermissionRule]:

        return [
            rule
            for rule in self.rules
            if rule.role == role
        ]

    def metrics(
        self,
    ) -> PermissionMatrixMetrics:

        allow_rules = 0

        deny_rules = 0

        inherit_rules = 0

        unique_roles: set[
            RegistryRole
        ] = set()

        unique_resources: set[
            PermissionResource
        ] = set()

        for rule in self.rules:

            unique_roles.add(
                rule.role
            )

            unique_resources.add(
                rule.resource
            )

            if (
                rule.effect
                == PermissionEffect.ALLOW
            ):

                allow_rules += 1

            elif (
                rule.effect
                == PermissionEffect.DENY
            ):

                deny_rules += 1

            elif (
                rule.effect
                == PermissionEffect.INHERIT
            ):

                inherit_rules += 1

        return PermissionMatrixMetrics(
            total_rules=len(
                self.rules
            ),
            allow_rules=allow_rules,
            deny_rules=deny_rules,
            inherit_rules=(
                inherit_rules
            ),
            registered_roles=len(
                unique_roles
            ),
            supported_resources=len(
                unique_resources
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "matrix_id": self.matrix_id,
            "matrix_name": (
                self.matrix_name
            ),
            "version": self.version,
            "rules": [
                rule.snapshot()
                for rule in self.rules
            ],
            "metadata": self.metadata,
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


def create_permission_rule(
    role: RegistryRole,
    scope: PermissionScope,
    resource: PermissionResource,
    action: PermissionAction,
    effect: PermissionEffect,
    conditions: (
        dict[str, str]
        | None
    ) = None,
    metadata: dict[str, str] | None = None,
) -> PermissionRule:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    return PermissionRule(
        rule_id=str(
            uuid4()
        ),
        role=role,
        scope=scope,
        resource=resource,
        action=action,
        effect=effect,
        conditions=conditions or {},
        metadata=metadata or {},
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )


def create_permission_matrix(
    matrix_name: str,
    version: str,
    rules: (
        list[PermissionRule]
        | None
    ) = None,
    metadata: dict[str, str] | None = None,
) -> PermissionMatrix:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    return PermissionMatrix(
        matrix_id=str(
            uuid4()
        ),
        matrix_name=matrix_name,
        version=version,
        rules=rules or [],
        metadata=metadata or {},
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )