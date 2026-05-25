"""
=========================================================
Distributed Task Scheduler
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from enum import Enum
from typing import Any
from uuid import uuid4

from autocto_orchestration_engine.scheduler.priority_queue import (
    PriorityExecutionQueue,
)
from autocto_orchestration_engine.scheduler.priority_queue import (
    QueueItem,
)
from autocto_orchestration_engine.scheduler.priority_queue import (
    QueuePriority,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ExecutionResult,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Scheduler Status
=========================================================
"""


class SchedulerStatus(
    str,
    Enum,
):
    """
    Scheduler lifecycle states.
    """

    IDLE = "IDLE"

    RUNNING = "RUNNING"

    STOPPED = "STOPPED"

    PAUSED = "PAUSED"


"""
=========================================================
Scheduled Task
=========================================================
"""


@dataclass(slots=True)
class ScheduledTask:
    """
    Scheduled execution task.
    """

    id: str

    execution_id: str

    workflow_id: str

    priority: QueuePriority

    created_at: datetime

    scheduled_for: datetime

    metadata: dict[
        str,
        Any,
    ]

    recurring: bool = False

    interval_seconds: (
        int | None
    ) = None

    last_run_at: (
        datetime | None
    ) = None

    enabled: bool = True


"""
=========================================================
Scheduler Metrics
=========================================================
"""


@dataclass(slots=True)
class SchedulerMetrics:
    """
    Scheduler runtime metrics.
    """

    queued_tasks: int = 0

    active_tasks: int = 0

    completed_tasks: int = 0

    failed_tasks: int = 0

    retried_tasks: int = 0

    scheduler_started_at: (
        datetime | None
    ) = None

    last_tick_at: (
        datetime | None
    ) = None


"""
=========================================================
Execution Dispatcher
=========================================================
"""

ExecutionDispatcher = Callable[
    [ExecutionPlan],
    Awaitable[
        ExecutionResult
    ],
]


"""
=========================================================
Task Scheduler
=========================================================
"""


