from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

import structlog
import yaml


logger = structlog.get_logger(__name__)


class ToolValidationStatus(str, Enum):

    VALID = "valid"

    INVALID = "invalid"

    DEGRADED = "degraded"

    FAILED = "failed"


class ToolValidationSeverity(str, Enum):

    INFO = "info"

    WARNING = "warning"

    ERROR = "error"

    CRITICAL = "critical"


@dataclass(slots=True)
class ToolValidationIssue:

    issue_code: str

    severity: ToolValidationSeverity

    field_name: str

    message: str

    detected_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "issue_code": (
                self.issue_code
            ),
            "severity": (
                self.severity.value
            ),
            "field_name": (
                self.field_name
            ),
            "message": self.message,
            "detected_at": (
                self.detected_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class ToolValidationResult:

    tool_id: str

    tool_name: str

    validation_status: (
        ToolValidationStatus
    )

    validated_runtime: bool

    validated_permissions: bool

    validated_regions: bool

    validated_models: bool

    validated_resource_limits: bool

    issues: list[
        ToolValidationIssue
    ]

    validated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "tool_id": self.tool_id,
            "tool_name": (
                self.tool_name
            ),
            "validation_status": (
                self.validation_status
                .value
            ),
            "validated_runtime": (
                self.validated_runtime
            ),
            "validated_permissions": (
                self.validated_permissions
            ),
            "validated_regions": (
                self.validated_regions
            ),
            "validated_models": (
                self.validated_models
            ),
            "validated_resource_limits": (
                self
                .validated_resource_limits
            ),
            "issues": [
                issue.snapshot()
                for issue in self.issues
            ],
            "validated_at": (
                self.validated_at
                .isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class ToolValidatorMetrics:

    total_validations: int

    successful_validations: int

    failed_validations: int

    warning_validations: int

    critical_failures: int

    loaded_tool_definitions: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_validations": (
                self.total_validations
            ),
            "successful_validations": (
                self
                .successful_validations
            ),
            "failed_validations": (
                self.failed_validations
            ),
            "warning_validations": (
                self.warning_validations
            ),
            "critical_failures": (
                self.critical_failures
            ),
            "loaded_tool_definitions": (
                self
                .loaded_tool_definitions
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class ToolValidator:

    registry_path: Path

    registry_configuration: dict[
        str,
        Any
    ]

    validator_lock: asyncio.Lock

    loaded_at: datetime

    total_validations: int = 0

    successful_validations: int = 0

    failed_validations: int = 0

    warning_validations: int = 0

    critical_failures: int = 0

    async def load_registry(
        self,
    ) -> None:

        async with self.validator_lock:

            logger.info(
                "Loading tool registry",
                extra={
                    "registry_path": str(
                        self.registry_path
                    ),
                },
            )

            with self.registry_path.open(
                mode="r",
                encoding="utf-8",
            ) as registry_file:

                configuration = yaml.safe_load(
                    registry_file,
                )

            self.registry_configuration = (
                configuration
            )

            self.loaded_at = datetime.now(
                tz=UTC,
            )

            logger.info(
                "Tool registry loaded",
                extra={
                    "registry_path": str(
                        self.registry_path
                    ),
                    "tool_count": len(
                        configuration.get(
                            "tool_definitions",
                            {},
                        )
                    ),
                },
            )

    async def validate_tool(
        self,
        tool_name: str,
    ) -> ToolValidationResult:

        async with self.validator_lock:

            logger.info(
                "Validating tool definition",
                extra={
                    "tool_name": tool_name,
                },
            )

            self.total_validations += 1

            tool_definitions = (
                self
                .registry_configuration
                .get(
                    "tool_definitions",
                    {},
                )
            )

            tool_definition = (
                tool_definitions.get(
                    tool_name,
                )
            )

            if tool_definition is None:

                self.failed_validations += 1

                issue = (
                    ToolValidationIssue(
                        issue_code=(
                            "tool_not_found"
                        ),
                        severity=(
                            ToolValidationSeverity
                            .CRITICAL
                        ),
                        field_name=(
                            "tool_name"
                        ),
                        message=(
                            "Tool definition not found"
                        ),
                        detected_at=(
                            datetime.now(
                                tz=UTC,
                            )
                        ),
                        metadata={},
                    )
                )

                return ToolValidationResult(
                    tool_id="unknown",
                    tool_name=tool_name,
                    validation_status=(
                        ToolValidationStatus
                        .FAILED
                    ),
                    validated_runtime=False,
                    validated_permissions=False,
                    validated_regions=False,
                    validated_models=False,
                    validated_resource_limits=False,
                    issues=[issue],
                    validated_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "validation_reason": (
                            "tool_definition_missing"
                        ),
                    },
                )

            issues: list[
                ToolValidationIssue
            ] = []

            validated_runtime = (
                self._validate_runtime(
                    tool_definition=(
                        tool_definition
                    ),
                    issues=issues,
                )
            )

            validated_permissions = (
                self
                ._validate_permissions(
                    tool_definition=(
                        tool_definition
                    ),
                    issues=issues,
                )
            )

            validated_regions = (
                self._validate_regions(
                    tool_definition=(
                        tool_definition
                    ),
                    issues=issues,
                )
            )

            validated_models = (
                self._validate_models(
                    tool_definition=(
                        tool_definition
                    ),
                    issues=issues,
                )
            )

            validated_resource_limits = (
                self
                ._validate_resource_limits(
                    tool_definition=(
                        tool_definition
                    ),
                    issues=issues,
                )
            )

            validation_failed = any(
                issue.severity
                in {
                    ToolValidationSeverity
                    .ERROR,
                    ToolValidationSeverity
                    .CRITICAL,
                }
                for issue in issues
            )

            warning_detected = any(
                issue.severity
                == ToolValidationSeverity
                .WARNING
                for issue in issues
            )

            validation_status = (
                ToolValidationStatus
                .VALID
            )

            if validation_failed:

                validation_status = (
                    ToolValidationStatus
                    .FAILED
                )

                self.failed_validations += 1

            elif warning_detected:

                validation_status = (
                    ToolValidationStatus
                    .DEGRADED
                )

                self.warning_validations += 1

            else:

                self.successful_validations += 1

            critical_issue_detected = any(
                issue.severity
                == ToolValidationSeverity
                .CRITICAL
                for issue in issues
            )

            if critical_issue_detected:

                self.critical_failures += 1

            validation_result = (
                ToolValidationResult(
                    tool_id=(
                        tool_definition.get(
                            "tool_id",
                            "unknown",
                        )
                    ),
                    tool_name=tool_name,
                    validation_status=(
                        validation_status
                    ),
                    validated_runtime=(
                        validated_runtime
                    ),
                    validated_permissions=(
                        validated_permissions
                    ),
                    validated_regions=(
                        validated_regions
                    ),
                    validated_models=(
                        validated_models
                    ),
                    validated_resource_limits=(
                        validated_resource_limits
                    ),
                    issues=issues,
                    validated_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "tool_type": (
                            tool_definition
                            .get(
                                "tool_type",
                                "unknown",
                            )
                        ),
                        "runtime": (
                            tool_definition
                            .get(
                                "runtime",
                                "unknown",
                            )
                        ),
                    },
                )
            )

            logger.info(
                "Tool validation completed",
                extra={
                    "tool_name": tool_name,
                    "validation_status": (
                        validation_status
                        .value
                    ),
                    "issue_count": len(
                        issues
                    ),
                },
            )

            return validation_result

    def _validate_runtime(
        self,
        tool_definition: dict[
            str,
            Any,
        ],
        issues: list[
            ToolValidationIssue
        ],
    ) -> bool:

        runtime_policies = (
            self
            .registry_configuration
            .get(
                "runtime_policies",
                {},
            )
        )

        allowed_runtimes = (
            runtime_policies.get(
                "allowed_runtimes",
                [],
            )
        )

        runtime = tool_definition.get(
            "runtime",
        )

        if runtime not in allowed_runtimes:

            issues.append(
                ToolValidationIssue(
                    issue_code=(
                        "invalid_runtime"
                    ),
                    severity=(
                        ToolValidationSeverity
                        .ERROR
                    ),
                    field_name="runtime",
                    message=(
                        "Runtime is not allowed"
                    ),
                    detected_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "runtime": str(
                            runtime
                        ),
                    },
                )
            )

            return False

        return True

    def _validate_permissions(
        self,
        tool_definition: dict[
            str,
            Any,
        ],
        issues: list[
            ToolValidationIssue
        ],
    ) -> bool:

        required_permissions = (
            tool_definition.get(
                "required_permissions",
                [],
            )
        )

        if not required_permissions:

            issues.append(
                ToolValidationIssue(
                    issue_code=(
                        "missing_permissions"
                    ),
                    severity=(
                        ToolValidationSeverity
                        .WARNING
                    ),
                    field_name=(
                        "required_permissions"
                    ),
                    message=(
                        "Tool has no required permissions"
                    ),
                    detected_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={},
                )
            )

            return False

        return True

    def _validate_regions(
        self,
        tool_definition: dict[
            str,
            Any,
        ],
        issues: list[
            ToolValidationIssue
        ],
    ) -> bool:

        supported_regions = (
            tool_definition.get(
                "supported_regions",
                [],
            )
        )

        if not supported_regions:

            issues.append(
                ToolValidationIssue(
                    issue_code=(
                        "missing_regions"
                    ),
                    severity=(
                        ToolValidationSeverity
                        .ERROR
                    ),
                    field_name=(
                        "supported_regions"
                    ),
                    message=(
                        "Supported regions missing"
                    ),
                    detected_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={},
                )
            )

            return False

        return True

    def _validate_models(
        self,
        tool_definition: dict[
            str,
            Any,
        ],
        issues: list[
            ToolValidationIssue
        ],
    ) -> bool:

        supported_models = (
            tool_definition.get(
                "supported_models",
                [],
            )
        )

        if not supported_models:

            issues.append(
                ToolValidationIssue(
                    issue_code=(
                        "missing_models"
                    ),
                    severity=(
                        ToolValidationSeverity
                        .WARNING
                    ),
                    field_name=(
                        "supported_models"
                    ),
                    message=(
                        "Supported models missing"
                    ),
                    detected_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={},
                )
            )

            return False

        return True

    def _validate_resource_limits(
        self,
        tool_definition: dict[
            str,
            Any,
        ],
        issues: list[
            ToolValidationIssue
        ],
    ) -> bool:

        resource_limits = (
            tool_definition.get(
                "resource_limits",
                {},
            )
        )

        required_fields = {
            "cpu_cores",
            "memory_mb",
            "max_runtime_seconds",
        }

        missing_fields = [
            field_name
            for field_name in (
                required_fields
            )
            if field_name
            not in resource_limits
        ]

        if missing_fields:

            issues.append(
                ToolValidationIssue(
                    issue_code=(
                        "missing_resource_limits"
                    ),
                    severity=(
                        ToolValidationSeverity
                        .ERROR
                    ),
                    field_name=(
                        "resource_limits"
                    ),
                    message=(
                        "Required resource limits missing"
                    ),
                    detected_at=(
                        datetime.now(
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "missing_fields": (
                            ",".join(
                                missing_fields
                            )
                        ),
                    },
                )
            )

            return False

        return True

    def metrics(
        self,
    ) -> ToolValidatorMetrics:

        loaded_tool_definitions = len(
            self
            .registry_configuration
            .get(
                "tool_definitions",
                {},
            )
        )

        return ToolValidatorMetrics(
            total_validations=(
                self.total_validations
            ),
            successful_validations=(
                self
                .successful_validations
            ),
            failed_validations=(
                self.failed_validations
            ),
            warning_validations=(
                self.warning_validations
            ),
            critical_failures=(
                self.critical_failures
            ),
            loaded_tool_definitions=(
                loaded_tool_definitions
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "registry_path": str(
                self.registry_path
            ),
            "loaded_at": (
                self.loaded_at
                .isoformat()
            ),
            "metrics": (
                self.metrics()
                .snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


async def create_tool_validator(
    registry_path: Path,
) -> ToolValidator:

    validator = ToolValidator(
        registry_path=registry_path,
        registry_configuration={},
        validator_lock=asyncio.Lock(),
        loaded_at=datetime.now(
            tz=UTC,
        ),
    )

    await validator.load_registry()

    logger.info(
        "Tool validator created",
        extra={
            "registry_path": str(
                registry_path
            ),
        },
    )

    return validator