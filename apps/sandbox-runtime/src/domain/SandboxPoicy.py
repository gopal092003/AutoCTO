from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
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
# ENUMS
=====================================================


class PolicyDecision(StrEnum):
    ALLOW = "allow"

    DENY = "deny"

    REVIEW = "review"

    QUARANTINE = "quarantine"


class PolicySeverity(StrEnum):
    CRITICAL = "critical"

    HIGH = "high"

    MEDIUM = "medium"

    LOW = "low"

    INFO = "info"


=====================================================
# COMMAND POLICY RULE
=====================================================


@dataclass(slots=True)
class CommandPolicyRule:
    category: str
    severity: PolicySeverity
    patterns: list[str]
    decision: PolicyDecision
    reason: str

    def serialize_rule(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "severity": (
                self.severity.value
            ),
            "patterns": (
                self.patterns
            ),
            "decision": (
                self.decision.value
            ),
            "reason": self.reason,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "severity": (
                self.severity.value
            ),
            "decision": (
                self.decision.value
            ),
            "pattern_count": len(
                self.patterns,
            ),
        }


=====================================================
# NETWORK POLICY RULE
=====================================================


@dataclass(slots=True)
class NetworkPolicyRule:
    category: str
    blocked_domains: list[str]
    allowed_domains: list[str]
    allow_external_egress: bool
    reason: str

    def serialize_rule(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "blocked_domains": (
                self.blocked_domains
            ),
            "allowed_domains": (
                self.allowed_domains
            ),
            "allow_external_egress": (
                self.allow_external_egress
            ),
            "reason": self.reason,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "blocked_domain_count": len(
                self.blocked_domains,
            ),
            "allowed_domain_count": len(
                self.allowed_domains,
            ),
        }


=====================================================
# FILESYSTEM POLICY RULE
=====================================================


@dataclass(slots=True)
class FilesystemPolicyRule:
    category: str
    blocked_paths: list[str]
    writable_paths: list[str]
    read_only_root: bool
    reason: str

    def serialize_rule(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "blocked_paths": (
                self.blocked_paths
            ),
            "writable_paths": (
                self.writable_paths
            ),
            "read_only_root": (
                self.read_only_root
            ),
            "reason": self.reason,
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "blocked_path_count": len(
                self.blocked_paths,
            ),
            "writable_path_count": len(
                self.writable_paths,
            ),
        }


=====================================================
# POLICY EVALUATION REQUEST
=====================================================


@dataclass(slots=True)
class SandboxPolicyRequest:
    command: str
    requested_domains: list[str]
    requested_paths: list[str]
    execution_id: str | None
    project_id: str | None
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "command": self.command,
            "requested_domains": (
                self.requested_domains
            ),
            "requested_paths": (
                self.requested_paths
            ),
            "execution_id": (
                self.execution_id
            ),
            "project_id": (
                self.project_id
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "command": self.command,
            "requested_domain_count": len(
                self.requested_domains,
            ),
            "requested_path_count": len(
                self.requested_paths,
            ),
        }


=====================================================
# POLICY EVALUATION RESULT
=====================================================


@dataclass(slots=True)
class SandboxPolicyResult:
    decision: PolicyDecision
    severity: PolicySeverity
    matched_rules: list[str]
    violations: list[str]
    evaluated_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "decision": (
                self.decision.value
            ),
            "severity": (
                self.severity.value
            ),
            "matched_rules": (
                self.matched_rules
            ),
            "violations": (
                self.violations
            ),
            "evaluated_at": (
                self.evaluated_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "decision": (
                self.decision.value
            ),
            "severity": (
                self.severity.value
            ),
            "matched_rule_count": len(
                self.matched_rules,
            ),
            "violation_count": len(
                self.violations,
            ),
        }


=====================================================
# SANDBOX POLICY ENGINE
=====================================================


