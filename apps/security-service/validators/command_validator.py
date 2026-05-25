from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import re
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import yaml

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class ValidationSeverity(StrEnum):
    CRITICAL = "critical"

    HIGH = "high"

    MEDIUM = "medium"

    LOW = "low"

    INFO = "info"


class ValidationDecision(StrEnum):
    ALLOW = "allow"

    BLOCK = "block"

    REVIEW = "review"


=====================================================
# BLOCKED COMMAND RULE
=====================================================


@dataclass(slots=True)
class BlockedCommandRule:
    category: str
    severity: ValidationSeverity
    commands: list[str]
    reason: str

    def serialize_rule(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "severity": (
                self.severity.value
            ),
            "commands": self.commands,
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
            "command_count": len(
                self.commands,
            ),
        }


=====================================================
# VALIDATION REQUEST
=====================================================


@dataclass(slots=True)
class CommandValidationRequest:
    command: str
    execution_id: str | None = None
    project_id: str | None = None
    agent_id: str | None = None
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "command": self.command,
            "execution_id": (
                self.execution_id
            ),
            "project_id": (
                self.project_id
            ),
            "agent_id": (
                self.agent_id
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
            "execution_id": (
                self.execution_id
            ),
            "project_id": (
                self.project_id
            ),
        }


=====================================================
# VALIDATION RESULT
=====================================================


@dataclass(slots=True)
class CommandValidationResult:
    decision: ValidationDecision
    severity: ValidationSeverity
    matched_rule: str | None
    reason: str
    command: str
    validated_at: datetime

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
            "matched_rule": (
                self.matched_rule
            ),
            "reason": self.reason,
            "command": self.command,
            "validated_at": (
                self.validated_at.isoformat()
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
            "matched_rule": (
                self.matched_rule
            ),
        }


=====================================================
# COMMAND VALIDATOR
=====================================================


@dataclass(slots=True)
class CommandValidator:
    rules: list[
        BlockedCommandRule
    ]

    allowlist: list[str]

    async def validate_command(
        self,
        request: CommandValidationRequest,
    ) -> CommandValidationResult:
        logger.info(
            "command_validation_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        normalized_command = (
            self._normalize_command(
                request.command,
            )
        )

        if self._is_allowlisted(
            normalized_command,
        ):
            result = (
                CommandValidationResult(
                    decision=(
                        ValidationDecision.ALLOW
                    ),
                    severity=(
                        ValidationSeverity.INFO
                    ),
                    matched_rule=None,
                    reason=(
                        "command_allowlisted"
                    ),
                    command=(
                        normalized_command
                    ),
                    validated_at=(
                        datetime.now(
                            UTC,
                        )
                    ),
                )
            )

            logger.info(
                "command_validation_allowlisted",
                extra={
                    "result": (
                        result.snapshot()
                    ),
                },
            )

            return result

        for rule in self.rules:
            for blocked_command in (
                rule.commands
            ):
                if (
                    self._matches_pattern(
                        normalized_command,
                        blocked_command,
                    )
                ):
                    result = (
                        CommandValidationResult(
                            decision=(
                                ValidationDecision.BLOCK
                            ),
                            severity=(
                                rule.severity
                            ),
                            matched_rule=(
                                rule.category
                            ),
                            reason=(
                                rule.reason
                            ),
                            command=(
                                normalized_command
                            ),
                            validated_at=(
                                datetime.now(
                                    UTC,
                                )
                            ),
                        )
                    )

                    logger.warning(
                        "blocked_command_detected",
                        extra={
                            "result": (
                                result.snapshot()
                            ),
                        },
                    )

                    return result

        result = (
            CommandValidationResult(
                decision=(
                    ValidationDecision.ALLOW
                ),
                severity=(
                    ValidationSeverity.INFO
                ),
                matched_rule=None,
                reason="command_allowed",
                command=normalized_command,
                validated_at=datetime.now(
                    UTC,
                ),
            )
        )

        logger.info(
            "command_validation_completed",
            extra={
                "result": (
                    result.snapshot()
                ),
            },
        )

        return result

    async def load_rules_from_yaml(
        self,
        file_path: str,
    ) -> None:
        logger.info(
            "loading_command_rules",
            extra={
                "file_path": file_path,
            },
        )

        path = Path(
            file_path,
        )

        async def _read() -> str:
            return await asyncio.to_thread(
                path.read_text,
                encoding="utf-8",
            )

        content = await _read()

        payload = yaml.safe_load(
            content,
        )

        blocked_commands = (
            payload.get(
                "blocked_commands",
                {},
            )
        )

        loaded_rules: list[
            BlockedCommandRule
        ] = []

        for (
            category,
            configuration,
        ) in blocked_commands.items():
            severity = (
                ValidationSeverity(
                    configuration.get(
                        "severity",
                        "medium",
                    ),
                )
            )

            commands = (
                configuration.get(
                    "commands",
                    [],
                )
            )

            reason = (
                configuration.get(
                    "reason",
                    "",
                )
            )

            loaded_rules.append(
                BlockedCommandRule(
                    category=category,
                    severity=severity,
                    commands=commands,
                    reason=reason,
                ),
            )

        self.rules = loaded_rules

        self.allowlist = (
            payload.get(
                "allowlist_overrides",
                {},
            ).get(
                "commands",
                [],
            )
        )

        logger.info(
            "command_rules_loaded",
            extra={
                "rule_count": len(
                    self.rules,
                ),
                "allowlist_count": len(
                    self.allowlist,
                ),
            },
        )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "validator": (
                "command_validator"
            ),
            "rule_count": len(
                self.rules,
            ),
            "allowlist_count": len(
                self.allowlist,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _normalize_command(
        self,
        command: str,
    ) -> str:
        normalized = command.strip()

        normalized = re.sub(
            r"\s+",
            " ",
            normalized,
        )

        return normalized.lower()

    def _is_allowlisted(
        self,
        command: str,
    ) -> bool:
        for allowlisted_command in (
            self.allowlist
        ):
            if command.startswith(
                allowlisted_command.lower(),
            ):
                return True

        return False

    def _matches_pattern(
        self,
        command: str,
        blocked_command: str,
    ) -> bool:
        escaped_pattern = re.escape(
            blocked_command.lower(),
        )

        pattern = escaped_pattern.replace(
            r"\*",
            ".*",
        )

        return (
            re.search(
                pattern,
                command,
            )
            is not None
        )


=====================================================
# FACTORY
=====================================================


def create_command_validator(
) -> CommandValidator:
    default_rules = [
        BlockedCommandRule(
            category=(
                "destructive_operations"
            ),
            severity=(
                ValidationSeverity.CRITICAL
            ),
            commands=[
                "rm -rf /",
                "mkfs",
                "wipefs",
                "forkbomb",
            ],
            reason=(
                "dangerous_destructive_operation"
            ),
        ),
        BlockedCommandRule(
            category=(
                "privilege_escalation"
            ),
            severity=(
                ValidationSeverity.CRITICAL
            ),
            commands=[
                "sudo",
                "chmod 777",
                "setcap",
            ],
            reason=(
                "privilege_escalation_attempt"
            ),
        ),
    ]

    return CommandValidator(
        rules=default_rules,
        allowlist=[
            "git status",
            "pytest",
            "ruff",
            "mypy",
            "python",
        ],
    )