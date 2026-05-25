"""
=========================================================
AutoCTO Multi-Agent Coordinator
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
from uuid import uuid4

from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    AgentCapability,
)
from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    AgentTask,
)
from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    AgentTaskStatus,
)
from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    AgentWorker,
)
from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    CoordinationPlan,
)
from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    CoordinationStatus,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Agent Executor
=========================================================
"""

AgentExecutor = Callable[
    [
        AgentTask,
        AgentWorker,
        dict[str, Any],
    ],
    Awaitable[
        dict[str, Any]
    ],
]


"""
=========================================================
Registered Executor
=========================================================
"""


@dataclass(slots=True)
class RegisteredExecutor:
    """
    Registered agent capability executor.
    """

    capability: str

    executor: AgentExecutor

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Coordination Metrics
=========================================================
"""


@dataclass(slots=True)
class CoordinationMetrics:
    """
    Runtime coordination metrics.
    """

    total_tasks: int = 0

    completed_tasks: int = 0

    failed_tasks: int = 0

    running_tasks: int = 0

    queued_tasks: int = 0

    average_duration_ms: (
        float
    ) = 0.0

    started_at: (
        datetime | None
    ) = None

    completed_at: (
        datetime | None
    ) = None


"""
=========================================================
Coordinator
=========================================================
"""


class Coordinator:
    """
    Multi-agent coordination runtime.
    """

    def __init__(
        self,
        *,
        concurrency_limit: int = 25,
    ) -> None:
        self._executors: dict[
            str,
            RegisteredExecutor,
        ] = {}

        self._agents: dict[
            str,
            AgentWorker,
        ] = {}

        self._concurrency_limit = (
            concurrency_limit
        )

        self._semaphore = (
            asyncio.Semaphore(
                concurrency_limit
            )
        )

    """
    =====================================================
    Agent Registry
    =====================================================
    """

    def register_agent(
        self,
        agent: AgentWorker,
    ) -> None:
        """
        Register available agent.
        """

        self._agents[
            agent.id
        ] = agent

        logger.info(
            "Registered agent",
            extra={
                "agent_id": (
                    agent.id
                ),
                "role": (
                    agent.role
                ),
            },
        )

    def unregister_agent(
        self,
        agent_id: str,
    ) -> None:
        """
        Remove registered agent.
        """

        self._agents.pop(
            agent_id,
            None,
        )

    @property
    def agents(
        self,
    ) -> list[AgentWorker]:
        """
        Retrieve registered agents.
        """

        return list(
            self._agents.values()
        )

    """
    =====================================================
    Executor Registry
    =====================================================
    """

    def register_executor(
        self,
        capability: str,
        executor: AgentExecutor,
        *,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Register capability executor.
        """

        self._executors[
            capability
        ] = RegisteredExecutor(
            capability=capability,
            executor=executor,
            metadata=(
                metadata or {}
            ),
        )

        logger.info(
            "Registered executor",
            extra={
                "capability": (
                    capability
                )
            },
        )

    def has_executor(
        self,
        capability: str,
    ) -> bool:
        """
        Determine executor availability.
        """

        return (
            capability
            in self._executors
        )

    """
    =====================================================
    Coordination
    =====================================================
    """

    async def coordinate(
        self,
        plan: CoordinationPlan,
    ) -> CoordinationPlan:
        """
        Execute coordination plan.
        """

        logger.info(
            "Starting coordination",
            extra={
                "coordination_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
            },
        )

        metrics = (
            CoordinationMetrics(
                total_tasks=len(
                    plan.tasks
                ),
                started_at=(
                    datetime.now(UTC)
                ),
            )
        )

        plan.start()

        try:
            while True:
                self._assign_tasks(
                    plan
                )

                runnable = (
                    self._runnable_tasks(
                        plan
                    )
                )

                if not runnable:
                    break

                metrics.running_tasks = (
                    len(runnable)
                )

                await asyncio.gather(
                    *[
                        self._execute_task(
                            plan,
                            task,
                        )
                        for task in (
                            runnable
                        )
                    ]
                )

                self._refresh_metrics(
                    metrics,
                    plan,
                )

                if (
                    metrics.failed_tasks
                    > 0
                ):
                    plan.fail()

                    logger.warning(
                        "Coordination failed",
                        extra={
                            "coordination_id": (
                                plan.id
                            )
                        },
                    )

                    return plan

            plan.complete()

            metrics.completed_at = (
                datetime.now(UTC)
            )

            logger.info(
                "Coordination completed",
                extra={
                    "coordination_id": (
                        plan.id
                    ),
                    "completed_tasks": (
                        metrics.completed_tasks
                    ),
                },
            )

            return plan

        except Exception as error:
            logger.exception(
                "Coordination runtime failure",
                exc_info=error,
            )

            plan.fail()

            raise

    """
    =====================================================
    Task Assignment
    =====================================================
    """

    def _assign_tasks(
        self,
        plan: CoordinationPlan,
    ) -> None:
        """
        Assign queued tasks to agents.
        """

        for task in plan.tasks:
            if (
                task.status
                != AgentTaskStatus.QUEUED
            ):
                continue

            if not (
                self._dependencies_satisfied(
                    plan,
                    task,
                )
            ):
                continue

            agent = (
                self._select_agent(
                    task.capability
                )
            )

            if not agent:
                logger.warning(
                    "No available agent",
                    extra={
                        "task_id": (
                            task.id
                        ),
                        "capability": (
                            task.capability
                        ),
                    },
                )

                continue

            task.assign(
                agent.id
            )

            agent.assign_task()

            logger.info(
                "Assigned task",
                extra={
                    "task_id": (
                        task.id
                    ),
                    "agent_id": (
                        agent.id
                    ),
                },
            )

    def _select_agent(
        self,
        capability: str,
    ) -> (
        AgentWorker | None
    ):
        """
        Select best-fit agent.
        """

        candidates = [
            agent
            for agent in (
                self.agents
            )
            if (
                agent.available
                and agent.supports(
                    capability
                )
            )
        ]

        if not candidates:
            return None

        candidates.sort(
            key=lambda item: (
                item.active_tasks,
                -item.max_concurrency,
            )
        )

        return candidates[0]

    """
    =====================================================
    Task Execution
    =====================================================
    """

    async def _execute_task(
        self,
        plan: CoordinationPlan,
        task: AgentTask,
    ) -> None:
        """
        Execute coordinated task.
        """

        async with self._semaphore:
            if not (
                task.assigned_agent_id
            ):
                task.fail(
                    "Task missing agent assignment"
                )

                return

            agent = (
                plan.get_agent(
                    task.assigned_agent_id
                )
            )

            if not self.has_executor(
                task.capability
            ):
                task.fail(
                    (
                        "Missing executor "
                        f"for capability "
                        f"{task.capability}"
                    )
                )

                agent.release_task()

                return

            executor = (
                self._executors[
                    task.capability
                ].executor
            )

            logger.info(
                "Executing coordinated task",
                extra={
                    "task_id": (
                        task.id
                    ),
                    "agent_id": (
                        agent.id
                    ),
                    "capability": (
                        task.capability
                    ),
                },
            )

            task.start()

            try:
                result = (
                    await executor(
                        task,
                        agent,
                        {
                            "coordination_id": (
                                plan.id
                            ),
                            "workflow_id": (
                                plan.workflow_id
                            ),
                            "execution_id": (
                                plan.execution_id
                            ),
                        },
                    )
                )

                task.complete(
                    result
                )

            except Exception as error:
                logger.exception(
                    "Task execution failure",
                    exc_info=error,
                    extra={
                        "task_id": (
                            task.id
                        )
                    },
                )

                task.fail(
                    str(error)
                )

            finally:
                agent.release_task()

    """
    =====================================================
    Scheduling
    =====================================================
    """

    def _runnable_tasks(
        self,
        plan: CoordinationPlan,
    ) -> list[AgentTask]:
        """
        Retrieve runnable tasks.
        """

        return [
            task
            for task in (
                plan.tasks
            )
            if (
                task.status
                == AgentTaskStatus.ASSIGNED
            )
            and self._dependencies_satisfied(
                plan,
                task,
            )
        ]

    def _dependencies_satisfied(
        self,
        plan: CoordinationPlan,
        task: AgentTask,
    ) -> bool:
        """
        Determine dependency readiness.
        """

        for dependency in (
            task.dependencies
        ):
            dependency_task = (
                plan.get_task(
                    dependency
                )
            )

            if (
                dependency_task.status
                != AgentTaskStatus.COMPLETED
            ):
                return False

        return True

    """
    =====================================================
    Metrics
    =====================================================
    """

    def _refresh_metrics(
        self,
        metrics: (
            CoordinationMetrics
        ),
        plan: CoordinationPlan,
    ) -> None:
        """
        Refresh coordination metrics.
        """

        metrics.completed_tasks = (
            len(
                [
                    task
                    for task in (
                        plan.tasks
                    )
                    if (
                        task.status
                        == AgentTaskStatus.COMPLETED
                    )
                ]
            )
        )

        metrics.failed_tasks = (
            len(
                [
                    task
                    for task in (
                        plan.tasks
                    )
                    if (
                        task.status
                        == AgentTaskStatus.FAILED
                    )
                ]
            )
        )

        metrics.running_tasks = (
            len(
                [
                    task
                    for task in (
                        plan.tasks
                    )
                    if (
                        task.status
                        == AgentTaskStatus.RUNNING
                    )
                ]
            )
        )

        metrics.queued_tasks = (
            len(
                [
                    task
                    for task in (
                        plan.tasks
                    )
                    if (
                        task.status
                        == AgentTaskStatus.QUEUED
                    )
                ]
            )
        )

        durations = []

        for task in plan.tasks:
            if (
                task.started_at
                and task.completed_at
            ):
                durations.append(
                    int(
                        (
                            task.completed_at
                            - task.started_at
                        ).total_seconds()
                        * 1000
                    )
                )

        if durations:
            metrics.average_duration_ms = (
                round(
                    sum(
                        durations
                    )
                    / len(
                        durations
                    ),
                    2,
                )
            )

    """
    =====================================================
    Factories
    =====================================================
    """

    def create_plan(
        self,
        *,
        workflow_id: str,
        execution_id: str,
        tasks: list[
            AgentTask
        ],
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> CoordinationPlan:
        """
        Build coordination plan.
        """

        plan = CoordinationPlan(
            id=str(
                uuid4()
            ),
            workflow_id=workflow_id,
            execution_id=(
                execution_id
            ),
            tasks=tasks,
            agents=self.agents,
            metadata=(
                metadata or {}
            ),
            status=(
                CoordinationStatus.PENDING
            ),
        )

        return plan

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def capability_matrix(
        self,
    ) -> dict[
        str,
        list[str],
    ]:
        """
        Build capability routing map.
        """

        matrix: dict[
            str,
            list[str],
        ] = defaultdict(
            list
        )

        for agent in (
            self.agents
        ):
            for capability in (
                agent.capabilities
            ):
                if capability.enabled:
                    matrix[
                        capability.name
                    ].append(
                        agent.id
                    )

        return dict(
            matrix
        )


"""
=========================================================
Default Executors
=========================================================
"""


async def planning_executor(
    task: AgentTask,
    agent: AgentWorker,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Planning executor.
    """

    await asyncio.sleep(
        0.05
    )

    return {
        "agent_id": (
            agent.id
        ),
        "task_id": (
            task.id
        ),
        "planned": True,
        "timestamp": (
            datetime.now(
                UTC
            ).isoformat()
        ),
    }


async def coding_executor(
    task: AgentTask,
    agent: AgentWorker,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Coding executor.
    """

    await asyncio.sleep(
        0.1
    )

    return {
        "agent_id": (
            agent.id
        ),
        "generated_files": [
            "main.py",
            "README.md",
        ],
        "status": "generated",
    }


async def review_executor(
    task: AgentTask,
    agent: AgentWorker,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Review executor.
    """

    await asyncio.sleep(
        0.03
    )

    return {
        "agent_id": (
            agent.id
        ),
        "approved": True,
        "issues_found": 0,
    }


"""
=========================================================
Factory
=========================================================
"""


def create_default_coordinator(
) -> Coordinator:
    """
    Build coordinator with defaults.
    """

    coordinator = Coordinator()

    coordinator.register_executor(
        "planning",
        planning_executor,
    )

    coordinator.register_executor(
        "coding",
        coding_executor,
    )

    coordinator.register_executor(
        "review",
        review_executor,
    )

    planner = AgentWorker(
        id="agent-planner",
        name="Planner",
        role="planner",
        provider="openai",
        model="gpt-5.5",
        capabilities=[
            AgentCapability(
                name="planning",
                category=(
                    "workflow"
                ),
                description=(
                    "Workflow planning"
                ),
            )
        ],
        max_concurrency=3,
    )

    coder = AgentWorker(
        id="agent-coder",
        name="Coder",
        role="engineer",
        provider="openai",
        model="gpt-5.5",
        capabilities=[
            AgentCapability(
                name="coding",
                category="engineering",
                description=(
                    "Code generation"
                ),
            )
        ],
        max_concurrency=5,
    )

    reviewer = AgentWorker(
        id="agent-reviewer",
        name="Reviewer",
        role="reviewer",
        provider="openai",
        model="gpt-5.5",
        capabilities=[
            AgentCapability(
                name="review",
                category="quality",
                description=(
                    "Code review"
                ),
            )
        ],
        max_concurrency=2,
    )

    coordinator.register_agent(
        planner
    )

    coordinator.register_agent(
        coder
    )

    coordinator.register_agent(
        reviewer
    )

    return coordinator