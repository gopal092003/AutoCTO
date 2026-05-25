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
import yaml

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class DeploymentSeverity(StrEnum):
    CRITICAL = "critical"

    HIGH = "high"

    MEDIUM = "medium"

    LOW = "low"

    INFO = "info"


class DeploymentDecision(StrEnum):
    ALLOW = "allow"

    BLOCK = "block"

    REVIEW = "review"

    QUARANTINE = "quarantine"


=====================================================
# DEPLOYMENT FINDING
=====================================================


@dataclass(slots=True)
class DeploymentFinding:
    category: str
    severity: DeploymentSeverity
    title: str
    description: str
    resource: str
    created_at: datetime

    def serialize_finding(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "severity": (
                self.severity.value
            ),
            "title": self.title,
            "description": (
                self.description
            ),
            "resource": self.resource,
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "category": self.category,
            "severity": (
                self.severity.value
            ),
            "resource": self.resource,
        }


=====================================================
# DEPLOYMENT REQUEST
=====================================================


@dataclass(slots=True)
class DeploymentValidationRequest:
    deployment_path: str
    environment: str
    repository_trusted: bool = False
    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_path": (
                self.deployment_path
            ),
            "environment": (
                self.environment
            ),
            "repository_trusted": (
                self.repository_trusted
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
# VALIDATION RESULT
=====================================================


@dataclass(slots=True)
class DeploymentValidationResult:
    decision: DeploymentDecision
    findings: list[
        DeploymentFinding
    ]
    validated_resources: int
    validated_at: datetime

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "decision": (
                self.decision.value
            ),
            "findings": [
                finding.serialize_finding()
                for finding in self.findings
            ],
            "finding_count": len(
                self.findings,
            ),
            "validated_resources": (
                self.validated_resources
            ),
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
            "finding_count": len(
                self.findings,
            ),
            "validated_resources": (
                self.validated_resources
            ),
        }


=====================================================
# DEPLOYMENT VALIDATOR
=====================================================


