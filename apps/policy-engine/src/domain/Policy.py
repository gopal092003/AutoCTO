from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import hashlib
import json
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# POLICY ENUMS
=====================================================


class PolicyType(StrEnum):
    SECURITY = "security"

    EXECUTION = "execution"

    DEPLOYMENT = "deployment"

    REPOSITORY = "repository"

    SANDBOX = "sandbox"

    NETWORK = "network"

    WORKFLOW = "workflow"


class PolicyStatus(StrEnum):
    ACTIVE = "active"

    DISABLED = "disabled"

    DRAFT = "draft"

    ARCHIVED = "archived"


class PolicyDecision(StrEnum):
    ALLOW = "allow"

    DENY = "deny"

    WARN = "warn"

    REQUIRE_APPROVAL = (
        "require_approval"
    )


class PolicySeverity(StrEnum):
    LOW = "low"

    MEDIUM = "medium"

    HIGH = "high"

    CRITICAL = "critical"


=====================================================
# POLICY RULE
=====================================================


@dataclass(slots=True)
class PolicyRule:
    rule_id: str
    name: str
    description: str
    condition: dict[str, Any]
    decision: PolicyDecision
    severity: PolicySeverity
    enabled: bool
    created_at: datetime

    def serialize_rule(
        self,
    ) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "name": self.name,
            "description": (
                self.description
            ),
            "condition": (
                self.condition
            ),
            "decision": (
                self.decision.value
            ),
            "severity": (
                self.severity.value
            ),
            "enabled": self.enabled,
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "name": self.name,
            "decision": (
                self.decision.value
            ),
            "severity": (
                self.severity.value
            ),
            "enabled": self.enabled,
        }


=====================================================
# POLICY EVALUATION RESULT
=====================================================


@dataclass(slots=True)
class PolicyEvaluationResult:
    evaluation_id: str
    policy_id: str
    decision: PolicyDecision
    matched_rules: list[
        PolicyRule
    ]
    violations: list[str]
    metadata: dict[str, Any]
    evaluated_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "evaluation_id": (
                self.evaluation_id
            ),
            "policy_id": (
                self.policy_id
            ),
            "decision": (
                self.decision.value
            ),
            "matched_rules": [
                rule.serialize_rule()
                for rule in (
                    self.matched_rules
                )
            ],
            "violations": (
                self.violations
            ),
            "metadata": (
                self.metadata
            ),
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "evaluation_id": (
                self.evaluation_id
            ),
            "policy_id": (
                self.policy_id
            ),
            "decision": (
                self.decision.value
            ),
            "matched_rule_count": len(
                self.matched_rules,
            ),
            "violation_count": len(
                self.violations,
            ),
        }


=====================================================
# POLICY
=====================================================


