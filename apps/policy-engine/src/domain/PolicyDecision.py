from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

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
# POLICY DECISION ENUM
=====================================================


class DecisionType(StrEnum):
    ALLOW = "allow"

    DENY = "deny"

    WARN = "warn"

    REQUIRE_APPROVAL = (
        "require_approval"
    )

    QUARANTINE = "quarantine"

    ESCALATE = "escalate"


class DecisionSeverity(StrEnum):
    LOW = "low"

    MEDIUM = "medium"

    HIGH = "high"

    CRITICAL = "critical"


=====================================================
# POLICY VIOLATION
=====================================================


@dataclass(slots=True)
class PolicyViolation:
    violation_id: str
    rule_id: str
    category: str
    message: str
    severity: DecisionSeverity
    metadata: dict[str, Any]
    created_at: datetime

    def serialize_violation(
        self,
    ) -> dict[str, Any]:
        return {
            "violation_id": (
                self.violation_id
            ),
            "rule_id": self.rule_id,
            "category": (
                self.category
            ),
            "message": self.message,
            "severity": (
                self.severity.value
            ),
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "violation_id": (
                self.violation_id
            ),
            "rule_id": self.rule_id,
            "severity": (
                self.severity.value
            ),
            "category": (
                self.category
            ),
        }


=====================================================
# POLICY DECISION ACTION
=====================================================


@dataclass(slots=True)
class PolicyDecisionAction:
    action_id: str
    action_type: str
    parameters: dict[str, Any]
    blocking: bool
    created_at: datetime

    def serialize_action(
        self,
    ) -> dict[str, Any]:
        return {
            "action_id": (
                self.action_id
            ),
            "action_type": (
                self.action_type
            ),
            "parameters": (
                self.parameters
            ),
            "blocking": (
                self.blocking
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "action_id": (
                self.action_id
            ),
            "action_type": (
                self.action_type
            ),
            "blocking": (
                self.blocking
            ),
        }


=====================================================
# POLICY DECISION
=====================================================


@dataclass(slots=True)
class PolicyDecision:
    decision_id: str
    policy_id: str
    execution_id: str | None
    decision_type: DecisionType
    severity: DecisionSeverity
    approved: bool
    violations: list[
        PolicyViolation
    ]
    actions: list[
        PolicyDecisionAction
    ]
    metadata: dict[str, Any]
    evaluated_at: datetime

    def add_violation(
        self,
        violation: PolicyViolation,
    ) -> None:
        self.violations.append(
            violation,
        )

        logger.warning(
            "policy_violation_added",
            extra={
                "decision_id": (
                    self.decision_id
                ),
                "violation": (
                    violation.snapshot()
                ),
            },
        )

    def add_action(
        self,
        action: (
            PolicyDecisionAction
        ),
    ) -> None:
        self.actions.append(
            action,
        )

        logger.info(
            "policy_action_added",
            extra={
                "decision_id": (
                    self.decision_id
                ),
                "action": (
                    action.snapshot()
                ),
            },
        )

    def is_blocking(
        self,
    ) -> bool:
        if (
            self.decision_type ==
            DecisionType.DENY
        ):
            return True

        if (
            self.decision_type ==
            DecisionType.QUARANTINE
        ):
            return True

        return any(
            action.blocking
            for action in (
                self.actions
            )
        )

    def serialize_decision(
        self,
    ) -> dict[str, Any]:
        return {
            "decision_id": (
                self.decision_id
            ),
            "policy_id": (
                self.policy_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "decision_type": (
                self.decision_type.value
            ),
            "severity": (
                self.severity.value
            ),
            "approved": (
                self.approved
            ),
            "violations": [
                violation.serialize_violation()
                for violation in (
                    self.violations
                )
            ],
            "actions": [
                action.serialize_action()
                for action in (
                    self.actions
                )
            ],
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
            "decision_id": (
                self.decision_id
            ),
            "policy_id": (
                self.policy_id
            ),
            "decision_type": (
                self.decision_type.value
            ),
            "severity": (
                self.severity.value
            ),
            "approved": (
                self.approved
            ),
            "violation_count": len(
                self.violations,
            ),
            "action_count": len(
                self.actions,
            ),
            "blocking": (
                self.is_blocking()
            ),
        }

    def to_json(
        self,
    ) -> str:
        return json.dumps(
            self.serialize_decision(),
            indent=2,
        )


=====================================================
# FACTORIES
=====================================================


def create_policy_violation(
    rule_id: str,
    category: str,
    message: str,
    severity: DecisionSeverity,
    metadata: (
        dict[str, Any] | None
    ) = None,
) -> PolicyViolation:
    return PolicyViolation(
        violation_id=str(
            uuid.uuid4(),
        ),
        rule_id=rule_id,
        category=category,
        message=message,
        severity=severity,
        metadata=(
            metadata or {}
        ),
        created_at=datetime.now(
            UTC,
        ),
    )


def create_policy_action(
    action_type: str,
    parameters: (
        dict[str, Any] | None
    ) = None,
    blocking: bool = False,
) -> PolicyDecisionAction:
    return PolicyDecisionAction(
        action_id=str(
            uuid.uuid4(),
        ),
        action_type=action_type,
        parameters=(
            parameters or {}
        ),
        blocking=blocking,
        created_at=datetime.now(
            UTC,
        ),
    )


def create_policy_decision(
    policy_id: str,
    decision_type: DecisionType,
    severity: DecisionSeverity,
    execution_id: (
        str | None
    ) = None,
    approved: bool = True,
    metadata: (
        dict[str, Any] | None
    ) = None,
) -> PolicyDecision:
    return PolicyDecision(
        decision_id=str(
            uuid.uuid4(),
        ),
        policy_id=policy_id,
        execution_id=execution_id,
        decision_type=decision_type,
        severity=severity,
        approved=approved,
        violations=[],
        actions=[],
        metadata=(
            metadata or {}
        ),
        evaluated_at=datetime.now(
            UTC,
        ),
    )