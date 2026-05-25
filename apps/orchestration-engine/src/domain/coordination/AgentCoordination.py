"""
=========================================================
Agent Coordination Domain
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
Coordination Status
=========================================================
"""


class CoordinationStatus(
    str,
    Enum,
):
    """
    Agent coordination lifecycle states.
    """

    PENDING = "PENDING"

    PLANNING = "PLANNING"

    ASSIGNING = "ASSIGNING"

    RUNNING = "RUNNING"

    COMPLETED = "COMPLETED"

    FAILED = "FAILED"

    CANCELLED = "CANCELLED"


class AgentTaskStatus(
    str,
    Enum,
):
    """
    Agent task states.
    """

    QUEUED = "QUEUED"

    ASSIGNED = "ASSIGNED"

    RUNNING = "RUNNING"

    COMPLETED = "COMPLETED"

    FAILED = "FAILED"

    BLOCKED = "BLOCKED"

    SKIPPED = "SKIPPED"


"""
=========================================================
Agent Capability
=========================================================
"""


@dataclass(slots=True)
class AgentCapability:
    """
    Agent capability definition.
    """

    name: str

    category: str

    description: str

    enabled: bool = True

    metadata: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )


"""
=========================================================
Agent Worker
=========================================================
"""


@dataclass(slots=True)
class AgentWorker:
    """
    Coordinated agent participant.
    """

    id: str

    name: str

    role: str

    provider: str

    model: str

    capabilities: list[
        AgentCapability
    ] = field(
        default_factory=list
    )

    metadata: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    max_concurrency: int = 1

    active_tasks: int = 0

    enabled: bool = True

    """
    =====================================================
    Capability Matching
    =====================================================
    """

    def supports(
        self,
        capability: str,
    ) -> bool:
        """
        Determine capability support.
        """

        return any(
            (
                item.enabled
                and item.name
                == capability
            )
            for item in (
                self.capabilities
            )
        )

    @property
    def available(
        self,
    ) -> bool:
        """
        Determine scheduling availability.
        """

        return (
            self.enabled
            and self.active_tasks
            < self.max_concurrency
        )

    def assign_task(
        self,
    ) -> None:
        """
        Increment active tasks.
        """

        self.active_tasks += 1

    def release_task(
        self,
    ) -> None:
        """
        Release active task slot.
        """

        self.active_tasks = max(
            self.active_tasks - 1,
            0,
        )


"""
=========================================================
Agent Task
=========================================================
"""


