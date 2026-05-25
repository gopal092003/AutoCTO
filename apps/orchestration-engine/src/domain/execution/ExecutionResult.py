"""
=========================================================
Execution Result Domain Model
=========================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any


"""
=========================================================
Result Status
=========================================================
"""


class ResultStatus(
    str,
    Enum,
):
    """
    Final execution result states.
    """

    SUCCESS = "SUCCESS"

    FAILED = "FAILED"

    PARTIAL_SUCCESS = (
        "PARTIAL_SUCCESS"
    )

    CANCELLED = "CANCELLED"

    TIMEOUT = "TIMEOUT"


"""
=========================================================
Step Result
=========================================================
"""


@dataclass(slots=True)
class StepExecutionResult:
    """
    Individual workflow step result.
    """

    step_id: str

    step_name: str

    step_type: str

    status: ResultStatus

    started_at: datetime

    completed_at: datetime

    duration_ms: int

    attempts: int = 1

    outputs: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    error: str | None = None

    metadata: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    logs: list[str] = field(
        default_factory=list
    )

    """
    =====================================================
    Helpers
    =====================================================
    """

    @property
    def successful(
        self,
    ) -> bool:
        """
        Determine successful completion.
        """

        return (
            self.status
            == ResultStatus.SUCCESS
        )

    @property
    def failed(
        self,
    ) -> bool:
        """
        Determine failure state.
        """

        return (
            self.status
            == ResultStatus.FAILED
        )

    def append_log(
        self,
        message: str,
    ) -> None:
        """
        Append execution log.
        """

        self.logs.append(
            message
        )


"""
=========================================================
Execution Metrics
=========================================================
"""


@dataclass(slots=True)
class ExecutionMetrics:
    """
    Workflow execution metrics.
    """

    total_steps: int = 0

    completed_steps: int = 0

    failed_steps: int = 0

    skipped_steps: int = 0

    retried_steps: int = 0

    total_duration_ms: int = 0

    queue_time_ms: int = 0

    execution_time_ms: int = 0

    average_step_duration_ms: (
        float
    ) = 0.0

    """
    =====================================================
    Calculations
    =====================================================
    """

    def recalculate(
        self,
        results: list[
            StepExecutionResult
        ],
    ) -> None:
        """
        Recompute aggregate metrics.
        """

        self.total_steps = len(
            results
        )

        self.completed_steps = len(
            [
                result
                for result in results
                if (
                    result.status
                    == ResultStatus.SUCCESS
                )
            ]
        )

        self.failed_steps = len(
            [
                result
                for result in results
                if (
                    result.status
                    == ResultStatus.FAILED
                )
            ]
        )

        self.retried_steps = len(
            [
                result
                for result in results
                if result.attempts > 1
            ]
        )

        self.total_duration_ms = sum(
            result.duration_ms
            for result in results
        )

        if results:
            self.average_step_duration_ms = (
                round(
                    self.total_duration_ms
                    / len(results),
                    2,
                )
            )

        self.execution_time_ms = (
            self.total_duration_ms
        )


"""
=========================================================
Execution Result
=========================================================
"""


@dataclass(slots=True)
class ExecutionResult:
    """
    Aggregate workflow execution result.
    """

    execution_id: str

    workflow_id: str

    triggered_by_id: str

    status: ResultStatus

    started_at: datetime

    completed_at: datetime

    correlation_id: (
        str | None
    ) = None

    outputs: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    context: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    metadata: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    step_results: list[
        StepExecutionResult
    ] = field(
        default_factory=list
    )

    metrics: ExecutionMetrics = (
        field(
            default_factory=ExecutionMetrics
        )
    )

    error: str | None = None

    warnings: list[str] = field(
        default_factory=list
    )

    """
    =====================================================
    Lifecycle Helpers
    =====================================================
    """

    @classmethod
    def success(
        cls,
        *,
        execution_id: str,
        workflow_id: str,
        triggered_by_id: str,
        started_at: datetime,
        outputs: (
            dict[str, Any]
            | None
        ) = None,
        correlation_id: (
            str | None
        ) = None,
    ) -> (
        "ExecutionResult"
    ):
        """
        Build successful execution result.
        """

        return cls(
            execution_id=execution_id,
            workflow_id=workflow_id,
            triggered_by_id=(
                triggered_by_id
            ),
            status=(
                ResultStatus.SUCCESS
            ),
            started_at=started_at,
            completed_at=(
                datetime.now(UTC)
            ),
            outputs=(
                outputs or {}
            ),
            correlation_id=(
                correlation_id
            ),
        )

    @classmethod
    def failed(
        cls,
        *,
        execution_id: str,
        workflow_id: str,
        triggered_by_id: str,
        started_at: datetime,
        error: str,
        correlation_id: (
            str | None
        ) = None,
    ) -> (
        "ExecutionResult"
    ):
        """
        Build failed execution result.
        """

        return cls(
            execution_id=execution_id,
            workflow_id=workflow_id,
            triggered_by_id=(
                triggered_by_id
            ),
            status=(
                ResultStatus.FAILED
            ),
            started_at=started_at,
            completed_at=(
                datetime.now(UTC)
            ),
            error=error,
            correlation_id=(
                correlation_id
            ),
        )

    """
    =====================================================
    Step Aggregation
    =====================================================
    """

    def add_step_result(
        self,
        result: (
            StepExecutionResult
        ),
    ) -> None:
        """
        Append workflow step result.
        """

        self.step_results.append(
            result
        )

        self.metrics.recalculate(
            self.step_results
        )

    def get_step_result(
        self,
        step_id: str,
    ) -> (
        StepExecutionResult
        | None
    ):
        """
        Resolve step result.
        """

        for result in (
            self.step_results
        ):
            if (
                result.step_id
                == step_id
            ):
                return result

        return None

    """
    =====================================================
    Outputs
    =====================================================
    """

    def merge_outputs(
        self,
    ) -> None:
        """
        Merge step outputs into workflow outputs.
        """

        aggregated: dict[
            str,
            Any,
        ] = {}

        for result in (
            self.step_results
        ):
            if result.outputs:
                aggregated[
                    result.step_id
                ] = (
                    result.outputs
                )

        self.outputs = aggregated

    """
    =====================================================
    Warnings
    =====================================================
    """

    def add_warning(
        self,
        warning: str,
    ) -> None:
        """
        Append execution warning.
        """

        self.warnings.append(
            warning
        )

    """
    =====================================================
    Metrics
    =====================================================
    """

    @property
    def duration_ms(
        self,
    ) -> int:
        """
        Total workflow duration.
        """

        return int(
            (
                self.completed_at
                - self.started_at
            ).total_seconds()
            * 1000
        )

    @property
    def successful(
        self,
    ) -> bool:
        """
        Determine successful execution.
        """

        return (
            self.status
            == ResultStatus.SUCCESS
        )

    @property
    def partial_success(
        self,
    ) -> bool:
        """
        Determine partial success.
        """

        return (
            self.status
            == ResultStatus.PARTIAL_SUCCESS
        )

    @property
    def failed_execution(
        self,
    ) -> bool:
        """
        Determine failure state.
        """

        return (
            self.status
            == ResultStatus.FAILED
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def to_dict(
        self,
    ) -> dict[str, Any]:
        """
        Serialize execution result.
        """

        return {
            "execution_id": (
                self.execution_id
            ),
            "workflow_id": (
                self.workflow_id
            ),
            "triggered_by_id": (
                self.triggered_by_id
            ),
            "status": (
                self.status.value
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
            "duration_ms": (
                self.duration_ms
            ),
            "correlation_id": (
                self.correlation_id
            ),
            "outputs": (
                self.outputs
            ),
            "context": (
                self.context
            ),
            "metadata": (
                self.metadata
            ),
            "metrics": {
                "total_steps": (
                    self.metrics.total_steps
                ),
                "completed_steps": (
                    self.metrics.completed_steps
                ),
                "failed_steps": (
                    self.metrics.failed_steps
                ),
                "retried_steps": (
                    self.metrics.retried_steps
                ),
                "total_duration_ms": (
                    self.metrics.total_duration_ms
                ),
                "average_step_duration_ms": (
                    self.metrics.average_step_duration_ms
                ),
            },
            "warnings": (
                self.warnings
            ),
            "error": self.error,
            "step_results": [
                {
                    "step_id": (
                        result.step_id
                    ),
                    "step_name": (
                        result.step_name
                    ),
                    "step_type": (
                        result.step_type
                    ),
                    "status": (
                        result.status.value
                    ),
                    "duration_ms": (
                        result.duration_ms
                    ),
                    "attempts": (
                        result.attempts
                    ),
                    "outputs": (
                        result.outputs
                    ),
                    "error": (
                        result.error
                    ),
                }
                for result in (
                    self.step_results
                )
            ],
        }