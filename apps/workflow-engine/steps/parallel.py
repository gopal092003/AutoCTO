"""
=========================================================
Workflow Parallel Step
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from typing import Awaitable
from typing import Callable

from autocto_workflow_engine.runner.execution_context import (
    ExecutionContext,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Parallel Status
=========================================================
"""


class ParallelStatus(
    str,
    Enum,
):
    """
    Parallel execution lifecycle.
    """

    PENDING = "PENDING"

    RUNNING = "RUNNING"

    COMPLETED = "COMPLETED"

    PARTIAL = "PARTIAL"

    FAILED = "FAILED"

    CANCELLED = "CANCELLED"


"""
=========================================================
Parallel Task
=========================================================
"""


@dataclass(slots=True)
class ParallelTask:
    """
    Parallel workflow task.
    """

    id: str

    name: str

    handler: str

    payload: dict[
        str,
        Any,
    ]

    timeout_seconds: int = 300

    retries: int = 0

    metadata: dict[
        str,
        Any,
    ] | None = None

    def __post_init__(
        self,
    ) -> None:
        """
        Normalize metadata.
        """

        if self.metadata is None:
            self.metadata = {}


"""
=========================================================
Parallel Task Result
=========================================================
"""


@dataclass(slots=True)
class ParallelTaskResult:
    """
    Individual parallel task result.
    """

    task_id: str

    status: ParallelStatus

    output: Any = None

    error: (
        str | None
    ) = None

    attempts: int = 0

    started_at: (
        datetime | None
    ) = None

    completed_at: (
        datetime | None
    ) = None


"""
=========================================================
Parallel Request
=========================================================
"""


@dataclass(slots=True)
class ParallelRequest:
    """
    Parallel execution request.
    """

    step_id: str

    execution_id: str

    workflow_id: str

    tasks: list[
        ParallelTask
    ]

    fail_fast: bool = False

    max_concurrency: int = 10

    metadata: dict[
        str,
        Any,
    ] | None = None

    def __post_init__(
        self,
    ) -> None:
        """
        Normalize metadata.
        """

        if self.metadata is None:
            self.metadata = {}


"""
=========================================================
Parallel Result
=========================================================
"""


@dataclass(slots=True)
class ParallelResult:
    """
    Parallel workflow execution result.
    """

    step_id: str

    status: ParallelStatus

    started_at: datetime

    completed_at: datetime

    successful_tasks: int

    failed_tasks: int

    cancelled_tasks: int

    results: list[
        ParallelTaskResult
    ]

    error: (
        str | None
    ) = None


"""
=========================================================
Workflow Parallel Step
=========================================================
"""