@dataclass(slots=True)
class SandboxPolicy:
    command_rules: list[
        CommandPolicyRule
    ]

    network_rules: list[
        NetworkPolicyRule
    ]

    filesystem_rules: list[
        FilesystemPolicyRule
    ]

    async def evaluate(
        self,
        request: SandboxPolicyRequest,
    ) -> SandboxPolicyResult:
        logger.info(
            "sandbox_policy_evaluation_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        matched_rules: list[
            str
        ] = []

        violations: list[
            str
        ] = []

        highest_severity = (
            PolicySeverity.INFO
        )

        final_decision = (
            PolicyDecision.ALLOW
        )

        command_result = (
            self._evaluate_command(
                command=request.command,
            )
        )

        if command_result is not None:
            matched_rules.append(
                command_result.category,
            )

            violations.append(
                command_result.reason,
            )

            highest_severity = (
                command_result.severity
            )

            final_decision = (
                command_result.decision
            )

        network_violations = (
            self._evaluate_network(
                requested_domains=(
                    request.requested_domains
                ),
            )
        )

        matched_rules.extend(
            network_violations[
                "matched_rules"
            ],
        )

        violations.extend(
            network_violations[
                "violations"
            ],
        )

        filesystem_violations = (
            self._evaluate_filesystem(
                requested_paths=(
                    request.requested_paths
                ),
            )
        )

        matched_rules.extend(
            filesystem_violations[
                "matched_rules"
            ],
        )

        violations.extend(
            filesystem_violations[
                "violations"
            ],
        )

        if violations:
            final_decision = (
                PolicyDecision.DENY
            )

            if (
                highest_severity ==
                PolicySeverity.INFO
            ):
                highest_severity = (
                    PolicySeverity.HIGH
                )

        result = SandboxPolicyResult(
            decision=final_decision,
            severity=highest_severity,
            matched_rules=matched_rules,
            violations=violations,
            evaluated_at=datetime.now(
                UTC,
            ),
        )

        logger.info(
            "sandbox_policy_evaluation_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "policy_engine": (
                "sandbox_policy"
            ),
            "command_rule_count": len(
                self.command_rules,
            ),
            "network_rule_count": len(
                self.network_rules,
            ),
            "filesystem_rule_count": len(
                self.filesystem_rules,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _evaluate_command(
        self,
        command: str,
    ) -> CommandPolicyRule | None:
        normalized_command = (
            command.lower().strip()
        )

        for rule in (
            self.command_rules
        ):
            for pattern in (
                rule.patterns
            ):
                if (
                    pattern.lower() in
                    normalized_command
                ):
                    logger.warning(
                        "sandbox_command_policy_violation",
                        extra={
                            "command": command,
                            "rule": (
                                rule.snapshot()
                            ),
                        },
                    )

                    return rule

        return None

    def _evaluate_network(
        self,
        requested_domains: list[str],
    ) -> dict[str, list[str]]:
        matched_rules: list[
            str
        ] = []

        violations: list[
            str
        ] = []

        for domain in (
            requested_domains
        ):
            for rule in (
                self.network_rules
            ):
                if (
                    domain in
                    rule.blocked_domains
                ):
                    matched_rules.append(
                        rule.category,
                    )

                    violations.append(
                        (
                            f"blocked_domain:"
                            f"{domain}"
                        )
                    )

        return {
            "matched_rules": (
                matched_rules
            ),
            "violations": (
                violations
            ),
        }

    def _evaluate_filesystem(
        self,
        requested_paths: list[str],
    ) -> dict[str, list[str]]:
        matched_rules: list[
            str
        ] = []

        violations: list[
            str
        ] = []

        for path in (
            requested_paths
        ):
            for rule in (
                self.filesystem_rules
            ):
                for blocked_path in (
                    rule.blocked_paths
                ):
                    if path.startswith(
                        blocked_path,
                    ):
                        matched_rules.append(
                            rule.category,
                        )

                        violations.append(
                            (
                                f"blocked_path:"
                                f"{path}"
                            )
                        )

        return {
            "matched_rules": (
                matched_rules
            ),
            "violations": (
                violations
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_sandbox_policy(
) -> SandboxPolicy:
    command_rules = [
        CommandPolicyRule(
            category=(
                "destructive_operations"
            ),
            severity=(
                PolicySeverity.CRITICAL
            ),
            patterns=[
                "rm -rf",
                "mkfs",
                "wipefs",
                "forkbomb",
            ],
            decision=(
                PolicyDecision.DENY
            ),
            reason=(
                "dangerous_command_detected"
            ),
        ),
        CommandPolicyRule(
            category=(
                "privilege_escalation"
            ),
            severity=(
                PolicySeverity.CRITICAL
            ),
            patterns=[
                "sudo",
                "chmod 777",
                "setcap",
            ],
            decision=(
                PolicyDecision.DENY
            ),
            reason=(
                "privilege_escalation_detected"
            ),
        ),
    ]

    network_rules = [
        NetworkPolicyRule(
            category=(
                "network_restrictions"
            ),
            blocked_domains=[
                "169.254.169.254",
                "metadata.google.internal",
                "localhost",
            ],
            allowed_domains=[],
            allow_external_egress=False,
            reason=(
                "restricted_network_destination"
            ),
        ),
    ]

    filesystem_rules = [
        FilesystemPolicyRule(
            category=(
                "filesystem_restrictions"
            ),
            blocked_paths=[
                "/proc",
                "/sys",
                "/dev",
                "/etc/shadow",
            ],
            writable_paths=[
                "/tmp",
                "/workspace",
            ],
            read_only_root=True,
            reason=(
                "restricted_filesystem_access"
            ),
        ),
    ]

    return SandboxPolicy(
        command_rules=command_rules,
        network_rules=network_rules,
        filesystem_rules=filesystem_rules,
    )