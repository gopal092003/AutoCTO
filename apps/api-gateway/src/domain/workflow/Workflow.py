"""
=========================================================
AutoCTO Workflow Domain Entity
=========================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4


class WorkflowStatus(StrEnum):
    """
    =====================================================
    Workflow Status
    =====================================================
    """

    DRAFT = "DRAFT"

    ACTIVE = "ACTIVE"

    PAUSED = "PAUSED"

    ARCHIVED = "ARCHIVED"

    DISABLED = "DISABLED"


class WorkflowTriggerType(StrEnum):
    """
    =====================================================
    Workflow Trigger Types
    =====================================================
    """

    MANUAL = "MANUAL"

    SCHEDULE = "SCHEDULE"

    WEBHOOK = "WEBHOOK"

    EVENT = "EVENT"

    API = "API"


class WorkflowStepType(StrEnum):
    """
    =====================================================
    Workflow Step Types
    =====================================================
    """

    SCRIPT = "SCRIPT"

    HTTP = "HTTP"

    AGENT = "AGENT"

    CONDITION = "CONDITION"

    DELAY = "DELAY"

    APPROVAL = "APPROVAL"

    FUNCTION = "FUNCTION"

    TRANSFORM = "TRANSFORM"


@dataclass(slots=True)
class WorkflowCondition:
    """
    =====================================================
    Workflow Condition
    =====================================================
    """

    field: str

    operator: str

    value: Any


@dataclass(slots=True)
class WorkflowTrigger:
    """
    =====================================================
    Workflow Trigger
    =====================================================
    """

    type: WorkflowTriggerType

    enabled: bool = True

    timezone: str = "UTC"

    cron: str | None = None

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass(slots=True)
class WorkflowStep:
    """
    =====================================================
    Workflow Step
    =====================================================
    """

    id: str

    name: str

    type: WorkflowStepType

    enabled: bool = True

    timeout_ms: int = 30000

    retry_attempts: int = 3

    retry_delay_ms: int = 1000

    depends_on: list[str] = field(
        default_factory=list
    )

    configuration: dict[str, Any] = field(
        default_factory=dict
    )

    conditions: list[
        WorkflowCondition
    ] = field(default_factory=list)


@dataclass(slots=True)
class WorkflowVariable:
    """
    =====================================================
    Workflow Variable
    =====================================================
    """

    key: str

    type: str

    required: bool = False

    default_value: Any = None

    secret: bool = False

    description: str | None = None


@dataclass(slots=True)
class Workflow:
    """
    =====================================================
    Workflow Aggregate Root
    =====================================================
    """

    id: str

    project_id: str

    created_by_id: str

    name: str

    version: str

    trigger: WorkflowTrigger

    workflow_id: str | None = None

    description: str | None = None

    status: WorkflowStatus = (
        WorkflowStatus.DRAFT
    )

    variables: list[
        WorkflowVariable
    ] = field(default_factory=list)

    steps: list[
        WorkflowStep
    ] = field(default_factory=list)

    parallel: bool = False

    timeout_ms: int = 600000

    metadata: dict[str, Any] = field(
        default_factory=dict
    )

    created_at: datetime = field(
        default_factory=lambda: datetime.now(
            UTC
        )
    )

    updated_at: datetime = field(
        default_factory=lambda: datetime.now(
            UTC
        )
    )

    """
    =====================================================
    Factory
    =====================================================
    """

    @classmethod
    def create(
        cls,
        *,
        project_id: str,
        created_by_id: str,
        name: str,
        trigger: WorkflowTrigger,
        version: str = "1.0.0",
        description: str | None = None,
        parallel: bool = False,
        timeout_ms: int = 600000,
    ) -> "Workflow":
        """
        Create workflow.
        """

        now = datetime.now(UTC)

        return cls(
            id=str(uuid4()),
            project_id=project_id,
            created_by_id=created_by_id,
            name=name.strip(),
            version=version,
            trigger=trigger,
            description=description,
            parallel=parallel,
            timeout_ms=timeout_ms,
            status=WorkflowStatus.DRAFT,
            created_at=now,
            updated_at=now,
        )

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    def activate(self) -> None:
        """
        Activate workflow.
        """

        if not self.steps:
            raise ValueError(
                "Workflow must contain at least one step"
            )

        self.status = (
            WorkflowStatus.ACTIVE
        )

        self.touch()

    def pause(self) -> None:
        """
        Pause workflow.
        """

        self.status = (
            WorkflowStatus.PAUSED
        )

        self.touch()

    def archive(self) -> None:
        """
        Archive workflow.
        """

        self.status = (
            WorkflowStatus.ARCHIVED
        )

        self.touch()

    def disable(self) -> None:
        """
        Disable workflow.
        """

        self.status = (
            WorkflowStatus.DISABLED
        )

        self.touch()

    """
    =====================================================
    Variables
    =====================================================
    """

    def add_variable(
        self,
        variable: WorkflowVariable,
    ) -> None:
        """
        Register variable.
        """

        exists = any(
            item.key == variable.key
            for item in self.variables
        )

        if exists:
            raise ValueError(
                f"Variable '{variable.key}' already exists"
            )

        self.variables.append(
            variable
        )

        self.touch()

    def remove_variable(
        self,
        key: str,
    ) -> None:
        """
        Remove variable.
        """

        self.variables = [
            variable
            for variable in self.variables
            if variable.key != key
        ]

        self.touch()

    """
    =====================================================
    Steps
    =====================================================
    """

    def add_step(
        self,
        step: WorkflowStep,
    ) -> None:
        """
        Add workflow step.
        """

        exists = any(
            item.id == step.id
            for item in self.steps
        )

        if exists:
            raise ValueError(
                f"Step '{step.id}' already exists"
            )

        self.steps.append(step)

        self.touch()

    def remove_step(
        self,
        step_id: str,
    ) -> None:
        """
        Remove workflow step.
        """

        self.steps = [
            step
            for step in self.steps
            if step.id != step_id
        ]

        self.touch()

    def reorder_steps(
        self,
        ordered_ids: list[str],
    ) -> None:
        """
        Reorder workflow steps.
        """

        mapping = {
            step.id: step
            for step in self.steps
        }

        reordered: list[
            WorkflowStep
        ] = []

        for step_id in ordered_ids:
            if step_id in mapping:
                reordered.append(
                    mapping[step_id]
                )

        self.steps = reordered

        self.touch()

    """
    =====================================================
    Metadata
    =====================================================
    """

    def set_metadata(
        self,
        key: str,
        value: Any,
    ) -> None:
        """
        Set metadata value.
        """

        self.metadata[key] = value

        self.touch()

    def remove_metadata(
        self,
        key: str,
    ) -> None:
        """
        Remove metadata value.
        """

        if key in self.metadata:
            del self.metadata[key]

            self.touch()

    """
    =====================================================
    Helpers
    =====================================================
    """

    def touch(self) -> None:
        """
        Update timestamp.
        """

        self.updated_at = (
            datetime.now(UTC)
        )

    @property
    def is_active(self) -> bool:
        return (
            self.status
            == WorkflowStatus.ACTIVE
        )

    @property
    def total_steps(self) -> int:
        return len(self.steps)

    @property
    def enabled_steps(self) -> int:
        return len(
            [
                step
                for step in self.steps
                if step.enabled
            ]
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize workflow.
        """

        return {
            "id": self.id,
            "project_id": self.project_id,
            "created_by_id": (
                self.created_by_id
            ),
            "name": self.name,
            "description": (
                self.description
            ),
            "version": self.version,
            "status": (
                self.status.value
            ),
            "trigger": {
                "type": (
                    self.trigger.type.value
                ),
                "enabled": (
                    self.trigger.enabled
                ),
                "timezone": (
                    self.trigger.timezone
                ),
                "cron": (
                    self.trigger.cron
                ),
                "metadata": (
                    self.trigger.metadata
                ),
            },
            "variables": [
                {
                    "key": variable.key,
                    "type": variable.type,
                    "required": (
                        variable.required
                    ),
                    "default_value": (
                        variable.default_value
                    ),
                    "secret": (
                        variable.secret
                    ),
                    "description": (
                        variable.description
                    ),
                }
                for variable in self.variables
            ],
            "steps": [
                {
                    "id": step.id,
                    "name": step.name,
                    "type": (
                        step.type.value
                    ),
                    "enabled": (
                        step.enabled
                    ),
                    "timeout_ms": (
                        step.timeout_ms
                    ),
                    "retry_attempts": (
                        step.retry_attempts
                    ),
                    "retry_delay_ms": (
                        step.retry_delay_ms
                    ),
                    "depends_on": (
                        step.depends_on
                    ),
                    "configuration": (
                        step.configuration
                    ),
                    "conditions": [
                        {
                            "field": (
                                condition.field
                            ),
                            "operator": (
                                condition.operator
                            ),
                            "value": (
                                condition.value
                            ),
                        }
                        for condition in step.conditions
                    ],
                }
                for step in self.steps
            ],
            "parallel": self.parallel,
            "timeout_ms": self.timeout_ms,
            "metadata": self.metadata,
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
        }

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
    ) -> "Workflow":
        """
        Deserialize workflow.
        """

        trigger = data.get(
            "trigger",
            {},
        )

        return cls(
            id=data["id"],
            project_id=data[
                "project_id"
            ],
            created_by_id=data[
                "created_by_id"
            ],
            name=data["name"],
            description=data.get(
                "description"
            ),
            version=data.get(
                "version",
                "1.0.0",
            ),
            status=WorkflowStatus(
                data.get(
                    "status",
                    WorkflowStatus.DRAFT.value,
                )
            ),
            trigger=WorkflowTrigger(
                type=WorkflowTriggerType(
                    trigger.get(
                        "type",
                        WorkflowTriggerType.MANUAL.value,
                    )
                ),
                enabled=trigger.get(
                    "enabled",
                    True,
                ),
                timezone=trigger.get(
                    "timezone",
                    "UTC",
                ),
                cron=trigger.get(
                    "cron"
                ),
                metadata=dict(
                    trigger.get(
                        "metadata",
                        {},
                    )
                ),
            ),
            variables=[
                WorkflowVariable(
                    key=variable["key"],
                    type=variable["type"],
                    required=variable.get(
                        "required",
                        False,
                    ),
                    default_value=variable.get(
                        "default_value"
                    ),
                    secret=variable.get(
                        "secret",
                        False,
                    ),
                    description=variable.get(
                        "description"
                    ),
                )
                for variable in data.get(
                    "variables",
                    [],
                )
            ],
            steps=[
                WorkflowStep(
                    id=step["id"],
                    name=step["name"],
                    type=WorkflowStepType(
                        step["type"]
                    ),
                    enabled=step.get(
                        "enabled",
                        True,
                    ),
                    timeout_ms=step.get(
                        "timeout_ms",
                        30000,
                    ),
                    retry_attempts=step.get(
                        "retry_attempts",
                        3,
                    ),
                    retry_delay_ms=step.get(
                        "retry_delay_ms",
                        1000,
                    ),
                    depends_on=list(
                        step.get(
                            "depends_on",
                            [],
                        )
                    ),
                    configuration=dict(
                        step.get(
                            "configuration",
                            {},
                        )
                    ),
                    conditions=[
                        WorkflowCondition(
                            field=condition[
                                "field"
                            ],
                            operator=condition[
                                "operator"
                            ],
                            value=condition[
                                "value"
                            ],
                        )
                        for condition in step.get(
                            "conditions",
                            [],
                        )
                    ],
                )
                for step in data.get(
                    "steps",
                    [],
                )
            ],
            parallel=data.get(
                "parallel",
                False,
            ),
            timeout_ms=data.get(
                "timeout_ms",
                600000,
            ),
            metadata=dict(
                data.get(
                    "metadata",
                    {},
                )
            ),
            created_at=data.get(
                "created_at",
                datetime.now(UTC),
            ),
            updated_at=data.get(
                "updated_at",
                datetime.now(UTC),
            ),
        )