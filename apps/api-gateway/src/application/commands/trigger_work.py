"""
=========================================================
Trigger Workflow Command
=========================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any
from uuid import uuid4

from autocto_api_gateway.src.domain.workflow.Workflow import (
    Workflow,
)
from autocto_api_gateway.src.domain.workflow.WorkflowService import (
    WorkflowService,
)


@dataclass(slots=True, frozen=True)
class TriggerWorkflowCommand:
    """
    =====================================================
    Trigger Workflow Command DTO
    =====================================================
    """

    workflow_id: str

    triggered_by_id: str

    input_data: dict[str, Any]

    execution_id: str | None = None

    correlation_id: str | None = None

    metadata: dict[str, Any] | None = None


@dataclass(slots=True)
class WorkflowExecutionResult:
    """
    =====================================================
    Workflow Execution Result
    =====================================================
    """

    execution_id: str

    workflow_id: str

    status: str

    triggered_by_id: str

    started_at: datetime

    input_data: dict[str, Any]

    metadata: dict[str, Any]


class TriggerWorkflowCommandHandler:
    """
    =====================================================
    Trigger Workflow Command Handler
    =====================================================
    """

    def __init__(
        self,
        workflow_service: WorkflowService,
    ) -> None:
        self._workflow_service = (
            workflow_service
        )

    """
    =====================================================
    Execute
    =====================================================
    """

    async def execute(
        self,
        command: TriggerWorkflowCommand,
    ) -> WorkflowExecutionResult:
        """
        Execute workflow trigger command.
        """

        self._validate(command)

        workflow = (
            await self._workflow_service.get_workflow(
                command.workflow_id
            )
        )

        self._validate_workflow_state(
            workflow
        )

        validation = (
            await self._workflow_service.validate_workflow(
                workflow.id
            )
        )

        if not validation["valid"]:
            raise ValueError(
                "Workflow validation failed: "
                + ", ".join(
                    validation["errors"]
                )
            )

        execution_id = (
            command.execution_id
            or str(uuid4())
        )

        self._validate_required_variables(
            workflow,
            command.input_data,
        )

        execution_metadata = {
            "correlation_id": (
                command.correlation_id
                or str(uuid4())
            ),
            "workflow_version": (
                workflow.version
            ),
            "step_count": (
                workflow.total_steps
            ),
            "trigger_type": (
                workflow.trigger.type.value
            ),
            "parallel": (
                workflow.parallel
            ),
            "triggered_at": (
                datetime.now(
                    UTC
                ).isoformat()
            ),
        }

        if command.metadata:
            execution_metadata.update(
                command.metadata
            )

        result = WorkflowExecutionResult(
            execution_id=execution_id,
            workflow_id=workflow.id,
            status="QUEUED",
            triggered_by_id=(
                command.triggered_by_id
            ),
            started_at=datetime.now(
                UTC
            ),
            input_data=(
                command.input_data
            ),
            metadata=execution_metadata,
        )

        await self._record_execution(
            workflow=workflow,
            result=result,
        )

        return result

    """
    =====================================================
    Validation
    =====================================================
    """

    def _validate(
        self,
        command: TriggerWorkflowCommand,
    ) -> None:
        """
        Validate command payload.
        """

        if (
            not command.workflow_id
            or not command.workflow_id.strip()
        ):
            raise ValueError(
                "Workflow ID is required"
            )

        if (
            not command.triggered_by_id
            or not command.triggered_by_id.strip()
        ):
            raise ValueError(
                "Triggered by ID is required"
            )

        if not isinstance(
            command.input_data,
            dict,
        ):
            raise ValueError(
                "Input data must be a dictionary"
            )

    def _validate_workflow_state(
        self,
        workflow: Workflow,
    ) -> None:
        """
        Validate workflow can be executed.
        """

        if not workflow.is_active:
            raise ValueError(
                "Only active workflows can be triggered"
            )

        if workflow.total_steps == 0:
            raise ValueError(
                "Workflow contains no steps"
            )

    def _validate_required_variables(
        self,
        workflow: Workflow,
        input_data: dict[str, Any],
    ) -> None:
        """
        Validate required variables.
        """

        missing_variables: list[str] = []

        for variable in (
            workflow.variables
        ):
            if (
                variable.required
                and variable.key
                not in input_data
                and variable.default_value
                is None
            ):
                missing_variables.append(
                    variable.key
                )

        if missing_variables:
            raise ValueError(
                "Missing required workflow variables: "
                + ", ".join(
                    missing_variables
                )
            )

    """
    =====================================================
    Execution Recording
    =====================================================
    """

    async def _record_execution(
        self,
        *,
        workflow: Workflow,
        result: WorkflowExecutionResult,
    ) -> None:
        """
        Persist or emit workflow execution event.

        Placeholder implementation.
        """

        workflow.set_metadata(
            "last_execution_id",
            result.execution_id,
        )

        workflow.set_metadata(
            "last_triggered_at",
            result.started_at.isoformat(),
        )

        await self._workflow_service.update_workflow(
            workflow.id,
            metadata=workflow.metadata,
        )