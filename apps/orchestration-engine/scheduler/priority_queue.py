"""
=========================================================
Priority Execution Queue
=========================================================
"""

from __future__ import annotations

import asyncio
import heapq
import logging
from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from enum import IntEnum
from typing import Any

from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Priority Levels
=========================================================
"""


class QueuePriority(
    IntEnum,
):
    """
    Execution scheduling priority.
    """

    CRITICAL = 0

    HIGH = 1

    NORMAL = 2

    LOW = 3

    BACKGROUND = 4


"""
=========================================================
Queue Item
=========================================================
"""


@dataclass(order=True, slots=True)
class QueueItem:
    """
    Priority queue item.
    """

    priority: int

    created_at: float

    execution_id: str = field(
        compare=False
    )

    plan: ExecutionPlan = field(
        compare=False
    )

    metadata: dict[
        str,
        Any,
    ] = field(
        default_factory=dict,
        compare=False,
    )

    attempts: int = field(
        default=0,
        compare=False,
    )

    scheduled_at: datetime = field(
        default_factory=lambda: (
            datetime.now(UTC)
        ),
        compare=False,
    )


"""
=========================================================
Priority Queue
=========================================================
"""


class PriorityExecutionQueue:
    """
    Async priority workflow queue.
    """

    def __init__(
        self,
        *,
        max_size: int = 10000,
    ) -> None:
        self._heap: list[
            QueueItem
        ] = []

        self._max_size = (
            max_size
        )

        self._condition = (
            asyncio.Condition()
        )

        self._active: dict[
            str,
            QueueItem,
        ] = {}

        self._completed: set[
            str
        ] = set()

    """
    =====================================================
    Queue Operations
    =====================================================
    """

    async def enqueue(
        self,
        plan: ExecutionPlan,
        *,
        priority: (
            QueuePriority
        ) = (
            QueuePriority.NORMAL
        ),
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Add execution plan to queue.
        """

        async with self._condition:
            if (
                len(self._heap)
                >= self._max_size
            ):
                raise OverflowError(
                    "Priority queue full"
                )

            item = QueueItem(
                priority=int(
                    priority
                ),
                created_at=(
                    datetime.now(
                        UTC
                    ).timestamp()
                ),
                execution_id=(
                    plan.id
                ),
                plan=plan,
                metadata=(
                    metadata or {}
                ),
            )

            heapq.heappush(
                self._heap,
                item,
            )

            logger.info(
                "Enqueued execution",
                extra={
                    "execution_id": (
                        plan.id
                    ),
                    "priority": (
                        priority.name
                    ),
                    "queue_size": (
                        len(
                            self._heap
                        )
                    ),
                },
            )

            self._condition.notify()

    async def dequeue(
        self,
    ) -> QueueItem:
        """
        Retrieve next execution item.
        """

        async with self._condition:
            while not self._heap:
                await self._condition.wait()

            item = heapq.heappop(
                self._heap
            )

            self._active[
                item.execution_id
            ] = item

            logger.info(
                "Dequeued execution",
                extra={
                    "execution_id": (
                        item.execution_id
                    ),
                    "priority": (
                        item.priority
                    ),
                    "queue_size": (
                        len(
                            self._heap
                        )
                    ),
                },
            )

            return item

    async def complete(
        self,
        execution_id: str,
    ) -> None:
        """
        Mark execution completed.
        """

        async with self._condition:
            self._active.pop(
                execution_id,
                None,
            )

            self._completed.add(
                execution_id
            )

            logger.info(
                "Execution completed",
                extra={
                    "execution_id": (
                        execution_id
                    )
                },
            )

    async def retry(
        self,
        execution_id: str,
        *,
        delay_seconds: int = 0,
    ) -> None:
        """
        Requeue active execution.
        """

        async with self._condition:
            item = self._active.pop(
                execution_id,
                None,
            )

            if not item:
                raise ValueError(
                    (
                        "Execution not "
                        "active"
                    )
                )

            item.attempts += 1

            if delay_seconds > 0:
                await asyncio.sleep(
                    delay_seconds
                )

            heapq.heappush(
                self._heap,
                item,
            )

            logger.warning(
                "Requeued execution",
                extra={
                    "execution_id": (
                        execution_id
                    ),
                    "attempts": (
                        item.attempts
                    ),
                },
            )

            self._condition.notify()

    async def reprioritize(
        self,
        execution_id: str,
        priority: (
            QueuePriority
        ),
    ) -> bool:
        """
        Update queued execution priority.
        """

        async with self._condition:
            for index, item in enumerate(
                self._heap
            ):
                if (
                    item.execution_id
                    == execution_id
                ):
                    self._heap[
                        index
                    ].priority = int(
                        priority
                    )

                    heapq.heapify(
                        self._heap
                    )

                    logger.info(
                        "Reprioritized execution",
                        extra={
                            "execution_id": (
                                execution_id
                            ),
                            "priority": (
                                priority.name
                            ),
                        },
                    )

                    return True

            return False

    """
    =====================================================
    Inspection
    =====================================================
    """

    @property
    def size(
        self,
    ) -> int:
        """
        Current queue size.
        """

        return len(
            self._heap
        )

    @property
    def active_count(
        self,
    ) -> int:
        """
        Active execution count.
        """

        return len(
            self._active
        )

    @property
    def completed_count(
        self,
    ) -> int:
        """
        Completed execution count.
        """

        return len(
            self._completed
        )

    def contains(
        self,
        execution_id: str,
    ) -> bool:
        """
        Determine queue presence.
        """

        if (
            execution_id
            in self._active
        ):
            return True

        return any(
            item.execution_id
            == execution_id
            for item in (
                self._heap
            )
        )

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build queue snapshot.
        """

        return {
            "queued": [
                {
                    "execution_id": (
                        item.execution_id
                    ),
                    "priority": (
                        item.priority
                    ),
                    "attempts": (
                        item.attempts
                    ),
                    "scheduled_at": (
                        item.scheduled_at.isoformat()
                    ),
                }
                for item in sorted(
                    self._heap
                )
            ],
            "active": [
                {
                    "execution_id": (
                        item.execution_id
                    ),
                    "priority": (
                        item.priority
                    ),
                    "attempts": (
                        item.attempts
                    ),
                }
                for item in (
                    self._active.values()
                )
            ],
            "completed_count": (
                self.completed_count
            ),
            "queue_size": (
                self.size
            ),
        }

    """
    =====================================================
    Maintenance
    =====================================================
    """

    async def clear(
        self,
    ) -> None:
        """
        Reset queue state.
        """

        async with self._condition:
            self._heap.clear()

            self._active.clear()

            self._completed.clear()

            logger.warning(
                "Priority queue cleared"
            )

    async def purge_completed(
        self,
    ) -> None:
        """
        Clear completed tracking.
        """

        async with self._condition:
            self._completed.clear()

            logger.info(
                "Completed executions purged"
            )


"""
=========================================================
Factory
=========================================================
"""


def create_priority_queue(
) -> PriorityExecutionQueue:
    """
    Build priority queue.
    """

    return PriorityExecutionQueue()