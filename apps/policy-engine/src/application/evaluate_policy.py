from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# LOCAL IMPORTS
=====================================================

from domain.Policy import Policy
from domain.Policy import (
    PolicyEvaluationResult,
)
from domain.PolicyDecision import (
    DecisionSeverity,
)
from domain.PolicyDecision import (
    DecisionType,
)
from domain.PolicyDecision import (
    PolicyDecision,
)
from domain.PolicyDecision import (
    create_policy_action,
)
from domain.PolicyDecision import (
    create_policy_decision,
)
from domain.PolicyDecision import (
    create_policy_violation,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# EVALUATION REQUEST
=====================================================


@dataclass(slots=True)
class EvaluatePolicyRequest:
    policy: Policy
    payload: dict[str, Any]
    execution_id: str | None
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_id": (
                self.policy.policy_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "payload": self.payload,
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_id": (
                self.policy.policy_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "payload_keys": list(
                self.payload.keys(),
            ),
        }


=====================================================
# EVALUATION RESPONSE
=====================================================


@dataclass(slots=True)
class EvaluatePolicyResponse:
    evaluation: (
        PolicyEvaluationResult
    )

    decision: PolicyDecision

    completed_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "evaluation": (
                self.evaluation.serialize_result()
            ),
            "decision": (
                self.decision.serialize_decision()
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "evaluation_id": (
                self.evaluation.evaluation_id
            ),
            "decision_id": (
                self.decision.decision_id
            ),
            "decision_type": (
                self.decision.decision_type.value
            ),
        }


=====================================================
# POLICY EVALUATOR
=====================================================


@dataclass(slots=True)
class PolicyEvaluator:
    async def evaluate(
        self,
        request: EvaluatePolicyRequest,
    ) -> EvaluatePolicyResponse:
        logger.info(
            "policy_evaluation_workflow_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        evaluation = (
            await request.policy.evaluate(
                payload=(
                    request.payload
                ),
            )
        )

        decision_type = (
            self._map_decision_type(
                evaluation.decision.value,
            )
        )

        severity = (
            self._resolve_severity(
                evaluation=evaluation,
            )
        )

        approved = (
            decision_type not in [
                DecisionType.DENY,
                DecisionType.QUARANTINE,
            ]
        )

        decision = (
            create_policy_decision(
                policy_id=(
                    request.policy.policy_id
                ),
                execution_id=(
                    request.execution_id
                ),
                decision_type=(
                    decision_type
                ),
                severity=severity,
                approved=approved,
                metadata={
                    "policy_version": (
                        request.policy.version
                    ),
                    "evaluation_id": (
                        evaluation.evaluation_id
                    ),
                    "workflow": (
                        "policy_evaluation"
                    ),
                },
            )
        )

        for matched_rule in (
            evaluation.matched_rules
        ):
            violation = (
                create_policy_violation(
                    rule_id=(
                        matched_rule.rule_id
                    ),
                    category=(
                        request.policy.policy_type.value
                    ),
                    message=(
                        matched_rule.description
                    ),
                    severity=(
                        self._map_rule_severity(
                            matched_rule.severity.value,
                        )
                    ),
                    metadata={
                        "rule_name": (
                            matched_rule.name
                        ),
                    },
                )
            )

            decision.add_violation(
                violation,
            )

        await self._attach_actions(
            decision=decision,
            evaluation=evaluation,
        )

        response = (
            EvaluatePolicyResponse(
                evaluation=evaluation,
                decision=decision,
                completed_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        logger.info(
            "policy_evaluation_workflow_completed",
            extra={
                "response": (
                    response.snapshot()
                ),
            },
        )

        return response

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "policy_evaluator"
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _attach_actions(
        self,
        decision: PolicyDecision,
        evaluation: (
            PolicyEvaluationResult
        ),
    ) -> None:
        if (
            decision.decision_type ==
            DecisionType.DENY
        ):
            action = (
                create_policy_action(
                    action_type=(
                        "execution.block"
                    ),
                    parameters={
                        "reason": (
                            "policy_denied"
                        ),
                    },
                    blocking=True,
                )
            )

            decision.add_action(
                action,
            )

        elif (
            decision.decision_type ==
            DecisionType.WARN
        ):
            action = (
                create_policy_action(
                    action_type=(
                        "notification.warn"
                    ),
                    parameters={
                        "violations": (
                            evaluation.violations
                        ),
                    },
                    blocking=False,
                )
            )

            decision.add_action(
                action,
            )

        elif (
            decision.decision_type ==
            DecisionType.REQUIRE_APPROVAL
        ):
            action = (
                create_policy_action(
                    action_type=(
                        "approval.required"
                    ),
                    parameters={
                        "matched_rule_count": len(
                            evaluation.matched_rules,
                        ),
                    },
                    blocking=True,
                )
            )

            decision.add_action(
                action,
            )

    def _map_decision_type(
        self,
        value: str,
    ) -> DecisionType:
        mapping = {
            "allow": (
                DecisionType.ALLOW
            ),
            "deny": (
                DecisionType.DENY
            ),
            "warn": (
                DecisionType.WARN
            ),
            "require_approval": (
                DecisionType.REQUIRE_APPROVAL
            ),
        }

        return mapping.get(
            value,
            DecisionType.DENY,
        )

    def _resolve_severity(
        self,
        evaluation: (
            PolicyEvaluationResult
        ),
    ) -> DecisionSeverity:
        severities = [
            rule.severity.value
            for rule in (
                evaluation.matched_rules
            )
        ]

        if "critical" in severities:
            return (
                DecisionSeverity.CRITICAL
            )

        if "high" in severities:
            return (
                DecisionSeverity.HIGH
            )

        if "medium" in severities:
            return (
                DecisionSeverity.MEDIUM
            )

        return (
            DecisionSeverity.LOW
        )

    def _map_rule_severity(
        self,
        severity: str,
    ) -> DecisionSeverity:
        mapping = {
            "low": (
                DecisionSeverity.LOW
            ),
            "medium": (
                DecisionSeverity.MEDIUM
            ),
            "high": (
                DecisionSeverity.HIGH
            ),
            "critical": (
                DecisionSeverity.CRITICAL
            ),
        }

        return mapping.get(
            severity,
            DecisionSeverity.LOW,
        )


=====================================================
# FACTORY
=====================================================


def create_policy_evaluator(
) -> PolicyEvaluator:
    return PolicyEvaluator()