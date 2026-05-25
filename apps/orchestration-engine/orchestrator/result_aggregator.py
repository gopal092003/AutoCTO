"""
=========================================================
Execution Result Aggregator
=========================================================
"""

from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from statistics import mean
from typing import Any

from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    StepExecutionStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ExecutionMetrics,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ExecutionResult,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ResultStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    StepExecutionResult,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Aggregation Summary
=========================================================
"""


@dataclass(slots=True)
class AggregationSummary:
    """
    Aggregated execution statistics.
    """

    total_executions: int

    successful_executions: int

    failed_executions: int

    cancelled_executions: int

    average_duration_ms: (
        float
    )

    success_rate: float

    generated_at: datetime


"""
=========================================================
Step Aggregation
=========================================================
"""


@dataclass(slots=True)
class StepAggregation:
    """
    Step-level aggregated metrics.
    """

    step_id: str

    executions: int = 0

    successful: int = 0

    failed: int = 0

    retries: int = 0

    average_duration_ms: (
        float
    ) = 0.0

    max_duration_ms: int = 0

    min_duration_ms: int = 0

    errors: list[str] | None = None

    def __post_init__(
        self,
    ) -> None:
        """
        Initialize mutable defaults.
        """

        if self.errors is None:
            self.errors = []


"""
=========================================================
Result Aggregator
=========================================================
"""


class ResultAggregator:
    """
    Aggregate execution results.
    """

    def __init__(
        self,
    ) -> None:
        self._results: list[
            ExecutionResult
        ] = []

    """
    =====================================================
    Result Registration
    =====================================================
    """

    def add_result(
        self,
        result: ExecutionResult,
    ) -> None:
        """
        Register execution result.
        """

        logger.info(
            "Registering execution result",
            extra={
                "execution_id": (
                    result.execution_id
                ),
                "status": (
                    result.status.value
                ),
            },
        )

        self._results.append(
            result
        )

    def extend(
        self,
        results: list[
            ExecutionResult
        ],
    ) -> None:
        """
        Register multiple results.
        """

        for result in results:
            self.add_result(
                result
            )

    """
    =====================================================
    Execution Aggregation
    =====================================================
    """

    def summarize(
        self,
    ) -> AggregationSummary:
        """
        Compute execution summary.
        """

        total = len(
            self._results
        )

        successful = len(
            [
                result
                for result in (
                    self._results
                )
                if (
                    result.status
                    == ResultStatus.SUCCESS
                )
            ]
        )

        failed = len(
            [
                result
                for result in (
                    self._results
                )
                if (
                    result.status
                    == ResultStatus.FAILED
                )
            ]
        )

        cancelled = len(
            [
                result
                for result in (
                    self._results
                )
                if (
                    result.status
                    == ResultStatus.CANCELLED
                )
            ]
        )

        durations = [
            result.duration_ms
            for result in (
                self._results
            )
        ]

        average_duration = (
            round(
                mean(durations),
                2,
            )
            if durations
            else 0.0
        )

        success_rate = (
            round(
                (
                    successful
                    / total
                )
                * 100,
                2,
            )
            if total
            else 0.0
        )

        return AggregationSummary(
            total_executions=(
                total
            ),
            successful_executions=(
                successful
            ),
            failed_executions=(
                failed
            ),
            cancelled_executions=(
                cancelled
            ),
            average_duration_ms=(
                average_duration
            ),
            success_rate=(
                success_rate
            ),
            generated_at=(
                datetime.now(UTC)
            ),
        )

    """
    =====================================================
    Step Aggregation
    =====================================================
    """

    def aggregate_steps(
        self,
    ) -> list[
        StepAggregation
    ]:
        """
        Aggregate step-level metrics.
        """

        grouped: dict[
            str,
            list[
                StepExecutionResult
            ],
        ] = defaultdict(
            list
        )

        for result in (
            self._results
        ):
            for step in (
                result.step_results
            ):
                grouped[
                    step.step_id
                ].append(
                    step
                )

        aggregations: list[
            StepAggregation
        ] = []

        for (
            step_id,
            entries,
        ) in grouped.items():
            durations = [
                item.duration_ms
                for item in entries
            ]

            aggregation = (
                StepAggregation(
                    step_id=step_id,
                    executions=len(
                        entries
                    ),
                    successful=len(
                        [
                            item
                            for item in (
                                entries
                            )
                            if (
                                item.status
                                == ResultStatus.SUCCESS
                            )
                        ]
                    ),
                    failed=len(
                        [
                            item
                            for item in (
                                entries
                            )
                            if (
                                item.status
                                == ResultStatus.FAILED
                            )
                        ]
                    ),
                    retries=sum(
                        max(
                            item.attempts
                            - 1,
                            0,
                        )
                        for item in (
                            entries
                        )
                    ),
                    average_duration_ms=(
                        round(
                            mean(
                                durations
                            ),
                            2,
                        )
                        if durations
                        else 0.0
                    ),
                    max_duration_ms=max(
                        durations,
                        default=0,
                    ),
                    min_duration_ms=min(
                        durations,
                        default=0,
                    ),
                )
            )

            for item in entries:
                if item.error:
                    aggregation.errors.append(
                        item.error
                    )

            aggregations.append(
                aggregation
            )

        return aggregations

    """
    =====================================================
    Workflow Aggregation
    =====================================================
    """

    def aggregate_by_workflow(
        self,
    ) -> dict[
        str,
        list[ExecutionResult],
    ]:
        """
        Group results by workflow.
        """

        grouped: dict[
            str,
            list[
                ExecutionResult
            ],
        ] = defaultdict(
            list
        )

        for result in (
            self._results
        ):
            grouped[
                result.workflow_id
            ].append(
                result
            )

        return dict(
            grouped
        )

    """
    =====================================================
    Error Aggregation
    =====================================================
    """

    def error_summary(
        self,
    ) -> dict[
        str,
        int,
    ]:
        """
        Aggregate execution errors.
        """

        errors: dict[
            str,
            int,
        ] = defaultdict(
            int
        )

        for result in (
            self._results
        ):
            if result.error:
                errors[
                    result.error
                ] += 1

            for step in (
                result.step_results
            ):
                if step.error:
                    errors[
                        step.error
                    ] += 1

        return dict(
            errors
        )

    """
    =====================================================
    Metrics Aggregation
    =====================================================
    """

    def aggregate_metrics(
        self,
    ) -> ExecutionMetrics:
        """
        Aggregate runtime metrics.
        """

        metrics = (
            ExecutionMetrics()
        )

        step_results = []

        for result in (
            self._results
        ):
            step_results.extend(
                result.step_results
            )

        metrics.recalculate(
            step_results
        )

        return metrics

    """
    =====================================================
    Timeline
    =====================================================
    """

    def execution_timeline(
        self,
    ) -> list[
        dict[str, Any]
    ]:
        """
        Build execution timeline.
        """

        timeline: list[
            dict[str, Any]
        ] = []

        for result in sorted(
            self._results,
            key=lambda item: (
                item.started_at
            ),
        ):
            timeline.append(
                {
                    "execution_id": (
                        result.execution_id
                    ),
                    "workflow_id": (
                        result.workflow_id
                    ),
                    "status": (
                        result.status.value
                    ),
                    "started_at": (
                        result.started_at.isoformat()
                    ),
                    "completed_at": (
                        result.completed_at.isoformat()
                    ),
                    "duration_ms": (
                        result.duration_ms
                    ),
                }
            )

        return timeline

    """
    =====================================================
    Reset
    =====================================================
    """

    def clear(
        self,
    ) -> None:
        """
        Reset aggregator state.
        """

        self._results.clear()

    """
    =====================================================
    Serialization
    =====================================================
    """

    def to_dict(
        self,
    ) -> dict[str, Any]:
        """
        Serialize aggregate snapshot.
        """

        summary = (
            self.summarize()
        )

        return {
            "summary": {
                "total_executions": (
                    summary.total_executions
                ),
                "successful_executions": (
                    summary.successful_executions
                ),
                "failed_executions": (
                    summary.failed_executions
                ),
                "cancelled_executions": (
                    summary.cancelled_executions
                ),
                "average_duration_ms": (
                    summary.average_duration_ms
                ),
                "success_rate": (
                    summary.success_rate
                ),
                "generated_at": (
                    summary.generated_at.isoformat()
                ),
            },
            "steps": [
                {
                    "step_id": (
                        item.step_id
                    ),
                    "executions": (
                        item.executions
                    ),
                    "successful": (
                        item.successful
                    ),
                    "failed": (
                        item.failed
                    ),
                    "retries": (
                        item.retries
                    ),
                    "average_duration_ms": (
                        item.average_duration_ms
                    ),
                    "max_duration_ms": (
                        item.max_duration_ms
                    ),
                    "min_duration_ms": (
                        item.min_duration_ms
                    ),
                    "errors": (
                        item.errors
                    ),
                }
                for item in (
                    self.aggregate_steps()
                )
            ],
            "errors": (
                self.error_summary()
            ),
            "timeline": (
                self.execution_timeline()
            ),
        }


"""
=========================================================
Execution Result Factory
=========================================================
"""


def build_execution_result(
    plan: ExecutionPlan,
) -> ExecutionResult:
    """
    Build execution result from plan.
    """

    result_status = (
        ResultStatus.SUCCESS
    )

    if (
        plan.status.value
        == "FAILED"
    ):
        result_status = (
            ResultStatus.FAILED
        )

    elif (
        plan.status.value
        == "CANCELLED"
    ):
        result_status = (
            ResultStatus.CANCELLED
        )

    result = ExecutionResult(
        execution_id=plan.id,
        workflow_id=(
            plan.workflow_id
        ),
        triggered_by_id=(
            plan.triggered_by_id
        ),
        status=result_status,
        started_at=(
            plan.started_at
            or datetime.now(UTC)
        ),
        completed_at=(
            plan.completed_at
            or datetime.now(UTC)
        ),
        correlation_id=(
            plan.correlation_id
        ),
        outputs=plan.outputs,
        context=plan.context,
        metadata=plan.metadata,
    )

    for step in plan.steps:
        result.add_step_result(
            _map_step_result(
                step
            )
        )

    return result


def _map_step_result(
    step: ExecutionStep,
) -> StepExecutionResult:
    """
    Convert execution step into result.
    """

    status = (
        ResultStatus.SUCCESS
    )

    if (
        step.status
        == StepExecutionStatus.FAILED
    ):
        status = (
            ResultStatus.FAILED
        )

    elif (
        step.status
        == StepExecutionStatus.SKIPPED
    ):
        status = (
            ResultStatus.CANCELLED
        )

    duration_ms = 0

    if (
        step.started_at
        and step.completed_at
    ):
        duration_ms = int(
            (
                step.completed_at
                - step.started_at
            ).total_seconds()
            * 1000
        )

    return StepExecutionResult(
        step_id=step.id,
        step_name=step.name,
        step_type=(
            step.step_type
        ),
        status=status,
        started_at=(
            step.started_at
            or datetime.now(UTC)
        ),
        completed_at=(
            step.completed_at
            or datetime.now(UTC)
        ),
        duration_ms=duration_ms,
        attempts=step.attempts,
        outputs=step.outputs,
        error=step.error,
        metadata=step.metadata,
    )