class ParallelStep:
    """
    Concurrent workflow execution step.
    """

    def __init__(
        self,
    ) -> None:
        self._handlers: dict[
            str,
            Callable[
                [dict[str, Any]],
                Awaitable[Any],
            ],
        ] = {}

    """
    =====================================================
    Handler Registration
    =====================================================
    """

    def register_handler(
        self,
        name: str,
        handler: Callable[
            [dict[str, Any]],
            Awaitable[Any],
        ],
    ) -> None:
        """
        Register parallel task handler.
        """

        self._handlers[
            name
        ] = handler

        logger.info(
            "Parallel handler registered",
            extra={
                "handler": name
            },
        )

    """
    =====================================================
    Parallel Execution
    =====================================================
    """

    async def execute(
        self,
        request: ParallelRequest,
        context: ExecutionContext,
    ) -> ParallelResult:
        """
        Execute workflow tasks concurrently.
        """

        logger.info(
            "Executing workflow parallel step",
            extra={
                "step_id": (
                    request.step_id
                ),
                "tasks": (
                    len(
                        request.tasks
                    )
                ),
            },
        )

        started_at = (
            datetime.now(UTC)
        )

        semaphore = (
            asyncio.Semaphore(
                request.max_concurrency
            )
        )

        async def run_task(
            task: ParallelTask,
        ) -> ParallelTaskResult:
            async with semaphore:
                return (
                    await self._execute_task(
                        task,
                        context,
                    )
                )

        task_coroutines = [
            run_task(task)
            for task in (
                request.tasks
            )
        ]

        if request.fail_fast:
            results = (
                await self._execute_fail_fast(
                    task_coroutines
                )
            )

        else:
            responses = (
                await asyncio.gather(
                    *task_coroutines,
                    return_exceptions=True,
                )
            )

            results = []

            for (
                task,
                response,
            ) in zip(
                request.tasks,
                responses,
                strict=False,
            ):
                if isinstance(
                    response,
                    Exception,
                ):
                    results.append(
                        ParallelTaskResult(
                            task_id=(
                                task.id
                            ),
                            status=(
                                ParallelStatus.FAILED
                            ),
                            error=str(
                                response
                            ),
                            completed_at=(
                                datetime.now(
                                    UTC
                                )
                            ),
                        )
                    )

                else:
                    results.append(
                        response
                    )

        successful = len(
            [
                result
                for result in (
                    results
                )
                if (
                    result.status
                    == ParallelStatus.COMPLETED
                )
            ]
        )

        failed = len(
            [
                result
                for result in (
                    results
                )
                if (
                    result.status
                    == ParallelStatus.FAILED
                )
            ]
        )

        cancelled = len(
            [
                result
                for result in (
                    results
                )
                if (
                    result.status
                    == ParallelStatus.CANCELLED
                )
            ]
        )

        status = (
            ParallelStatus.COMPLETED
        )

        if failed > 0 and successful > 0:
            status = (
                ParallelStatus.PARTIAL
            )

        elif failed > 0:
            status = (
                ParallelStatus.FAILED
            )

        completed_at = (
            datetime.now(UTC)
        )

        result = ParallelResult(
            step_id=(
                request.step_id
            ),
            status=status,
            started_at=(
                started_at
            ),
            completed_at=(
                completed_at
            ),
            successful_tasks=(
                successful
            ),
            failed_tasks=failed,
            cancelled_tasks=(
                cancelled
            ),
            results=results,
        )

        context.set_output(
            request.step_id,
            self.serialize_result(
                result
            ),
        )

        logger.info(
            "Workflow parallel step completed",
            extra={
                "step_id": (
                    request.step_id
                ),
                "successful_tasks": (
                    successful
                ),
                "failed_tasks": (
                    failed
                ),
            },
        )

        return result

    """
    =====================================================
    Task Execution
    =====================================================
    """

    async def _execute_task(
        self,
        task: ParallelTask,
        context: ExecutionContext,
    ) -> ParallelTaskResult:
        """
        Execute individual parallel task.
        """

        started_at = (
            datetime.now(UTC)
        )

        logger.debug(
            "Executing parallel task",
            extra={
                "task_id": (
                    task.id
                ),
                "handler": (
                    task.handler
                ),
            },
        )

        handler = (
            self._handlers.get(
                task.handler
            )
        )

        if not handler:
            return ParallelTaskResult(
                task_id=task.id,
                status=(
                    ParallelStatus.FAILED
                ),
                error=(
                    "Handler not registered"
                ),
                started_at=(
                    started_at
                ),
                completed_at=(
                    datetime.now(
                        UTC
                    )
                ),
            )

        attempts = 0

        while True:
            attempts += 1

            try:
                payload = {
                    "task_id": (
                        task.id
                    ),
                    "execution_id": (
                        context.execution_id
                    ),
                    "workflow_id": (
                        context.workflow_id
                    ),
                    "payload": (
                        task.payload
                    ),
                    "variables": (
                        context.variables
                    ),
                    "outputs": (
                        context.outputs
                    ),
                    "metadata": (
                        task.metadata
                    ),
                }

                output = (
                    await asyncio.wait_for(
                        handler(
                            payload
                        ),
                        timeout=(
                            task.timeout_seconds
                        ),
                    )
                )

                return (
                    ParallelTaskResult(
                        task_id=(
                            task.id
                        ),
                        status=(
                            ParallelStatus.COMPLETED
                        ),
                        output=output,
                        attempts=(
                            attempts
                        ),
                        started_at=(
                            started_at
                        ),
                        completed_at=(
                            datetime.now(
                                UTC
                            )
                        ),
                    )
                )

            except asyncio.CancelledError:
                logger.warning(
                    "Parallel task cancelled",
                    extra={
                        "task_id": (
                            task.id
                        )
                    },
                )

                return (
                    ParallelTaskResult(
                        task_id=(
                            task.id
                        ),
                        status=(
                            ParallelStatus.CANCELLED
                        ),
                        attempts=(
                            attempts
                        ),
                        started_at=(
                            started_at
                        ),
                        completed_at=(
                            datetime.now(
                                UTC
                            )
                        ),
                    )
                )

            except Exception as error:
                logger.exception(
                    "Parallel task failed",
                    exc_info=error,
                    extra={
                        "task_id": (
                            task.id
                        ),
                        "attempt": (
                            attempts
                        ),
                    },
                )

                if (
                    attempts
                    > task.retries
                ):
                    return (
                        ParallelTaskResult(
                            task_id=(
                                task.id
                            ),
                            status=(
                                ParallelStatus.FAILED
                            ),
                            error=str(
                                error
                            ),
                            attempts=(
                                attempts
                            ),
                            started_at=(
                                started_at
                            ),
                            completed_at=(
                                datetime.now(
                                    UTC
                                )
                            ),
                        )
                    )

                await asyncio.sleep(
                    min(
                        attempts,
                        5,
                    )
                )

    """
    =====================================================
    Fail Fast
    =====================================================
    """

    async def _execute_fail_fast(
        self,
        tasks: list[
            Awaitable[
                ParallelTaskResult
            ]
        ],
    ) -> list[
        ParallelTaskResult
    ]:
        """
        Execute tasks with fail-fast semantics.
        """

        running = [
            asyncio.create_task(
                task
            )
            for task in tasks
        ]

        results: list[
            ParallelTaskResult
        ] = []

        try:
            for completed in asyncio.as_completed(
                running
            ):
                result = (
                    await completed
                )

                results.append(
                    result
                )

                if (
                    result.status
                    == ParallelStatus.FAILED
                ):
                    logger.warning(
                        "Fail-fast triggered"
                    )

                    for task in (
                        running
                    ):
                        if not (
                            task.done()
                        ):
                            task.cancel()

                    break

        finally:
            await asyncio.gather(
                *running,
                return_exceptions=True,
            )

        return results

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate(
        self,
        request: ParallelRequest,
    ) -> bool:
        """
        Validate parallel request.
        """

        if not (
            request.step_id
        ):
            logger.error(
                "Missing parallel step_id"
            )

            return False

        if not (
            request.tasks
        ):
            logger.error(
                "Parallel tasks missing"
            )

            return False

        if (
            request.max_concurrency
            <= 0
        ):
            logger.error(
                "Invalid concurrency"
            )

            return False

        return True

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: ParallelResult,
    ) -> dict[str, Any]:
        """
        Serialize parallel result.
        """

        return {
            "step_id": (
                result.step_id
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
            "successful_tasks": (
                result.successful_tasks
            ),
            "failed_tasks": (
                result.failed_tasks
            ),
            "cancelled_tasks": (
                result.cancelled_tasks
            ),
            "results": [
                {
                    "task_id": (
                        item.task_id
                    ),
                    "status": (
                        item.status.value
                    ),
                    "output": (
                        item.output
                    ),
                    "error": (
                        item.error
                    ),
                    "attempts": (
                        item.attempts
                    ),
                    "started_at": (
                        item.started_at.isoformat()
                        if item.started_at
                        else None
                    ),
                    "completed_at": (
                        item.completed_at.isoformat()
                        if item.completed_at
                        else None
                    ),
                }
                for item in (
                    result.results
                )
            ],
            "error": (
                result.error
            ),
        }

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build runtime diagnostics.
        """

        return {
            "registered_handlers": list(
                self._handlers.keys()
            ),
            "handler_count": (
                len(
                    self._handlers
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_parallel_step(
) -> ParallelStep:
    """
    Build workflow parallel step.
    """

    return ParallelStep()