class TaskScheduler:
    """
    Distributed workflow scheduler.
    """

    def __init__(
        self,
        *,
        dispatcher: (
            ExecutionDispatcher
        ),
        queue: (
            PriorityExecutionQueue
            | None
        ) = None,
        worker_count: int = 5,
        polling_interval: float = 0.25,
    ) -> None:
        self._dispatcher = (
            dispatcher
        )

        self._queue = (
            queue
            or PriorityExecutionQueue()
        )

        self._worker_count = (
            worker_count
        )

        self._polling_interval = (
            polling_interval
        )

        self._status = (
            SchedulerStatus.IDLE
        )

        self._workers: list[
            asyncio.Task[Any]
        ] = []

        self._scheduled_tasks: dict[
            str,
            ScheduledTask,
        ] = {}

        self._metrics = (
            SchedulerMetrics()
        )

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    async def start(
        self,
    ) -> None:
        """
        Start scheduler workers.
        """

        if (
            self._status
            == SchedulerStatus.RUNNING
        ):
            return

        logger.info(
            "Starting task scheduler",
            extra={
                "workers": (
                    self._worker_count
                )
            },
        )

        self._status = (
            SchedulerStatus.RUNNING
        )

        self._metrics.scheduler_started_at = (
            datetime.now(UTC)
        )

        for index in range(
            self._worker_count
        ):
            worker = (
                asyncio.create_task(
                    self._worker_loop(
                        index
                    ),
                    name=(
                        f"scheduler-worker-{index}"
                    ),
                )
            )

            self._workers.append(
                worker
            )

    async def stop(
        self,
    ) -> None:
        """
        Stop scheduler workers.
        """

        if (
            self._status
            == SchedulerStatus.STOPPED
        ):
            return

        logger.warning(
            "Stopping task scheduler"
        )

        self._status = (
            SchedulerStatus.STOPPED
        )

        for worker in (
            self._workers
        ):
            worker.cancel()

        if self._workers:
            await asyncio.gather(
                *self._workers,
                return_exceptions=True,
            )

        self._workers.clear()

    async def pause(
        self,
    ) -> None:
        """
        Pause scheduling.
        """

        self._status = (
            SchedulerStatus.PAUSED
        )

        logger.warning(
            "Scheduler paused"
        )

    async def resume(
        self,
    ) -> None:
        """
        Resume scheduling.
        """

        self._status = (
            SchedulerStatus.RUNNING
        )

        logger.info(
            "Scheduler resumed"
        )

    """
    =====================================================
    Scheduling
    =====================================================
    """

    async def schedule(
        self,
        plan: ExecutionPlan,
        *,
        priority: (
            QueuePriority
        ) = (
            QueuePriority.NORMAL
        ),
        delay_seconds: int = 0,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> str:
        """
        Schedule workflow execution.
        """

        scheduled_for = (
            datetime.now(UTC)
            + timedelta(
                seconds=(
                    delay_seconds
                )
            )
        )

        task = ScheduledTask(
            id=str(
                uuid4()
            ),
            execution_id=(
                plan.id
            ),
            workflow_id=(
                plan.workflow_id
            ),
            priority=priority,
            created_at=(
                datetime.now(UTC)
            ),
            scheduled_for=(
                scheduled_for
            ),
            metadata=(
                metadata or {}
            ),
        )

        self._scheduled_tasks[
            task.id
        ] = task

        logger.info(
            "Scheduled execution",
            extra={
                "execution_id": (
                    plan.id
                ),
                "delay_seconds": (
                    delay_seconds
                ),
                "priority": (
                    priority.name
                ),
            },
        )

        if delay_seconds <= 0:
            await self._queue.enqueue(
                plan,
                priority=priority,
                metadata=metadata,
            )

            self._metrics.queued_tasks += 1

        else:
            asyncio.create_task(
                self._delayed_enqueue(
                    plan,
                    task,
                )
            )

        return task.id

    async def schedule_recurring(
        self,
        plan: ExecutionPlan,
        *,
        interval_seconds: int,
        priority: (
            QueuePriority
        ) = (
            QueuePriority.NORMAL
        ),
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> str:
        """
        Schedule recurring execution.
        """

        task = ScheduledTask(
            id=str(
                uuid4()
            ),
            execution_id=(
                plan.id
            ),
            workflow_id=(
                plan.workflow_id
            ),
            priority=priority,
            created_at=(
                datetime.now(UTC)
            ),
            scheduled_for=(
                datetime.now(UTC)
            ),
            recurring=True,
            interval_seconds=(
                interval_seconds
            ),
            metadata=(
                metadata or {}
            ),
        )

        self._scheduled_tasks[
            task.id
        ] = task

        asyncio.create_task(
            self._recurring_loop(
                plan,
                task,
            )
        )

        logger.info(
            "Scheduled recurring execution",
            extra={
                "execution_id": (
                    plan.id
                ),
                "interval_seconds": (
                    interval_seconds
                ),
            },
        )

        return task.id

    """
    =====================================================
    Worker Loop
    =====================================================
    """

    async def _worker_loop(
        self,
        worker_id: int,
    ) -> None:
        """
        Worker processing loop.
        """

        logger.info(
            "Scheduler worker started",
            extra={
                "worker_id": (
                    worker_id
                )
            },
        )

        while (
            self._status
            != SchedulerStatus.STOPPED
        ):
            try:
                if (
                    self._status
                    == SchedulerStatus.PAUSED
                ):
                    await asyncio.sleep(
                        self._polling_interval
                    )

                    continue

                item = (
                    await self._queue.dequeue()
                )

                self._metrics.active_tasks += 1

                await self._process_item(
                    item
                )

                self._metrics.active_tasks -= 1

                self._metrics.completed_tasks += 1

                self._metrics.last_tick_at = (
                    datetime.now(UTC)
                )

            except asyncio.CancelledError:
                break

            except Exception as error:
                self._metrics.failed_tasks += 1

                logger.exception(
                    "Scheduler worker failure",
                    exc_info=error,
                    extra={
                        "worker_id": (
                            worker_id
                        )
                    },
                )

                await asyncio.sleep(
                    self._polling_interval
                )

    """
    =====================================================
    Execution Processing
    =====================================================
    """

    async def _process_item(
        self,
        item: QueueItem,
    ) -> None:
        """
        Dispatch execution item.
        """

        logger.info(
            "Dispatching execution",
            extra={
                "execution_id": (
                    item.execution_id
                ),
                "priority": (
                    item.priority
                ),
            },
        )

        try:
            result = (
                await self._dispatcher(
                    item.plan
                )
            )

            await self._queue.complete(
                item.execution_id
            )

            logger.info(
                "Execution dispatched successfully",
                extra={
                    "execution_id": (
                        item.execution_id
                    ),
                    "status": (
                        result.status.value
                    ),
                },
            )

        except Exception as error:
            logger.exception(
                "Execution dispatch failure",
                exc_info=error,
                extra={
                    "execution_id": (
                        item.execution_id
                    )
                },
            )

            if item.attempts < 3:
                self._metrics.retried_tasks += 1

                await self._queue.retry(
                    item.execution_id,
                    delay_seconds=(
                        min(
                            2
                            ** item.attempts,
                            30,
                        )
                    ),
                )

            else:
                await self._queue.complete(
                    item.execution_id
                )

    """
    =====================================================
    Delayed Scheduling
    =====================================================
    """

    async def _delayed_enqueue(
        self,
        plan: ExecutionPlan,
        task: ScheduledTask,
    ) -> None:
        """
        Delay queue insertion.
        """

        delay = (
            task.scheduled_for
            - datetime.now(UTC)
        ).total_seconds()

        if delay > 0:
            await asyncio.sleep(
                delay
            )

        if not task.enabled:
            return

        await self._queue.enqueue(
            plan,
            priority=(
                task.priority
            ),
            metadata=(
                task.metadata
            ),
        )

        self._metrics.queued_tasks += 1

    async def _recurring_loop(
        self,
        plan: ExecutionPlan,
        task: ScheduledTask,
    ) -> None:
        """
        Recurring scheduling loop.
        """

        assert (
            task.interval_seconds
            is not None
        )

        while (
            task.enabled
            and self._status
            != SchedulerStatus.STOPPED
        ):
            await self._queue.enqueue(
                plan,
                priority=(
                    task.priority
                ),
                metadata=(
                    task.metadata
                ),
            )

            task.last_run_at = (
                datetime.now(UTC)
            )

            self._metrics.queued_tasks += 1

            await asyncio.sleep(
                task.interval_seconds
            )

    """
    =====================================================
    Task Management
    =====================================================
    """

    def cancel_task(
        self,
        task_id: str,
    ) -> bool:
        """
        Cancel scheduled task.
        """

        task = (
            self._scheduled_tasks.get(
                task_id
            )
        )

        if not task:
            return False

        task.enabled = False

        logger.warning(
            "Cancelled scheduled task",
            extra={
                "task_id": task_id
            },
        )

        return True

    def get_task(
        self,
        task_id: str,
    ) -> (
        ScheduledTask | None
    ):
        """
        Retrieve scheduled task.
        """

        return self._scheduled_tasks.get(
            task_id
        )

    def list_tasks(
        self,
    ) -> list[
        ScheduledTask
    ]:
        """
        Retrieve scheduled tasks.
        """

        return list(
            self._scheduled_tasks.values()
        )

    """
    =====================================================
    Metrics
    =====================================================
    """

    @property
    def metrics(
        self,
    ) -> SchedulerMetrics:
        """
        Retrieve scheduler metrics.
        """

        return self._metrics

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build scheduler snapshot.
        """

        return {
            "status": (
                self._status.value
            ),
            "worker_count": (
                self._worker_count
            ),
            "queue": (
                self._queue.snapshot()
            ),
            "metrics": {
                "queued_tasks": (
                    self._metrics.queued_tasks
                ),
                "active_tasks": (
                    self._metrics.active_tasks
                ),
                "completed_tasks": (
                    self._metrics.completed_tasks
                ),
                "failed_tasks": (
                    self._metrics.failed_tasks
                ),
                "retried_tasks": (
                    self._metrics.retried_tasks
                ),
                "scheduler_started_at": (
                    self._metrics.scheduler_started_at.isoformat()
                    if self._metrics.scheduler_started_at
                    else None
                ),
                "last_tick_at": (
                    self._metrics.last_tick_at.isoformat()
                    if self._metrics.last_tick_at
                    else None
                ),
            },
            "scheduled_tasks": [
                {
                    "id": (
                        task.id
                    ),
                    "execution_id": (
                        task.execution_id
                    ),
                    "workflow_id": (
                        task.workflow_id
                    ),
                    "priority": (
                        task.priority.name
                    ),
                    "scheduled_for": (
                        task.scheduled_for.isoformat()
                    ),
                    "recurring": (
                        task.recurring
                    ),
                    "enabled": (
                        task.enabled
                    ),
                }
                for task in (
                    self._scheduled_tasks.values()
                )
            ],
        }


"""
=========================================================
Factory
=========================================================
"""


def create_scheduler(
    dispatcher: (
        ExecutionDispatcher
    ),
) -> TaskScheduler:
    """
    Build task scheduler.
    """

    return TaskScheduler(
        dispatcher=dispatcher
    )