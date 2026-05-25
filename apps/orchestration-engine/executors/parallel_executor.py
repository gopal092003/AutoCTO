"""
=========================================================
Parallel Workflow Executor
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from collections import defaultdict
from collections.abc import Awaitable
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    StepExecutionStatus,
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
Parallel Handler
=========================================================
"""

ParallelHandler = Callable[
    [
        ExecutionStep,
        dict[str, Any],
    ],
    Awaitable[
        dict[str, Any]
    ],
]


"""
=========================================================
Execution Batch
=========================================================
"""


@dataclass(slots=True)
class ExecutionBatch:
    """
    Parallel execution batch.
    """

    level: int

    steps: list[
        ExecutionStep
    ]

    created_at: datetime


"""
=========================================================
Registered Parallel Handler
=========================================================
"""


@dataclass(slots=True)
class RegisteredParallelHandler:
    """
    Registered execution handler.
    """

    name: str

    handler: ParallelHandler

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Parallel Executor
=========================================================
"""


class ParallelExecutor:
    """
    DAG-aware parallel workflow executor.
    """

    def __init__(
        self,
        *,
        max_parallelism: int = 50,
        fail_fast: bool = True,
    ) -> None:
        self._handlers: dict[
            str,
            RegisteredParallelHandler,
        ] = {}

        self._semaphore = (
            asyncio.Semaphore(
                max_parallelism
            )
        )

        self._max_parallelism = (
            max_parallelism
        )

        self._fail_fast = (
            fail_fast
        )

    """
    =====================================================
    Handler Registry
    =====================================================
    """

    def register(
        self,
        name: str,
        handler: ParallelHandler,
        *,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Register execution handler.
        """

        self._handlers[name] = (
            RegisteredParallelHandler(
                name=name,
                handler=handler,
                metadata=(
                    metadata or {}
                ),
            )
        )

        logger.info(
            "Registered parallel handler",
            extra={
                "handler": name
            },
        )

    def has_handler(
        self,
        name: str,
    ) -> bool:
        """
        Determine handler registration.
        """

        return (
            name
            in self._handlers
        )

    """
    =====================================================
    Workflow Execution
    =====================================================
    """

    async def execute(
        self,
        plan: ExecutionPlan,
    ) -> ExecutionResult:
        """
        Execute workflow in dependency batches.
        """

        logger.info(
            "Starting parallel execution",
            extra={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
            },
        )

        plan.validate()

        plan.start()

        result = (
            ExecutionResult(
                execution_id=(
                    plan.id
                ),
                workflow_id=(
                    plan.workflow_id
                ),
                triggered_by_id=(
                    plan.triggered_by_id
                ),
                status=(
                    ResultStatus.SUCCESS
                ),
                started_at=(
                    plan.started_at
                ),
                completed_at=(
                    datetime.now(UTC)
                ),
                correlation_id=(
                    plan.correlation_id
                ),
                metadata=(
                    plan.metadata
                ),
            )
        )

        try:
            batches = (
                self._build_batches(
                    plan
                )
            )

            for batch in batches:
                logger.info(
                    "Executing batch",
                    extra={
                        "level": (
                            batch.level
                        ),
                        "steps": (
                            len(
                                batch.steps
                            )
                        ),
                    },
                )

                outcomes = (
                    await asyncio.gather(
                        *[
                            self._run_step(
                                plan,
                                step,
                                result,
                            )
                            for step in (
                                batch.steps
                            )
                        ],
                        return_exceptions=True,
                    )
                )

                failures = [
                    item
                    for item in (
                        outcomes
                    )
                    if isinstance(
                        item,
                        Exception,
                    )
                ]

                if (
                    failures
                    and self._fail_fast
                ):
                    logger.error(
                        "Batch failure detected",
                        extra={
                            "failures": (
                                len(
                                    failures
                                )
                            )
                        },
                    )

                    plan.fail()

                    result.status = (
                        ResultStatus.FAILED
                    )

                    break

            if (
                plan.status
                != ExecutionStatus.FAILED
            ):
                if (
                    plan.failed_steps
                    > 0
                ):
                    plan.fail()

                    result.status = (
                        ResultStatus.FAILED
                    )

                else:
                    plan.complete()

                    result.status = (
                        ResultStatus.SUCCESS
                    )

            result.completed_at = (
                datetime.now(UTC)
            )

            result.merge_outputs()

            logger.info(
                "Parallel execution completed",
                extra={
                    "execution_id": (
                        plan.id
                    ),
                    "status": (
                        result.status.value
                    ),
                },
            )

            return result

        except Exception as error:
            logger.exception(
                "Parallel execution failure",
                exc_info=error,
            )

            plan.fail()

            result.status = (
                ResultStatus.FAILED
            )

            result.error = str(
                error
            )

            result.completed_at = (
                datetime.now(UTC)
            )

            return result

    """
    =====================================================
    Batch Planning
    =====================================================
    """

    def _build_batches(
        self,
        plan: ExecutionPlan,
    ) -> list[
        ExecutionBatch
    ]:
        """
        Build dependency-aware batches.
        """

        levels: dict[
            str,
            int,
        ] = {}

        step_map = {
            step.id: step
            for step in (
                plan.steps
            )
        }

        def resolve_level(
            step_id: str,
        ) -> int:
            if step_id in levels:
                return levels[
                    step_id
                ]

            step = step_map[
                step_id
            ]

            if not (
                step.depends_on
            ):
                levels[
                    step_id
                ] = 0

                return 0

            level = (
                max(
                    resolve_level(
                        dependency
                    )
                    for dependency in (
                        step.depends_on
                    )
                )
                + 1
            )

            levels[
                step_id
            ] = level

            return level

        for step in (
            plan.steps
        ):
            resolve_level(
                step.id
            )

        grouped: dict[
            int,
            list[
                ExecutionStep
            ],
        ] = defaultdict(
            list
        )

        for step in (
            plan.steps
        ):
            grouped[
                levels[
                    step.id
                ]
            ].append(
                step
            )

        batches: list[
            ExecutionBatch
        ] = []

        for level in sorted(
            grouped.keys()
        ):
            batches.append(
                ExecutionBatch(
                    level=level,
                    steps=(
                        grouped[
                            level
                        ]
                    ),
                    created_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                )
            )

        return batches

    """
    =====================================================
    Step Execution
    =====================================================
    """

    async def _run_step(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
        result: ExecutionResult,
    ) -> None:
        """
        Execute workflow step.
        """

        async with self._semaphore:
            logger.info(
                "Executing parallel step",
                extra={
                    "step_id": (
                        step.id
                    ),
                    "handler": (
                        step.handler
                    ),
                },
            )

            if not self.has_handler(
                step.handler
            ):
                error = (
                    "Unknown handler: "
                    f"{step.handler}"
                )

                step.mark_failed(
                    error
                )

                result.add_step_result(
                    self._failure_result(
                        step,
                        error,
                    )
                )

                raise ValueError(
                    error
                )

            handler = (
                self._handlers[
                    step.handler
                ].handler
            )

            step.mark_running()

            try:
                outputs = (
                    await asyncio.wait_for(
                        handler(
                            step,
                            {
                                "execution_id": (
                                    plan.id
                                ),
                                "workflow_id": (
                                    plan.workflow_id
                                ),
                                "context": (
                                    plan.context
                                ),
                                "outputs": (
                                    plan.outputs
                                ),
                            },
                        ),
                        timeout=(
                            step.timeout_ms
                            / 1000
                        ),
                    )
                )

                step.mark_completed(
                    outputs
                )

                result.add_step_result(
                    self._success_result(
                        step
                    )
                )

            except Exception as error:
                logger.exception(
                    "Parallel step failed",
                    exc_info=error,
                    extra={
                        "step_id": (
                            step.id
                        )
                    },
                )

                if step.can_retry:
                    step.mark_retrying(
                        str(error)
                    )

                    await asyncio.sleep(
                        step.retry_delay_ms
                        / 1000
                    )

                    await self._run_step(
                        plan,
                        step,
                        result,
                    )

                    return

                step.mark_failed(
                    str(error)
                )

                result.add_step_result(
                    self._failure_result(
                        step,
                        str(error),
                    )
                )

                raise

    """
    =====================================================
    Result Builders
    =====================================================
    """

    def _success_result(
        self,
        step: ExecutionStep,
    ) -> StepExecutionResult:
        """
        Build success result.
        """

        return (
            StepExecutionResult(
                step_id=(
                    step.id
                ),
                step_name=(
                    step.name
                ),
                step_type=(
                    step.step_type
                ),
                status=(
                    ResultStatus.SUCCESS
                ),
                started_at=(
                    step.started_at
                ),
                completed_at=(
                    step.completed_at
                ),
                duration_ms=(
                    self._duration_ms(
                        step
                    )
                ),
                attempts=(
                    step.attempts
                ),
                outputs=(
                    step.outputs
                ),
            )
        )

    def _failure_result(
        self,
        step: ExecutionStep,
        error: str,
    ) -> StepExecutionResult:
        """
        Build failure result.
        """

        return (
            StepExecutionResult(
                step_id=(
                    step.id
                ),
                step_name=(
                    step.name
                ),
                step_type=(
                    step.step_type
                ),
                status=(
                    ResultStatus.FAILED
                ),
                started_at=(
                    step.started_at
                ),
                completed_at=(
                    step.completed_at
                ),
                duration_ms=(
                    self._duration_ms(
                        step
                    )
                ),
                attempts=(
                    step.attempts
                ),
                outputs=(
                    step.outputs
                ),
                error=error,
            )
        )

    """
    =====================================================
    Utilities
    =====================================================
    """

    def _duration_ms(
        self,
        step: ExecutionStep,
    ) -> int:
        """
        Compute step duration.
        """

        if not (
            step.started_at
            and step.completed_at
        ):
            return 0

        return int(
            (
                step.completed_at
                - step.started_at
            ).total_seconds()
            * 1000
        )


"""
=========================================================
Default Parallel Handlers
=========================================================
"""


async def io_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Simulated IO-bound handler.
    """

    await asyncio.sleep(
        0.05
    )

    return {
        "step_id": step.id,
        "type": "io",
        "completed": True,
    }


async def cpu_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Simulated CPU-bound handler.
    """

    await asyncio.sleep(
        0.1
    )

    payload = (
        step.inputs.get(
            "payload",
            {},
        )
    )

    return {
        "step_id": step.id,
        "type": "cpu",
        "processed": payload,
    }


async def merge_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Merge dependency outputs.
    """

    merged = {}

    for dependency in (
        step.depends_on
    ):
        merged[
            dependency
        ] = context[
            "outputs"
        ].get(
            dependency,
            {},
        )

    await asyncio.sleep(
        0.02
    )

    return {
        "merged": merged
    }


"""
=========================================================
Factory
=========================================================
"""


def create_parallel_executor(
) -> ParallelExecutor:
    """
    Build parallel executor.
    """

    executor = (
        ParallelExecutor()
    )

    executor.register(
        "io",
        io_handler,
    )

    executor.register(
        "cpu",
        cpu_handler,
    )

    executor.register(
        "merge",
        merge_handler,
    )

    return executor