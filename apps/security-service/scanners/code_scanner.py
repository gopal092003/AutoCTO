from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import json
import logging
import tempfile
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
from bandit.core import config as bandit_config
from bandit.core import manager as bandit_manager
from safety.scan import scan as safety_scan
from semgrep.commands.scan import scan as semgrep_scan

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class ScannerType(StrEnum):
    BANDIT = "bandit"

    SAFETY = "safety"

    SEMGREP = "semgrep"

    SECRET_SCAN = "secret_scan"


class FindingSeverity(StrEnum):
    CRITICAL = "critical"

    HIGH = "high"

    MEDIUM = "medium"

    LOW = "low"

    INFO = "info"


=====================================================
# FINDING MODEL
=====================================================


@dataclass(slots=True)
class SecurityFinding:
    scanner: ScannerType
    severity: FindingSeverity
    category: str
    title: str
    description: str
    file_path: str
    line_number: int | None
    rule_id: str | None
    created_at: datetime

    def serialize_finding(
        self,
    ) -> dict[str, Any]:
        return {
            "scanner": self.scanner.value,
            "severity": self.severity.value,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "file_path": self.file_path,
            "line_number": self.line_number,
            "rule_id": self.rule_id,
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "scanner": self.scanner.value,
            "severity": self.severity.value,
            "category": self.category,
            "file_path": self.file_path,
            "line_number": self.line_number,
        }


=====================================================
# SCAN REQUEST
=====================================================