@dataclass(slots=True)
class DeploymentValidator:
    blocked_images: list[str]

    privileged_capabilities: (
        list[str]
    )

    async def validate_deployment(
        self,
        request: DeploymentValidationRequest,
    ) -> DeploymentValidationResult:
        logger.info(
            "deployment_validation_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        deployment_path = Path(
            request.deployment_path,
        )

        findings: list[
            DeploymentFinding
        ] = []

        validated_resources = 0

        manifest_files = (
            await self._discover_manifests(
                deployment_path=(
                    deployment_path
                ),
            )
        )

        for manifest_file in (
            manifest_files
        ):
            manifest_findings = (
                await self._validate_manifest(
                    manifest_file=(
                        manifest_file
                    ),
                    environment=(
                        request.environment
                    ),
                )
            )

            findings.extend(
                manifest_findings,
            )

            validated_resources += 1

        decision = (
            self._resolve_decision(
                findings=findings,
            )
        )

        result = (
            DeploymentValidationResult(
                decision=decision,
                findings=findings,
                validated_resources=(
                    validated_resources
                ),
                validated_at=datetime.now(
                    UTC,
                ),
            )
        )

        logger.info(
            "deployment_validation_completed",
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
            "validator": (
                "deployment_validator"
            ),
            "blocked_image_count": len(
                self.blocked_images,
            ),
            "privileged_capability_count": len(
                self.privileged_capabilities,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _discover_manifests(
        self,
        deployment_path: Path,
    ) -> list[Path]:
        manifests: list[Path] = []

        for extension in [
            "*.yaml",
            "*.yml",
            "*.json",
        ]:
            discovered = list(
                deployment_path.rglob(
                    extension,
                ),
            )

            manifests.extend(
                discovered,
            )

        return manifests

    async def _validate_manifest(
        self,
        manifest_file: Path,
        environment: str,
    ) -> list[DeploymentFinding]:
        logger.info(
            "deployment_manifest_validation_started",
            extra={
                "manifest_file": str(
                    manifest_file,
                ),
            },
        )

        findings: list[
            DeploymentFinding
        ] = []

        payload = (
            await self._load_manifest(
                manifest_file=(
                    manifest_file
                ),
            )
        )

        container_image = (
            self._extract_image(
                payload=payload,
            )
        )

        if (
            container_image in
            self.blocked_images
        ):
            findings.append(
                DeploymentFinding(
                    category=(
                        "blocked_image"
                    ),
                    severity=(
                        DeploymentSeverity.CRITICAL
                    ),
                    title=(
                        "Blocked container image"
                    ),
                    description=(
                        "Deployment references "
                        "a prohibited base image."
                    ),
                    resource=str(
                        manifest_file,
                    ),
                    created_at=datetime.now(
                        UTC,
                    ),
                ),
            )

        privileged = (
            self._extract_privileged(
                payload=payload,
            )
        )

        if privileged:
            findings.append(
                DeploymentFinding(
                    category=(
                        "privileged_container"
                    ),
                    severity=(
                        DeploymentSeverity.CRITICAL
                    ),
                    title=(
                        "Privileged container detected"
                    ),
                    description=(
                        "Privileged containers "
                        "are prohibited."
                    ),
                    resource=str(
                        manifest_file,
                    ),
                    created_at=datetime.now(
                        UTC,
                    ),
                ),
            )

        capabilities = (
            self._extract_capabilities(
                payload=payload,
            )
        )

        for capability in capabilities:
            if (
                capability in
                self.privileged_capabilities
            ):
                findings.append(
                    DeploymentFinding(
                        category=(
                            "privileged_capability"
                        ),
                        severity=(
                            DeploymentSeverity.HIGH
                        ),
                        title=(
                            "Privileged capability detected"
                        ),
                        description=(
                            f"Capability "
                            f"{capability} "
                            f"is restricted."
                        ),
                        resource=str(
                            manifest_file,
                        ),
                        created_at=datetime.now(
                            UTC,
                        ),
                    ),
                )

        resource_limits = (
            self._extract_resource_limits(
                payload=payload,
            )
        )

        if not resource_limits:
            findings.append(
                DeploymentFinding(
                    category=(
                        "missing_resource_limits"
                    ),
                    severity=(
                        DeploymentSeverity.MEDIUM
                    ),
                    title=(
                        "Missing resource limits"
                    ),
                    description=(
                        "Container resources "
                        "must define limits."
                    ),
                    resource=str(
                        manifest_file,
                    ),
                    created_at=datetime.now(
                        UTC,
                    ),
                ),
            )

        if (
            environment ==
            "production"
        ):
            host_network = (
                self._extract_host_network(
                    payload=payload,
                )
            )

            if host_network:
                findings.append(
                    DeploymentFinding(
                        category=(
                            "host_network_enabled"
                        ),
                        severity=(
                            DeploymentSeverity.HIGH
                        ),
                        title=(
                            "Host network enabled"
                        ),
                        description=(
                            "Production workloads "
                            "cannot use host networking."
                        ),
                        resource=str(
                            manifest_file,
                        ),
                        created_at=datetime.now(
                            UTC,
                        ),
                    ),
                )

        return findings

    async def _load_manifest(
        self,
        manifest_file: Path,
    ) -> dict[str, Any]:
        async with aiofiles.open(
            manifest_file,
            mode="r",
        ) as file_handle:
            content = (
                await file_handle.read()
            )

        if manifest_file.suffix in [
            ".yaml",
            ".yml",
        ]:
            payload = yaml.safe_load(
                content,
            )

            return (
                payload
                if isinstance(
                    payload,
                    dict,
                )
                else {}
            )

        payload = json.loads(
            content,
        )

        return (
            payload
            if isinstance(
                payload,
                dict,
            )
            else {}
        )

    def _extract_image(
        self,
        payload: dict[str, Any],
    ) -> str:
        containers = (
            payload.get(
                "spec",
                {},
            )
            .get(
                "template",
                {},
            )
            .get(
                "spec",
                {},
            )
            .get(
                "containers",
                [],
            )
        )

        if not containers:
            return ""

        first_container = (
            containers[0]
        )

        return first_container.get(
            "image",
            "",
        )

    def _extract_privileged(
        self,
        payload: dict[str, Any],
    ) -> bool:
        containers = (
            payload.get(
                "spec",
                {},
            )
            .get(
                "template",
                {},
            )
            .get(
                "spec",
                {},
            )
            .get(
                "containers",
                [],
            )
        )

        for container in containers:
            security_context = (
                container.get(
                    "securityContext",
                    {},
                )
            )

            if security_context.get(
                "privileged",
                False,
            ):
                return True

        return False

    def _extract_capabilities(
        self,
        payload: dict[str, Any],
    ) -> list[str]:
        capabilities: list[
            str
        ] = []

        containers = (
            payload.get(
                "spec",
                {},
            )
            .get(
                "template",
                {},
            )
            .get(
                "spec",
                {},
            )
            .get(
                "containers",
                [],
            )
        )

        for container in containers:
            security_context = (
                container.get(
                    "securityContext",
                    {},
                )
            )

            capability_payload = (
                security_context.get(
                    "capabilities",
                    {},
                )
            )

            added = (
                capability_payload.get(
                    "add",
                    [],
                )
            )

            capabilities.extend(
                added,
            )

        return capabilities

    def _extract_resource_limits(
        self,
        payload: dict[str, Any],
    ) -> bool:
        containers = (
            payload.get(
                "spec",
                {},
            )
            .get(
                "template",
                {},
            )
            .get(
                "spec",
                {},
            )
            .get(
                "containers",
                [],
            )
        )

        for container in containers:
            resources = (
                container.get(
                    "resources",
                    {},
                )
            )

            limits = (
                resources.get(
                    "limits",
                    {},
                )
            )

            if limits:
                return True

        return False

    def _extract_host_network(
        self,
        payload: dict[str, Any],
    ) -> bool:
        return bool(
            payload.get(
                "spec",
                {},
            )
            .get(
                "template",
                {},
            )
            .get(
                "spec",
                {},
            )
            .get(
                "hostNetwork",
                False,
            ),
        )

    def _resolve_decision(
        self,
        findings: list[
            DeploymentFinding
        ],
    ) -> DeploymentDecision:
        if any(
            finding.severity ==
            DeploymentSeverity.CRITICAL
            for finding in findings
        ):
            return (
                DeploymentDecision.BLOCK
            )

        if any(
            finding.severity ==
            DeploymentSeverity.HIGH
            for finding in findings
        ):
            return (
                DeploymentDecision.REVIEW
            )

        return (
            DeploymentDecision.ALLOW
        )


=====================================================
# FACTORY
=====================================================


def create_deployment_validator(
) -> DeploymentValidator:
    return DeploymentValidator(
        blocked_images=[
            "latest",
            "ubuntu:latest",
            "python:latest",
            "alpine:latest",
        ],
        privileged_capabilities=[
            "CAP_SYS_ADMIN",
            "CAP_NET_ADMIN",
            "CAP_SYS_PTRACE",
        ],
    )