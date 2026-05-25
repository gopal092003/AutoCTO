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

import aiofiles

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class SecretSeverity(StrEnum):
    CRITICAL = "critical"

    HIGH = "high"

    MEDIUM = "medium"

    LOW = "low"


class SecretType(StrEnum):
    AWS_ACCESS_KEY = "aws_access_key"

    AWS_SECRET_KEY = "aws_secret_key"

    GITHUB_TOKEN = "github_token"

    GOOGLE_API_KEY = "google_api_key"

    OPENAI_API_KEY = "openai_api_key"

    ANTHROPIC_API_KEY = "anthropic_api_key"

    DATABASE_URL = "database_url"

    PRIVATE_KEY = "private_key"

    JWT_SECRET = "jwt_secret"

    GENERIC_SECRET = "generic_secret"


=====================================================
# SECRET FINDING
=====================================================


@dataclass(slots=True)
class SecretFinding:
    secret_type: SecretType
    severity: SecretSeverity
    file_path: str
    line_number: int
    matched_pattern: str
    masked_value: str
    created_at: datetime

    def serialize_finding(
        self,
    ) -> dict[str, Any]:
        return {
            "secret_type": (
                self.secret_type.value
            ),
            "severity": (
                self.severity.value
            ),
            "file_path": self.file_path,
            "line_number": (
                self.line_number
            ),
            "matched_pattern": (
                self.matched_pattern
            ),
            "masked_value": (
                self.masked_value
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "secret_type": (
                self.secret_type.value
            ),
            "severity": (
                self.severity.value
            ),
            "file_path": self.file_path,
            "line_number": (
                self.line_number
            ),
        }


=====================================================
# SECRET SCAN REQUEST
=====================================================


@dataclass(slots=True)
class SecretScanRequest:
    repository_path: str
    recursive: bool = True
    include_hidden_files: bool = False
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "recursive": self.recursive,
            "include_hidden_files": (
                self.include_hidden_files
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return self.serialize_request()


=====================================================
# SECRET SCAN RESULT
=====================================================


@dataclass(slots=True)
class SecretScanResult:
    repository_path: str
    findings: list[SecretFinding]
    scanned_files: int
    scan_duration_seconds: float
    completed_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "findings": [
                finding.serialize_finding()
                for finding in self.findings
            ],
            "finding_count": len(
                self.findings,
            ),
            "scanned_files": (
                self.scanned_files
            ),
            "scan_duration_seconds": (
                self.scan_duration_seconds
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "finding_count": len(
                self.findings,
            ),
            "scanned_files": (
                self.scanned_files
            ),
            "scan_duration_seconds": (
                self.scan_duration_seconds
            ),
        }


=====================================================
# SECRET DETECTOR
=====================================================


@dataclass(slots=True)
class SecretDetector:
    patterns: dict[
        SecretType,
        str
    ]

    ignored_directories: list[str]

    async def scan_repository(
        self,
        request: SecretScanRequest,
    ) -> SecretScanResult:
        logger.info(
            "secret_repository_scan_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        started_at = datetime.now(
            UTC,
        )

        findings: list[
            SecretFinding
        ] = []

        repository_path = Path(
            request.repository_path,
        )

        scanned_files = 0

        for file_path in (
            repository_path.rglob("*")
        ):
            if not file_path.is_file():
                continue

            if (
                self._should_ignore_file(
                    file_path=file_path,
                    include_hidden_files=(
                        request.include_hidden_files
                    ),
                )
            ):
                continue

            scanned_files += 1

            findings.extend(
                await self._scan_file(
                    file_path=file_path,
                ),
            )

        completed_at = datetime.now(
            UTC,
        )

        duration = (
            completed_at -
            started_at
        ).total_seconds()

        result = SecretScanResult(
            repository_path=(
                request.repository_path
            ),
            findings=findings,
            scanned_files=scanned_files,
            scan_duration_seconds=duration,
            completed_at=completed_at,
        )

        logger.info(
            "secret_repository_scan_completed",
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
            "detector": "secret_detector",
            "pattern_count": len(
                self.patterns,
            ),
            "ignored_directories": (
                self.ignored_directories
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _scan_file(
        self,
        file_path: Path,
    ) -> list[SecretFinding]:
        findings: list[
            SecretFinding
        ] = []

        try:
            async with aiofiles.open(
                file_path,
                mode="r",
                encoding="utf-8",
                errors="ignore",
            ) as file_handle:
                lines = (
                    await file_handle.readlines()
                )

            for (
                line_number,
                line,
            ) in enumerate(
                lines,
                start=1,
            ):
                for (
                    secret_type,
                    pattern,
                ) in self.patterns.items():
                    matches = re.finditer(
                        pattern,
                        line,
                        re.IGNORECASE,
                    )

                    for match in matches:
                        matched_value = (
                            match.group(0)
                        )

                        findings.append(
                            SecretFinding(
                                secret_type=(
                                    secret_type
                                ),
                                severity=(
                                    self._resolve_severity(
                                        secret_type=(
                                            secret_type
                                        ),
                                    )
                                ),
                                file_path=str(
                                    file_path,
                                ),
                                line_number=(
                                    line_number
                                ),
                                matched_pattern=(
                                    pattern
                                ),
                                masked_value=(
                                    self._mask_secret(
                                        value=(
                                            matched_value
                                        ),
                                    )
                                ),
                                created_at=(
                                    datetime.now(
                                        UTC,
                                    )
                                ),
                            ),
                        )

        except Exception:
            logger.exception(
                "secret_scan_file_failed",
                extra={
                    "file_path": str(
                        file_path,
                    ),
                },
            )

        return findings

    def _should_ignore_file(
        self,
        file_path: Path,
        include_hidden_files: bool,
    ) -> bool:
        path_parts = file_path.parts

        for ignored_directory in (
            self.ignored_directories
        ):
            if ignored_directory in path_parts:
                return True

        if not include_hidden_files:
            for part in path_parts:
                if part.startswith("."):
                    return True

        return False

    def _resolve_severity(
        self,
        secret_type: SecretType,
    ) -> SecretSeverity:
        severity_mapping = {
            SecretType.PRIVATE_KEY: (
                SecretSeverity.CRITICAL
            ),
            SecretType.AWS_SECRET_KEY: (
                SecretSeverity.CRITICAL
            ),
            SecretType.OPENAI_API_KEY: (
                SecretSeverity.HIGH
            ),
            SecretType.ANTHROPIC_API_KEY: (
                SecretSeverity.HIGH
            ),
            SecretType.GITHUB_TOKEN: (
                SecretSeverity.HIGH
            ),
            SecretType.DATABASE_URL: (
                SecretSeverity.HIGH
            ),
        }

        return severity_mapping.get(
            secret_type,
            SecretSeverity.MEDIUM,
        )

    def _mask_secret(
        self,
        value: str,
    ) -> str:
        if len(value) <= 8:
            return "********"

        visible_prefix = value[:4]

        visible_suffix = value[-4:]

        return (
            f"{visible_prefix}"
            f"********"
            f"{visible_suffix}"
        )


=====================================================
# FACTORY
=====================================================


def create_secret_detector(
) -> SecretDetector:
    return SecretDetector(
        patterns={
            SecretType.AWS_ACCESS_KEY: (
                r"AKIA[0-9A-Z]{16}"
            ),
            SecretType.GITHUB_TOKEN: (
                r"ghp_[A-Za-z0-9]{36,}"
            ),
            SecretType.GOOGLE_API_KEY: (
                r"AIza[0-9A-Za-z\-_]{35}"
            ),
            SecretType.OPENAI_API_KEY: (
                r"sk-[A-Za-z0-9]{20,}"
            ),
            SecretType.ANTHROPIC_API_KEY: (
                r"sk-ant-[A-Za-z0-9\-_]{20,}"
            ),
            SecretType.PRIVATE_KEY: (
                r"-----BEGIN PRIVATE KEY-----"
            ),
            SecretType.DATABASE_URL: (
                r"(postgres|mysql|mongodb)"
                r":\/\/[^:\s]+:[^@\s]+@"
            ),
            SecretType.JWT_SECRET: (
                r"jwt[_-]?secret\s*=\s*['\"]"
                r".+['\"]"
            ),
            SecretType.GENERIC_SECRET: (
                r"(secret|password|token)"
                r"\s*=\s*['\"]"
                r".+['\"]"
            ),
        },
        ignored_directories=[
            ".git",
            ".venv",
            "node_modules",
            "__pycache__",
            "dist",
            "build",
        ],
    )