@dataclass(slots=True)
class CodeScanRequest:
    repository_path: str
    enable_bandit: bool = True
    enable_safety: bool = True
    enable_semgrep: bool = True
    enable_secret_scan: bool = True
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "enable_bandit": (
                self.enable_bandit
            ),
            "enable_safety": (
                self.enable_safety
            ),
            "enable_semgrep": (
                self.enable_semgrep
            ),
            "enable_secret_scan": (
                self.enable_secret_scan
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
# SCAN RESULT
=====================================================


@dataclass(slots=True)
class CodeScanResult:
    repository_path: str
    findings: list[SecurityFinding]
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
# CODE SCANNER
=====================================================


@dataclass(slots=True)
class CodeScanner:
    secret_patterns: list[str]

    async def scan_repository(
        self,
        request: CodeScanRequest,
    ) -> CodeScanResult:
        logger.info(
            "repository_code_scan_started",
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
            SecurityFinding
        ] = []

        repository_path = Path(
            request.repository_path,
        )

        if request.enable_bandit:
            findings.extend(
                await self._run_bandit_scan(
                    repository_path=(
                        repository_path
                    ),
                ),
            )

        if request.enable_safety:
            findings.extend(
                await self._run_safety_scan(
                    repository_path=(
                        repository_path
                    ),
                ),
            )

        if request.enable_semgrep:
            findings.extend(
                await self._run_semgrep_scan(
                    repository_path=(
                        repository_path
                    ),
                ),
            )

        if request.enable_secret_scan:
            findings.extend(
                await self._run_secret_scan(
                    repository_path=(
                        repository_path
                    ),
                ),
            )

        scanned_files = (
            await self._count_files(
                repository_path=(
                    repository_path
                ),
            )
        )

        completed_at = datetime.now(
            UTC,
        )

        duration = (
            completed_at -
            started_at
        ).total_seconds()

        result = CodeScanResult(
            repository_path=(
                request.repository_path
            ),
            findings=findings,
            scanned_files=scanned_files,
            scan_duration_seconds=duration,
            completed_at=completed_at,
        )

        logger.info(
            "repository_code_scan_completed",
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
            "scanner": "code_scanner",
            "secret_pattern_count": len(
                self.secret_patterns,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _run_bandit_scan(
        self,
        repository_path: Path,
    ) -> list[SecurityFinding]:
        logger.info(
            "bandit_scan_started",
            extra={
                "repository_path": str(
                    repository_path,
                ),
            },
        )

        def _execute() -> list[
            SecurityFinding
        ]:
            findings: list[
                SecurityFinding
            ] = []

            configuration = (
                bandit_config.BanditConfig()
            )

            manager = (
                bandit_manager.BanditManager(
                    config=configuration,
                    agg_type="file",
                )
            )

            manager.discover_files(
                targets=[
                    str(
                        repository_path,
                    ),
                ],
                recursive=True,
            )

            manager.run_tests()

            for issue in manager.get_issue_list():
                findings.append(
                    SecurityFinding(
                        scanner=(
                            ScannerType.BANDIT
                        ),
                        severity=(
                            self._map_bandit_severity(
                                severity=(
                                    issue.severity
                                ),
                            )
                        ),
                        category="code_security",
                        title=issue.test,
                        description=(
                            issue.text
                        ),
                        file_path=(
                            issue.fname
                        ),
                        line_number=(
                            issue.lineno
                        ),
                        rule_id=(
                            issue.test_id
                        ),
                        created_at=(
                            datetime.now(
                                UTC,
                            )
                        ),
                    ),
                )

            return findings

        return await asyncio.to_thread(
            _execute,
        )

    async def _run_safety_scan(
        self,
        repository_path: Path,
    ) -> list[SecurityFinding]:
        logger.info(
            "safety_scan_started",
            extra={
                "repository_path": str(
                    repository_path,
                ),
            },
        )

        requirements_file = (
            repository_path /
            "requirements.txt"
        )

        if not requirements_file.exists():
            return []

        def _execute() -> list[
            SecurityFinding
        ]:
            findings: list[
                SecurityFinding
            ] = []

            vulnerabilities = (
                safety_scan(
                    files=[
                        str(
                            requirements_file,
                        ),
                    ],
                )
            )

            for vulnerability in (
                vulnerabilities
            ):
                findings.append(
                    SecurityFinding(
                        scanner=(
                            ScannerType.SAFETY
                        ),
                        severity=(
                            FindingSeverity.HIGH
                        ),
                        category=(
                            "dependency_vulnerability"
                        ),
                        title=(
                            vulnerability.package_name
                        ),
                        description=(
                            vulnerability.advisory
                        ),
                        file_path=str(
                            requirements_file,
                        ),
                        line_number=None,
                        rule_id=str(
                            vulnerability.vulnerability_id,
                        ),
                        created_at=(
                            datetime.now(
                                UTC,
                            )
                        ),
                    ),
                )

            return findings

        return await asyncio.to_thread(
            _execute,
        )

    async def _run_semgrep_scan(
        self,
        repository_path: Path,
    ) -> list[SecurityFinding]:
        logger.info(
            "semgrep_scan_started",
            extra={
                "repository_path": str(
                    repository_path,
                ),
            },
        )

        with tempfile.NamedTemporaryFile(
            suffix=".json",
            delete=False,
        ) as temporary_file:
            output_file = Path(
                temporary_file.name,
            )

        async def _cleanup() -> None:
            if output_file.exists():
                await asyncio.to_thread(
                    output_file.unlink,
                )

        try:
            await asyncio.to_thread(
                semgrep_scan,
                [
                    "--config=auto",
                    "--json",
                    f"--output={output_file}",
                    str(repository_path),
                ],
            )

            if not output_file.exists():
                return []

            async with aiofiles.open(
                output_file,
                mode="r",
            ) as file_handle:
                content = (
                    await file_handle.read()
                )

            payload = json.loads(
                content,
            )

            findings: list[
                SecurityFinding
            ] = []

            for result in payload.get(
                "results",
                [],
            ):
                findings.append(
                    SecurityFinding(
                        scanner=(
                            ScannerType.SEMGREP
                        ),
                        severity=(
                            self._map_semgrep_severity(
                                severity=result.get(
                                    "extra",
                                    {},
                                ).get(
                                    "severity",
                                    "INFO",
                                ),
                            )
                        ),
                        category=(
                            "static_analysis"
                        ),
                        title=result.get(
                            "check_id",
                            "unknown",
                        ),
                        description=result.get(
                            "extra",
                            {},
                        ).get(
                            "message",
                            "",
                        ),
                        file_path=result.get(
                            "path",
                            "",
                        ),
                        line_number=result.get(
                            "start",
                            {},
                        ).get(
                            "line",
                        ),
                        rule_id=result.get(
                            "check_id",
                        ),
                        created_at=(
                            datetime.now(
                                UTC,
                            )
                        ),
                    ),
                )

            return findings

        finally:
            await _cleanup()

    async def _run_secret_scan(
        self,
        repository_path: Path,
    ) -> list[SecurityFinding]:
        logger.info(
            "secret_scan_started",
            extra={
                "repository_path": str(
                    repository_path,
                ),
            },
        )

        findings: list[
            SecurityFinding
        ] = []

        for file_path in (
            repository_path.rglob("*")
        ):
            if not file_path.is_file():
                continue

            try:
                async with aiofiles.open(
                    file_path,
                    mode="r",
                    encoding="utf-8",
                    errors="ignore",
                ) as file_handle:
                    content = (
                        await file_handle.read()
                    )

                for pattern in (
                    self.secret_patterns
                ):
                    if pattern in content:
                        findings.append(
                            SecurityFinding(
                                scanner=(
                                    ScannerType.SECRET_SCAN
                                ),
                                severity=(
                                    FindingSeverity.CRITICAL
                                ),
                                category=(
                                    "secret_detection"
                                ),
                                title=(
                                    "Potential secret detected"
                                ),
                                description=(
                                    f"Matched pattern: {pattern}"
                                ),
                                file_path=str(
                                    file_path,
                                ),
                                line_number=None,
                                rule_id=pattern,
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

    async def _count_files(
        self,
        repository_path: Path,
    ) -> int:
        def _execute() -> int:
            return sum(
                1
                for file_path in (
                    repository_path.rglob(
                        "*",
                    )
                )
                if file_path.is_file()
            )

        return await asyncio.to_thread(
            _execute,
        )

    def _map_bandit_severity(
        self,
        severity: str,
    ) -> FindingSeverity:
        severity_mapping = {
            "HIGH": (
                FindingSeverity.HIGH
            ),
            "MEDIUM": (
                FindingSeverity.MEDIUM
            ),
            "LOW": (
                FindingSeverity.LOW
            ),
        }

        return severity_mapping.get(
            severity.upper(),
            FindingSeverity.INFO,
        )

    def _map_semgrep_severity(
        self,
        severity: str,
    ) -> FindingSeverity:
        severity_mapping = {
            "ERROR": (
                FindingSeverity.HIGH
            ),
            "WARNING": (
                FindingSeverity.MEDIUM
            ),
            "INFO": (
                FindingSeverity.INFO
            ),
        }

        return severity_mapping.get(
            severity.upper(),
            FindingSeverity.INFO,
        )


=====================================================
# FACTORY
=====================================================


def create_code_scanner(
) -> CodeScanner:
    return CodeScanner(
        secret_patterns=[
            "AKIA",
            "PRIVATE KEY",
            "ghp_",
            "mongodb+srv://",
            "postgres://",
            "redis://",
        ],
    )