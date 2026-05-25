"""
=========================================================
Execution Plan Domain Model
=========================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from enum import Enum
from graphlib import TopologicalSorter
from typing import Any


"""
=========================================================
Execution Status
=========================================================
"""


class ExecutionStatus(
    str,
    Enum,
):
    """
    Workflow execution lifecycle states.
    """

    PENDING = "PENDING"

    RUNNING = "RUNNING"

    COMPLETED = "COMPLETED"

    FAILED = "FAILED"

    CANCELLED = "CANCELLED"

    RETRYING = "RETRYING"

    PAUSED = "PAUSED"


class StepExecutionStatus(
    str,
    Enum,
):
    """
    Step execution lifecycle states.
    """

    PENDING = "PENDING"

    READY = "READY"

    RUNNING = "RUNNING"

    COMPLETED = "COMPLETED"

    FAILED = "FAILED"

    SKIPPED = "SKIPPED"

    RETRYING = "RETRYING"


"""
=========================================================
Retry Policy
=========================================================
"""


@dataclass(slots=True)
class RetryPolicy:
    """
    Retry configuration.
    """

    attempts: int = 3

    delay_ms: int = 1000

    backoff_multiplier: float = (
        2.0
    )

    max_delay_ms: int = 30000

    retryable_errors: list[str] = (
        field(
            default_factory=list
        )
    )

    def next_delay(
        self,
        attempt: int,
    ) -> int:
        """
        Compute exponential retry delay.
        """

        delay = int(
            self.delay_ms
            * (
                self.backoff_multiplier
                ** max(
                    attempt - 1,
                    0,
                )
            )
        )

        return min(
            delay,
            self.max_delay_ms,
        )


"""
=========================================================
Execution Step
=========================================================
"""


@dataclass(slots=True)
class ExecutionStep:
    """
    Single executable workflow step.
    """

    id: str

    name: str

    step_type: str

    handler: str

    depends_on: list[str] = (
        field(
            default_factory=list
        )
    )

    configuration: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    inputs: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    outputs: dict[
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

    retry_policy: RetryPolicy = (
        field(
            default_factory=RetryPolicy
        )
    )

    timeout_ms: int = 30000

    enabled: bool = True

    status: (
        StepExecutionStatus
    ) = (
        StepExecutionStatus.PENDING
    )

    attempts: int = 0

    started_at: (
        datetime | None
    ) = None

    completed_at: (
        datetime | None
    ) = None

    error: str | None = None

    """
    =====================================================
    State Transitions
    =====================================================
    """

    def mark_ready(
        self,
    ) -> None:
        """
        Mark step ready for execution.
        """

        self.status = (
            StepExecutionStatus.READY
        )

    def mark_running(
        self,
    ) -> None:
        """
        Mark step as running.
        """

        self.status = (
            StepExecutionStatus.RUNNING
        )

        self.started_at = (
            datetime.now(UTC)
        )

        self.attempts += 1

    def mark_completed(
        self,
        outputs: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Mark step completed.
        """

        self.status = (
            StepExecutionStatus.COMPLETED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

        if outputs:
            self.outputs = outputs

    def mark_failed(
        self,
        error: str,
    ) -> None:
        """
        Mark step failed.
        """

        self.status = (
            StepExecutionStatus.FAILED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

        self.error = error

    def mark_retrying(
        self,
        error: str,
    ) -> None:
        """
        Mark step retrying.
        """

        self.status = (
            StepExecutionStatus.RETRYING
        )

        self.error = error

    def mark_skipped(
        self,
    ) -> None:
        """
        Skip execution.
        """

        self.status = (
            StepExecutionStatus.SKIPPED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

    """
    =====================================================
    Retry Rules
    =====================================================
    """

    @property
    def can_retry(
        self,
    ) -> bool:
        """
        Determine if retry allowed.
        """

        return (
            self.attempts
            < self.retry_policy.attempts
        )

    @property
    def retry_delay_ms(
        self,
    ) -> int:
        """
        Resolve next retry delay.
        """

        return (
            self.retry_policy.next_delay(
                self.attempts
            )
        )


"""
=========================================================
Execution Plan
=========================================================
"""


@dataclass(slots=True)
class ExecutionPlan:
    """
    Workflow execution graph.
    """

    id: str

    workflow_id: str

    triggered_by_id: str

    steps: list[ExecutionStep]

    input_data: dict[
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

    correlation_id: (
        str | None
    ) = None

    status: ExecutionStatus = (
        ExecutionStatus.PENDING
    )

    started_at: (
        datetime | None
    ) = None

    completed_at: (
        datetime | None
    ) = None

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    def start(
        self,
    ) -> None:
        """
        Start workflow execution.
        """

        self.status = (
            ExecutionStatus.RUNNING
        )

        self.started_at = (
            datetime.now(UTC)
        )

    def complete(
        self,
    ) -> None:
        """
        Mark execution completed.
        """

        self.status = (
            ExecutionStatus.COMPLETED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

    def fail(
        self,
    ) -> None:
        """
        Mark execution failed.
        """

        self.status = (
            ExecutionStatus.FAILED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

    def cancel(
        self,
    ) -> None:
        """
        Cancel execution.
        """

        self.status = (
            ExecutionStatus.CANCELLED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

    def pause(
        self,
    ) -> None:
        """
        Pause execution.
        """

        self.status = (
            ExecutionStatus.PAUSED
        )

    """
    =====================================================
    Step Resolution
    =====================================================
    """

    @property
    def step_map(
        self,
    ) -> dict[
        str,
        ExecutionStep,
    ]:
        """
        Map steps by ID.
        """

        return {
            step.id: step
            for step in self.steps
        }

    def get_step(
        self,
        step_id: str,
    ) -> ExecutionStep:
        """
        Resolve execution step.
        """

        try:
            return self.step_map[
                step_id
            ]

        except KeyError as error:
            raise ValueError(
                f"Unknown step: "
                f"{step_id}"
            ) from error

    """
    =====================================================
    Dependency Graph
    =====================================================
    """

    def validate(
        self,
    ) -> None:
        """
        Validate dependency graph.
        """

        graph: dict[
            str,
            set[str],
        ] = {}

        step_ids = {
            step.id
            for step in self.steps
        }

        for step in self.steps:
            missing = [
                dependency
                for dependency in (
                    step.depends_on
                )
                if dependency
                not in step_ids
            ]

            if missing:
                raise ValueError(
                    f"Step {step.id} "
                    f"references missing "
                    f"dependencies: "
                    f"{missing}"
                )

            graph[step.id] = set(
                step.depends_on
            )

        try:
            sorter = (
                TopologicalSorter(
                    graph
                )
            )

            tuple(
                sorter.static_order()
            )

        except CycleError as error:
            raise ValueError(
                "Workflow contains "
                "cyclic dependencies"
            ) from error

    def topological_order(
        self,
    ) -> list[str]:
        """
        Compute execution order.
        """

        graph = {
            step.id: set(
                step.depends_on
            )
            for step in self.steps
        }

        sorter = (
            TopologicalSorter(
                graph
            )
        )

        return list(
            sorter.static_order()
        )

    """
    =====================================================
    Scheduling
    =====================================================
    """

    def ready_steps(
        self,
    ) -> list[ExecutionStep]:
        """
        Resolve runnable steps.
        """

        ready: list[
            ExecutionStep
        ] = []

        completed = {
            step.id
            for step in self.steps
            if (
                step.status
                == StepExecutionStatus.COMPLETED
            )
        }

        for step in self.steps:
            if not step.enabled:
                continue

            if (
                step.status
                not in {
                    StepExecutionStatus.PENDING,
                    StepExecutionStatus.READY,
                }
            ):
                continue

            if all(
                dependency
                in completed
                for dependency in (
                    step.depends_on
                )
            ):
                ready.append(
                    step
                )

        return ready

    """
    =====================================================
    Aggregates
    =====================================================
    """

    @property
    def total_steps(
        self,
    ) -> int:
        """
        Total execution steps.
        """

        return len(
            self.steps
        )

    @property
    def completed_steps(
        self,
    ) -> int:
        """
        Completed step count.
        """

        return len(
            [
                step
                for step in self.steps
                if (
                    step.status
                    == StepExecutionStatus.COMPLETED
                )
            ]
        )

    @property
    def failed_steps(
        self,
    ) -> int:
        """
        Failed step count.
        """

        return len(
            [
                step
                for step in self.steps
                if (
                    step.status
                    == StepExecutionStatus.FAILED
                )
            ]
        )

    @property
    def progress_percent(
        self,
    ) -> float:
        """
        Execution completion percentage.
        """

        if not self.steps:
            return 0.0

        return round(
            (
                self.completed_steps
                / self.total_steps
            )
            * 100,
            2,
        )

    """
    =====================================================
    Outputs
    =====================================================
    """

    @property
    def outputs(
        self,
    ) -> dict[str, Any]:
        """
        Aggregate workflow outputs.
        """

        return {
            step.id: step.outputs
            for step in self.steps
            if step.outputs
        }