@dataclass(slots=True)
class AgentTask:
    """
    Coordinated execution task.
    """

    id: str

    name: str

    description: str

    capability: str

    payload: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    dependencies: list[str] = (
        field(
            default_factory=list
        )
    )

    metadata: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    assigned_agent_id: (
        str | None
    ) = None

    status: AgentTaskStatus = (
        AgentTaskStatus.QUEUED
    )

    result: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    error: str | None = None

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

    def assign(
        self,
        agent_id: str,
    ) -> None:
        """
        Assign task to agent.
        """

        self.assigned_agent_id = (
            agent_id
        )

        self.status = (
            AgentTaskStatus.ASSIGNED
        )

    def start(
        self,
    ) -> None:
        """
        Start execution.
        """

        self.status = (
            AgentTaskStatus.RUNNING
        )

        self.started_at = (
            datetime.now(UTC)
        )

    def complete(
        self,
        result: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Complete task.
        """

        self.status = (
            AgentTaskStatus.COMPLETED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

        if result:
            self.result = result

    def fail(
        self,
        error: str,
    ) -> None:
        """
        Mark task failed.
        """

        self.status = (
            AgentTaskStatus.FAILED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

        self.error = error

    """
    =====================================================
    Scheduling
    =====================================================
    """

    @property
    def ready(
        self,
    ) -> bool:
        """
        Determine readiness.
        """

        return (
            self.status
            in {
                AgentTaskStatus.QUEUED,
                AgentTaskStatus.ASSIGNED,
            }
        )


"""
=========================================================
Coordination Plan
=========================================================
"""


@dataclass(slots=True)
class CoordinationPlan:
    """
    Multi-agent coordination plan.
    """

    id: str

    workflow_id: str

    execution_id: str

    tasks: list[
        AgentTask
    ] = field(
        default_factory=list
    )

    agents: list[
        AgentWorker
    ] = field(
        default_factory=list
    )

    metadata: dict[
        str,
        Any,
    ] = field(
        default_factory=dict
    )

    status: CoordinationStatus = (
        CoordinationStatus.PENDING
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
        Start coordination.
        """

        self.status = (
            CoordinationStatus.RUNNING
        )

        self.started_at = (
            datetime.now(UTC)
        )

    def complete(
        self,
    ) -> None:
        """
        Complete coordination.
        """

        self.status = (
            CoordinationStatus.COMPLETED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

    def fail(
        self,
    ) -> None:
        """
        Fail coordination.
        """

        self.status = (
            CoordinationStatus.FAILED
        )

        self.completed_at = (
            datetime.now(UTC)
        )

    """
    =====================================================
    Task Resolution
    =====================================================
    """

    @property
    def task_map(
        self,
    ) -> dict[
        str,
        AgentTask,
    ]:
        """
        Resolve tasks by ID.
        """

        return {
            task.id: task
            for task in self.tasks
        }

    @property
    def agent_map(
        self,
    ) -> dict[
        str,
        AgentWorker,
    ]:
        """
        Resolve agents by ID.
        """

        return {
            agent.id: agent
            for agent in self.agents
        }

    def get_task(
        self,
        task_id: str,
    ) -> AgentTask:
        """
        Retrieve task.
        """

        try:
            return self.task_map[
                task_id
            ]

        except KeyError as error:
            raise ValueError(
                f"Unknown task: "
                f"{task_id}"
            ) from error

    def get_agent(
        self,
        agent_id: str,
    ) -> AgentWorker:
        """
        Retrieve agent.
        """

        try:
            return self.agent_map[
                agent_id
            ]

        except KeyError as error:
            raise ValueError(
                f"Unknown agent: "
                f"{agent_id}"
            ) from error

    """
    =====================================================
    Assignment
    =====================================================
    """

    def assign_tasks(
        self,
    ) -> None:
        """
        Auto-assign queued tasks.
        """

        for task in self.tasks:
            if (
                task.status
                != AgentTaskStatus.QUEUED
            ):
                continue

            if not self._dependencies_satisfied(
                task
            ):
                continue

            agent = (
                self._find_available_agent(
                    task.capability
                )
            )

            if not agent:
                continue

            task.assign(
                agent.id
            )

            agent.assign_task()

    def _find_available_agent(
        self,
        capability: str,
    ) -> (
        AgentWorker | None
    ):
        """
        Find suitable agent.
        """

        for agent in (
            self.agents
        ):
            if (
                agent.available
                and agent.supports(
                    capability
                )
            ):
                return agent

        return None

    def _dependencies_satisfied(
        self,
        task: AgentTask,
    ) -> bool:
        """
        Check task dependencies.
        """

        for dependency in (
            task.dependencies
        ):
            dependency_task = (
                self.get_task(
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
    Ready Tasks
    =====================================================
    """

    def runnable_tasks(
        self,
    ) -> list[AgentTask]:
        """
        Retrieve runnable tasks.
        """

        runnable: list[
            AgentTask
        ] = []

        for task in self.tasks:
            if (
                task.status
                != AgentTaskStatus.ASSIGNED
            ):
                continue

            if self._dependencies_satisfied(
                task
            ):
                runnable.append(
                    task
                )

        return runnable

    """
    =====================================================
    Aggregates
    =====================================================
    """

    @property
    def completed_tasks(
        self,
    ) -> int:
        """
        Completed task count.
        """

        return len(
            [
                task
                for task in self.tasks
                if (
                    task.status
                    == AgentTaskStatus.COMPLETED
                )
            ]
        )

    @property
    def failed_tasks(
        self,
    ) -> int:
        """
        Failed task count.
        """

        return len(
            [
                task
                for task in self.tasks
                if (
                    task.status
                    == AgentTaskStatus.FAILED
                )
            ]
        )

    @property
    def progress_percent(
        self,
    ) -> float:
        """
        Coordination completion percentage.
        """

        if not self.tasks:
            return 0.0

        return round(
            (
                self.completed_tasks
                / len(self.tasks)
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
        Aggregate coordination outputs.
        """

        return {
            task.id: task.result
            for task in self.tasks
            if task.result
        }