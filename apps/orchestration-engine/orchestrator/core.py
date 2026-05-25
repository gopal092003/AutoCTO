"""
=========================================================
AutoCTO Orchestrator Core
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
from typing import Any
from uuid import uuid4

from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    AgentTask,
)
from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    AgentTaskStatus,
)
from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    CoordinationPlan,
)
from autocto_orchestration_engine.src.domain.coordination.AgentCoordination import (
    CoordinationStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStatus,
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
Execution Handler
=========================================================
"""

ExecutionHandler = Callable[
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
Registered Handler
=========================================================
"""


@dataclass(slots=True)
class RegisteredHandler:
    """
    Registered orchestration handler.
    """

    name: str

    handler: ExecutionHandler

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Orchestrator Core
=========================================================
"""


class OrchestratorCore:
    """
    Workflow orchestration runtime.
    """

    def __init__(
        self,
        *,
        concurrency_limit: int = 10,
    ) -> None:
        self._handlers: dict[
            str,
            RegisteredHandler,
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
    Handler Registry
    =====================================================
    """

    def register_handler(
        self,
        name: str,
        handler: ExecutionHandler,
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
            RegisteredHandler(
                name=name,
                handler=handler,
                metadata=(
                    metadata or {}
                ),
            )
        )

        logger.info(
            "Registered handler",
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
    Execution
    =====================================================
    """

    async def execute(
        self,
        plan: ExecutionPlan,
    ) -> ExecutionResult:
        """
        Execute workflow plan.
        """

        logger.info(
            "Starting orchestration",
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
            while True:
                ready_steps = (
                    plan.ready_steps()
                )

                if not ready_steps:
                    break

                await asyncio.gather(
                    *[
                        self._execute_step(
                            plan,
                            step,
                            result,
                        )
                        for step in (
                            ready_steps
                        )
                    ]
                )

                if (
                    plan.failed_steps
                    > 0
                ):
                    plan.fail()

                    result.status = (
                        ResultStatus.FAILED
                    )

                    break

            if (
                plan.status
                != ExecutionStatus.FAILED
            ):
                plan.complete()

                result.status = (
                    ResultStatus.SUCCESS
                )

            result.completed_at = (
                datetime.now(UTC)
            )

            result.merge_outputs()

            logger.info(
                "Execution completed",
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
                "Execution failed",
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
    Step Execution
    =====================================================
    """

    async def _execute_step(
        self,
        plan: ExecutionPlan,
        step: ExecutionStep,
        result: ExecutionResult,
    ) -> None:
        """
        Execute single workflow step.
        """

        async with self._semaphore:
            logger.info(
                "Executing step",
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
                step.mark_failed(
                    (
                        "Missing handler: "
                        f"{step.handler}"
                    )
                )

                return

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
                        duration_ms=self._duration_ms(
                            step
                        ),
                        attempts=(
                            step.attempts
                        ),
                        outputs=outputs,
                    )
                )

            except Exception as error:
                logger.exception(
                    "Step execution failed",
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

                    await self._execute_step(
                        plan,
                        step,
                        result,
                    )

                    return

                step.mark_failed(
                    str(error)
                )

                result.add_step_result(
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
                        duration_ms=self._duration_ms(
                            step
                        ),
                        attempts=(
                            step.attempts
                        ),
                        error=str(
                            error
                        ),
                    )
                )

    """
    =====================================================
    Coordination
    =====================================================
    """

    async def coordinate_agents(
        self,
        plan: CoordinationPlan,
    ) -> CoordinationPlan:
        """
        Execute coordinated tasks.
        """

        logger.info(
            "Starting agent coordination",
            extra={
                "coordination_id": (
                    plan.id
                )
            },
        )

        plan.start()

        while True:
            plan.assign_tasks()

            runnable = (
                plan.runnable_tasks()
            )

            if not runnable:
                break

            await asyncio.gather(
                *[
                    self._run_agent_task(
                        plan,
                        task,
                    )
                    for task in runnable
                ]
            )

            if (
                plan.failed_tasks
                > 0
            ):
                plan.fail()

                return plan

        plan.complete()

        return plan

    async def _run_agent_task(
        self,
        plan: CoordinationPlan,
        task: AgentTask,
    ) -> None:
        """
        Execute coordinated agent task.
        """

        task.start()

        try:
            await asyncio.sleep(
                0.05
            )

            task.complete(
                {
                    "task_id": (
                        task.id
                    ),
                    "completed": True,
                }
            )

            if (
                task.assigned_agent_id
            ):
                agent = (
                    plan.get_agent(
                        task.assigned_agent_id
                    )
                )

                agent.release_task()

        except Exception as error:
            logger.exception(
                "Agent task failed",
                exc_info=error,
            )

            task.fail(
                str(error)
            )

    """
    =====================================================
    Factories
    =====================================================
    """

    def create_execution_plan(
        self,
        *,
        workflow_id: str,
        triggered_by_id: str,
        steps: list[
            ExecutionStep
        ],
        input_data: (
            dict[str, Any]
            | None
        ) = None,
        context: (
            dict[str, Any]
            | None
        ) = None,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> ExecutionPlan:
        """
        Build execution plan.
        """

        return ExecutionPlan(
            id=str(
                uuid4()
            ),
            workflow_id=workflow_id,
            triggered_by_id=(
                triggered_by_id
            ),
            steps=steps,
            input_data=(
                input_data
                or {}
            ),
            context=(
                context or {}
            ),
            metadata=(
                metadata or {}
            ),
        )

    def create_coordination_plan(
        self,
        *,
        workflow_id: str,
        execution_id: str,
        tasks: list[
            AgentTask
        ],
    ) -> CoordinationPlan:
        """
        Build coordination plan.
        """

        return CoordinationPlan(
            id=str(
                uuid4()
            ),
            workflow_id=workflow_id,
            execution_id=(
                execution_id
            ),
            tasks=tasks,
            status=(
                CoordinationStatus.PENDING
            ),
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
Default Handlers
=========================================================
"""


async def noop_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    No-op handler.
    """

    await asyncio.sleep(
        0.01
    )

    return {
        "status": "ok",
        "step_id": step.id,
    }


async def echo_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Echo workflow inputs.
    """

    return {
        "inputs": (
            step.inputs
        ),
        "context": context,
    }


async def transform_handler(
    step: ExecutionStep,
    context: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Transform payload.
    """

    payload = (
        step.inputs.get(
            "payload",
            {},
        )
    )

    return {
        "transformed": True,
        "payload": payload,
        "timestamp": (
            datetime.now(
                UTC
            ).isoformat()
        ),
    }


"""
=========================================================
Factory
=========================================================
"""


def create_orchestrator(
) -> OrchestratorCore:
    """
    Build orchestrator runtime.
    """

    orchestrator = (
        OrchestratorCore()
    )

    orchestrator.register_handler(
        "noop",
        noop_handler,
    )

    orchestrator.register_handler(
        "echo",
        echo_handler,
    )

    orchestrator.register_handler(
        "transform",
        transform_handler,
    )

    return orchestrator