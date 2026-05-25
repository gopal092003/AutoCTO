from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import json
import logging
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


class DependencySeverity(StrEnum):
    CRITICAL = "critical"

    HIGH = "high"

    MEDIUM = "medium"

    LOW = "low"

    INFO = "info"


class PackageManager(StrEnum):
    PIP = "pip"

    POETRY = "poetry"

    NPM = "npm"

    PNPM = "pnpm"

    YARN = "yarn"

    UNKNOWN = "unknown"


=====================================================
# VULNERABILITY MODEL
=====================================================


@dataclass(slots=True)
class DependencyVulnerability:
    package_name: str
    installed_version: str
    vulnerable_versions: str
    severity: DependencySeverity
    advisory_id: str
    description: str
    fixed_versions: list[str]
    references: list[str]
    created_at: datetime

    def serialize_vulnerability(
        self,
    ) -> dict[str, Any]:
        return {
            "package_name": (
                self.package_name
            ),
            "installed_version": (
                self.installed_version
            ),
            "vulnerable_versions": (
                self.vulnerable_versions
            ),
            "severity": (
                self.severity.value
            ),
            "advisory_id": (
                self.advisory_id
            ),
            "description": (
                self.description
            ),
            "fixed_versions": (
                self.fixed_versions
            ),
            "references": (
                self.references
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "package_name": (
                self.package_name
            ),
            "installed_version": (
                self.installed_version
            ),
            "severity": (
                self.severity.value
            ),
            "advisory_id": (
                self.advisory_id
            ),
        }


=====================================================
# AUDIT REQUEST
=====================================================


@dataclass(slots=True)
class DependencyAuditRequest:
    repository_path: str
    include_dev_dependencies: bool = True
    fail_on_critical: bool = False
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "include_dev_dependencies": (
                self.include_dev_dependencies
            ),
            "fail_on_critical": (
                self.fail_on_critical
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
# AUDIT RESULT
=====================================================


@dataclass(slots=True)
class DependencyAuditResult:
    repository_path: str
    package_manager: PackageManager
    scanned_dependencies: int
    vulnerabilities: list[
        DependencyVulnerability
    ]
    completed_at: datetime
    duration_seconds: float

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "package_manager": (
                self.package_manager.value
            ),
            "scanned_dependencies": (
                self.scanned_dependencies
            ),
            "vulnerability_count": len(
                self.vulnerabilities,
            ),
            "vulnerabilities": [
                vulnerability.serialize_vulnerability()
                for vulnerability in self.vulnerabilities
            ],
            "completed_at": (
                self.completed_at.isoformat()
            ),
            "duration_seconds": (
                self.duration_seconds
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "repository_path": (
                self.repository_path
            ),
            "package_manager": (
                self.package_manager.value
            ),
            "scanned_dependencies": (
                self.scanned_dependencies
            ),
            "vulnerability_count": len(
                self.vulnerabilities,
            ),
        }


=====================================================
# DEPENDENCY AUDITOR
=====================================================


@dataclass(slots=True)
class DependencyAuditor:
    vulnerability_database: dict[
        str,
        dict[str, Any]
    ]

    async def audit_repository(
        self,
        request: DependencyAuditRequest,
    ) -> DependencyAuditResult:
        logger.info(
            "dependency_audit_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        started_at = datetime.now(
            UTC,
        )

        repository_path = Path(
            request.repository_path,
        )

        package_manager = (
            await self._detect_package_manager(
                repository_path=(
                    repository_path
                ),
            )
        )

        dependencies = (
            await self._load_dependencies(
                repository_path=(
                    repository_path
                ),
                package_manager=(
                    package_manager
                ),
            )
        )

        vulnerabilities: list[
            DependencyVulnerability
        ] = []

        for dependency in dependencies:
            dependency_findings = (
                await self._audit_dependency(
                    dependency=dependency,
                )
            )

            vulnerabilities.extend(
                dependency_findings,
            )

        completed_at = datetime.now(
            UTC,
        )

        duration = (
            completed_at -
            started_at
        ).total_seconds()

        result = DependencyAuditResult(
            repository_path=(
                request.repository_path
            ),
            package_manager=(
                package_manager
            ),
            scanned_dependencies=len(
                dependencies,
            ),
            vulnerabilities=(
                vulnerabilities
            ),
            completed_at=completed_at,
            duration_seconds=duration,
        )

        logger.info(
            "dependency_audit_completed",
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
            "auditor": (
                "dependency_auditor"
            ),
            "known_vulnerabilities": len(
                self.vulnerability_database,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _detect_package_manager(
        self,
        repository_path: Path,
    ) -> PackageManager:
        if (
            repository_path /
            "pyproject.toml"
        ).exists():
            return PackageManager.POETRY

        if (
            repository_path /
            "requirements.txt"
        ).exists():
            return PackageManager.PIP

        if (
            repository_path /
            "pnpm-lock.yaml"
        ).exists():
            return PackageManager.PNPM

        if (
            repository_path /
            "yarn.lock"
        ).exists():
            return PackageManager.YARN

        if (
            repository_path /
            "package.json"
        ).exists():
            return PackageManager.NPM

        return PackageManager.UNKNOWN

    async def _load_dependencies(
        self,
        repository_path: Path,
        package_manager: PackageManager,
    ) -> list[dict[str, str]]:
        if package_manager in (
            PackageManager.PIP,
            PackageManager.POETRY,
        ):
            return (
                await self._load_python_dependencies(
                    repository_path=(
                        repository_path
                    ),
                )
            )

        if package_manager in (
            PackageManager.NPM,
            PackageManager.PNPM,
            PackageManager.YARN,
        ):
            return (
                await self._load_node_dependencies(
                    repository_path=(
                        repository_path
                    ),
                )
            )

        return []

    async def _load_python_dependencies(
        self,
        repository_path: Path,
    ) -> list[dict[str, str]]:
        dependencies: list[
            dict[str, str]
        ] = []

        requirements_file = (
            repository_path /
            "requirements.txt"
        )

        if requirements_file.exists():
            async with aiofiles.open(
                requirements_file,
                mode="r",
            ) as file_handle:
                lines = (
                    await file_handle.readlines()
                )

            for line in lines:
                cleaned = line.strip()

                if (
                    not cleaned or
                    cleaned.startswith("#")
                ):
                    continue

                if "==" in cleaned:
                    (
                        package_name,
                        version,
                    ) = cleaned.split(
                        "==",
                        maxsplit=1,
                    )

                    dependencies.append(
                        {
                            "name": (
                                package_name
                            ),
                            "version": (
                                version
                            ),
                        },
                    )

        return dependencies

    async def _load_node_dependencies(
        self,
        repository_path: Path,
    ) -> list[dict[str, str]]:
        dependencies: list[
            dict[str, str]
        ] = []

        package_file = (
            repository_path /
            "package.json"
        )

        if not package_file.exists():
            return dependencies

        async with aiofiles.open(
            package_file,
            mode="r",
        ) as file_handle:
            content = (
                await file_handle.read()
            )

        payload = json.loads(
            content,
        )

        package_dependencies = (
            payload.get(
                "dependencies",
                {},
            )
        )

        for (
            package_name,
            version,
        ) in package_dependencies.items():
            dependencies.append(
                {
                    "name": package_name,
                    "version": version,
                },
            )

        return dependencies

    async def _audit_dependency(
        self,
        dependency: dict[str, str],
    ) -> list[
        DependencyVulnerability
    ]:
        findings: list[
            DependencyVulnerability
        ] = []

        package_name = dependency.get(
            "name",
            "",
        )

        installed_version = (
            dependency.get(
                "version",
                "",
            )
        )

        vulnerability = (
            self.vulnerability_database.get(
                package_name,
            )
        )

        if vulnerability is None:
            return findings

        findings.append(
            DependencyVulnerability(
                package_name=package_name,
                installed_version=(
                    installed_version
                ),
                vulnerable_versions=(
                    vulnerability.get(
                        "vulnerable_versions",
                        "",
                    )
                ),
                severity=(
                    DependencySeverity(
                        vulnerability.get(
                            "severity",
                            "medium",
                        ),
                    )
                ),
                advisory_id=(
                    vulnerability.get(
                        "advisory_id",
                        "unknown",
                    )
                ),
                description=(
                    vulnerability.get(
                        "description",
                        "",
                    )
                ),
                fixed_versions=(
                    vulnerability.get(
                        "fixed_versions",
                        [],
                    )
                ),
                references=(
                    vulnerability.get(
                        "references",
                        [],
                    )
                ),
                created_at=datetime.now(
                    UTC,
                ),
            ),
        )

        return findings


=====================================================
# FACTORY
=====================================================


def create_dependency_auditor(
) -> DependencyAuditor:
    return DependencyAuditor(
        vulnerability_database={
            "requests": {
                "severity": "medium",
                "advisory_id": (
                    "AUTOCTO-2026-0001"
                ),
                "vulnerable_versions": (
                    "<2.32.0"
                ),
                "description": (
                    "Potential certificate "
                    "verification bypass."
                ),
                "fixed_versions": [
                    "2.32.0",
                ],
                "references": [
                    (
                        "https://github.com/"
                        "psf/requests"
                    ),
                ],
            },
            "pyyaml": {
                "severity": "high",
                "advisory_id": (
                    "AUTOCTO-2026-0002"
                ),
                "vulnerable_versions": (
                    "<6.0.1"
                ),
                "description": (
                    "Unsafe YAML deserialization "
                    "may lead to code execution."
                ),
                "fixed_versions": [
                    "6.0.1",
                ],
                "references": [
                    (
                        "https://pyyaml.org/"
                    ),
                ],
            },
            "lodash": {
                "severity": "high",
                "advisory_id": (
                    "AUTOCTO-2026-0003"
                ),
                "vulnerable_versions": (
                    "<4.17.21"
                ),
                "description": (
                    "Prototype pollution "
                    "vulnerability detected."
                ),
                "fixed_versions": [
                    "4.17.21",
                ],
                "references": [
                    (
                        "https://github.com/"
                        "lodash/lodash"
                    ),
                ],
            },
        },
    )