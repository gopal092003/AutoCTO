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
# AI POLICY REQUEST
=====================================================


@dataclass(slots=True)
class EnforceAIPolicyRequest:
    policy: Policy

    provider: str

    model: str

    prompt: str

    tenant_id: str

    project_id: str

    execution_id: str | None

    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_id": (
                self.policy.policy_id
            ),
            "provider": (
                self.provider
            ),
            "model": self.model,
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "execution_id": (
                self.execution_id
            ),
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
            "provider": (
                self.provider
            ),
            "model": self.model,
            "tenant_id": (
                self.tenant_id
            ),
        }


=====================================================
# AI POLICY RESPONSE
=====================================================


@dataclass(slots=True)
class EnforceAIPolicyResponse:
    evaluation: (
        PolicyEvaluationResult
    )

    decision: PolicyDecision

    allowed: bool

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
            "allowed": (
                self.allowed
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
            "allowed": (
                self.allowed
            ),
            "decision_type": (
                self.decision.decision_type.value
            ),
        }


=====================================================
# AI POLICY ENFORCEMENT SERVICE
=====================================================


@dataclass(slots=True)
class AIPolicyEnforcementService:
    blocked_keywords: list[str]

    async def enforce(
        self,
        request: (
            EnforceAIPolicyRequest
        ),
    ) -> EnforceAIPolicyResponse:
        logger.info(
            "ai_policy_enforcement_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        payload = {
            "provider": (
                request.provider
            ),
            "model": (
                request.model
            ),
            "tenant_id": (
                request.tenant_id
            ),
            "project_id": (
                request.project_id
            ),
        }

        evaluation = (
            await request.policy.evaluate(
                payload=payload,
            )
        )

        prompt_violations = (
            await self._scan_prompt(
                request.prompt,
            )
        )

        deny_detected = (
            evaluation.decision.value
            == "deny"
        )

        if prompt_violations:
            deny_detected = True

        decision_type = (
            DecisionType.DENY
            if deny_detected
            else (
                DecisionType.ALLOW
            )
        )

        severity = (
            DecisionSeverity.HIGH
            if prompt_violations
            else (
                self._resolve_severity(
                    evaluation,
                )
            )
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
                approved=(
                    not deny_detected
                ),
                metadata={
                    "provider": (
                        request.provider
                    ),
                    "model": (
                        request.model
                    ),
                    "tenant_id": (
                        request.tenant_id
                    ),
                    "project_id": (
                        request.project_id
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
                    category="ai_policy",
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

        for keyword in (
            prompt_violations
        ):
            violation = (
                create_policy_violation(
                    rule_id=(
                        "blocked_prompt_keyword"
                    ),
                    category=(
                        "prompt_security"
                    ),
                    message=(
                        f"blocked keyword "
                        f"detected: {keyword}"
                    ),
                    severity=(
                        DecisionSeverity.HIGH
                    ),
                    metadata={
                        "keyword": keyword,
                    },
                )
            )

            decision.add_violation(
                violation,
            )

        await self._attach_actions(
            decision=decision,
            deny_detected=(
                deny_detected
            ),
            prompt_violations=(
                prompt_violations
            ),
        )

        response = (
            EnforceAIPolicyResponse(
                evaluation=evaluation,
                decision=decision,
                allowed=(
                    not deny_detected
                ),
                completed_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        logger.info(
            "ai_policy_enforcement_completed",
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
                "ai_policy_enforcement"
            ),
            "blocked_keyword_count": len(
                self.blocked_keywords,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _scan_prompt(
        self,
        prompt: str,
    ) -> list[str]:
        lowered_prompt = (
            prompt.lower()
        )

        matches: list[str] = []

        for keyword in (
            self.blocked_keywords
        ):
            if (
                keyword.lower()
                in lowered_prompt
            ):
                matches.append(
                    keyword,
                )

        return matches

    async def _attach_actions(
        self,
        decision: PolicyDecision,
        deny_detected: bool,
        prompt_violations: list[str],
    ) -> None:
        if deny_detected:
            block_action = (
                create_policy_action(
                    action_type=(
                        "ai.request.block"
                    ),
                    parameters={
                        "reason": (
                            "policy_violation"
                        ),
                    },
                    blocking=True,
                )
            )

            decision.add_action(
                block_action,
            )

            audit_action = (
                create_policy_action(
                    action_type=(
                        "audit.security_event"
                    ),
                    parameters={
                        "prompt_violation_count": len(
                            prompt_violations,
                        ),
                    },
                    blocking=False,
                )
            )

            decision.add_action(
                audit_action,
            )

        else:
            allow_action = (
                create_policy_action(
                    action_type=(
                        "ai.request.allow"
                    ),
                    parameters={
                        "approved": True,
                    },
                    blocking=False,
                )
            )

            decision.add_action(
                allow_action,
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


def create_ai_policy_enforcement_service(
) -> (
    AIPolicyEnforcementService
):
    return (
        AIPolicyEnforcementService(
            blocked_keywords=[
                "rm -rf /",
                "credential dump",
                "exfiltrate",
                "disable firewall",
                "container escape",
                "privilege escalation",
                "token theft",
                "reverse shell",
            ],
        )
    )