@dataclass(slots=True)
class Policy:
    policy_id: str
    name: str
    description: str
    policy_type: PolicyType
    status: PolicyStatus
    version: str
    rules: list[PolicyRule]
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    async def evaluate(
        self,
        payload: dict[str, Any],
    ) -> PolicyEvaluationResult:
        logger.info(
            "policy_evaluation_started",
            extra={
                "policy_id": (
                    self.policy_id
                ),
                "payload_keys": list(
                    payload.keys(),
                ),
            },
        )

        matched_rules: list[
            PolicyRule
        ] = []

        violations: list[
            str
        ] = []

        final_decision = (
            PolicyDecision.ALLOW
        )

        for rule in self.rules:
            if not rule.enabled:
                continue

            matched = (
                await self._evaluate_rule(
                    rule=rule,
                    payload=payload,
                )
            )

            if not matched:
                continue

            matched_rules.append(
                rule,
            )

            if (
                rule.decision ==
                PolicyDecision.DENY
            ):
                final_decision = (
                    PolicyDecision.DENY
                )

                violations.append(
                    rule.description,
                )

            elif (
                rule.decision ==
                PolicyDecision.WARN
                and final_decision !=
                PolicyDecision.DENY
            ):
                final_decision = (
                    PolicyDecision.WARN
                )

            elif (
                rule.decision ==
                PolicyDecision.REQUIRE_APPROVAL
                and final_decision not in [
                    PolicyDecision.DENY,
                    PolicyDecision.WARN,
                ]
            ):
                final_decision = (
                    PolicyDecision.REQUIRE_APPROVAL
                )

        result = (
            PolicyEvaluationResult(
                evaluation_id=str(
                    uuid.uuid4(),
                ),
                policy_id=(
                    self.policy_id
                ),
                decision=(
                    final_decision
                ),
                matched_rules=(
                    matched_rules
                ),
                violations=(
                    violations
                ),
                metadata={
                    "policy_version": (
                        self.version
                    ),
                    "payload_hash": (
                        self._hash_payload(
                            payload,
                        )
                    ),
                },
                evaluated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        logger.info(
            "policy_evaluation_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    async def add_rule(
        self,
        rule: PolicyRule,
    ) -> None:
        self.rules.append(
            rule,
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

        logger.info(
            "policy_rule_added",
            extra={
                "policy_id": (
                    self.policy_id
                ),
                "rule": (
                    rule.snapshot()
                ),
            },
        )

    async def disable_rule(
        self,
        rule_id: str,
    ) -> bool:
        for rule in self.rules:
            if (
                rule.rule_id ==
                rule_id
            ):
                rule.enabled = False

                self.updated_at = (
                    datetime.now(
                        UTC,
                    )
                )

                logger.warning(
                    "policy_rule_disabled",
                    extra={
                        "policy_id": (
                            self.policy_id
                        ),
                        "rule_id": (
                            rule_id
                        ),
                    },
                )

                return True

        return False

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_id": (
                self.policy_id
            ),
            "name": self.name,
            "policy_type": (
                self.policy_type.value
            ),
            "status": (
                self.status.value
            ),
            "version": self.version,
            "rule_count": len(
                self.rules,
            ),
            "enabled_rule_count": len(
                [
                    rule
                    for rule in (
                        self.rules
                    )
                    if rule.enabled
                ]
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
        }

    def serialize_policy(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_id": (
                self.policy_id
            ),
            "name": self.name,
            "description": (
                self.description
            ),
            "policy_type": (
                self.policy_type.value
            ),
            "status": (
                self.status.value
            ),
            "version": self.version,
            "rules": [
                rule.serialize_rule()
                for rule in (
                    self.rules
                )
            ],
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

    async def _evaluate_rule(
        self,
        rule: PolicyRule,
        payload: dict[str, Any],
    ) -> bool:
        for key, expected_value in (
            rule.condition.items()
        ):
            actual_value = (
                payload.get(
                    key,
                )
            )

            if (
                actual_value !=
                expected_value
            ):
                return False

        return True

    def _hash_payload(
        self,
        payload: dict[str, Any],
    ) -> str:
        serialized = json.dumps(
            payload,
            sort_keys=True,
        )

        return hashlib.sha256(
            serialized.encode(
                "utf-8",
            ),
        ).hexdigest()


=====================================================
# FACTORIES
=====================================================


def create_policy_rule(
    name: str,
    description: str,
    condition: dict[str, Any],
    decision: PolicyDecision,
    severity: PolicySeverity,
    enabled: bool = True,
) -> PolicyRule:
    return PolicyRule(
        rule_id=str(
            uuid.uuid4(),
        ),
        name=name,
        description=description,
        condition=condition,
        decision=decision,
        severity=severity,
        enabled=enabled,
        created_at=datetime.now(
            UTC,
        ),
    )


def create_policy(
    name: str,
    description: str,
    policy_type: PolicyType,
    version: str = "1.0.0",
    metadata: (
        dict[str, Any] | None
    ) = None,
) -> Policy:
    now = datetime.now(
        UTC,
    )

    return Policy(
        policy_id=str(
            uuid.uuid4(),
        ),
        name=name,
        description=description,
        policy_type=policy_type,
        status=PolicyStatus.ACTIVE,
        version=version,
        rules=[],
        metadata=(
            metadata or {}
        ),
        created_at=now,
        updated_at=now,
    )