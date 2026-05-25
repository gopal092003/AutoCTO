"""
=========================================================
LangGraph Orchestration Adapter
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from typing import TypedDict

from langgraph.graph import END
from langgraph.graph import START
from langgraph.graph import StateGraph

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
Graph State
=========================================================
"""


class ExecutionState(
    TypedDict,
):
    """
    LangGraph execution state.
    """

    execution_id: str

    workflow_id: str

    correlation_id: str | None

    context: dict[
        str,
        Any,
    ]

    outputs: dict[
        str,
        Any,
    ]

    completed_steps: list[str]

    failed_steps: list[str]

    step_results: dict[
        str,
        dict[str, Any]
    ]

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Step Handler
=========================================================
"""

StepHandler = Callable[
    [
        ExecutionStep,
        ExecutionState,
    ],
    Awaitable[
        dict[str, Any]
    ],
]


"""
=========================================================
Registered Node
=========================================================
"""


@dataclass(slots=True)
class RegisteredNode:
    """
    LangGraph registered node.
    """

    name: str

    handler: StepHandler

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
LangGraph Adapter
=========================================================
"""


class LangGraphAdapter:
    """
    LangGraph execution adapter.
    """

    def __init__(
        self,
    ) -> None:
        self._registry: dict[
            str,
            RegisteredNode,
        ] = {}

    """
    =====================================================
    Node Registry
    =====================================================
    """

    def register(
        self,
        name: str,
        handler: StepHandler,
        *,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Register executable node.
        """

        self._registry[name] = (
            RegisteredNode(
                name=name,
                handler=handler,
                metadata=(
                    metadata or {}
                ),
            )
        )

        logger.info(
            "Registered LangGraph node",
            extra={
                "node": name
            },
        )

    def has_node(
        self,
        name: str,
    ) -> bool:
        """
        Determine node registration.
        """

        return (
            name
            in self._registry
        )

    """
    =====================================================
    Graph Compilation
    =====================================================
    """

    def compile(
        self,
        plan: ExecutionPlan,
    ):
        """
        Compile workflow execution graph.
        """

        builder = StateGraph(
            ExecutionState
        )

        for step in plan.steps:
            builder.add_node(
                step.id,
                self._build_node(
                    step
                ),
            )

        for step in plan.steps:
            if not (
                step.depends_on
            ):
                builder.add_edge(
                    START,
                    step.id,
                )

            for dependency in (
                step.depends_on
            ):
                builder.add_edge(
                    dependency,
                    step.id,
                )

        terminal_steps = (
            self._terminal_steps(
                plan
            )
        )

        for step_id in (
            terminal_steps
        ):
            builder.add_edge(
                step_id,
                END,
            )

        return builder.compile()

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
            "Executing LangGraph plan",
            extra={
                "execution_id": (
                    plan.id
                ),
                "workflow_id": (
                    plan.workflow_id
                ),
            },
        )

        graph = self.compile(
            plan
        )

        state: ExecutionState = {
            "execution_id": (
                plan.id
            ),
            "workflow_id": (
                plan.workflow_id
            ),
            "correlation_id": (
                plan.correlation_id
            ),
            "context": (
                plan.context
            ),
            "outputs": {},
            "completed_steps": [],
            "failed_steps": [],
            "step_results": {},
            "metadata": (
                plan.metadata
            ),
        }

        plan.start()

        final_state = (
            await graph.ainvoke(
                state
            )
        )

        failed = bool(
            final_state[
                "failed_steps"
            ]
        )

        if failed:
            plan.fail()

        else:
            plan.complete()

        return self._build_result(
            plan,
            final_state,
        )

    """
    =====================================================
    Node Builder
    =====================================================
    """

    def _build_node(
        self,
        step: ExecutionStep,
    ):
        """
        Build LangGraph node wrapper.
        """

        async def node(
            state: ExecutionState,
        ) -> ExecutionState:
            logger.info(
                "Executing graph step",
                extra={
                    "step_id": (
                        step.id
                    ),
                    "handler": (
                        step.handler
                    ),
                },
            )

            handler = (
                self._resolve_handler(
                    step.handler
                )
            )

            step.mark_running()

            try:
                outputs = (
                    await asyncio.wait_for(
                        handler(
                            step,
                            state,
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

                result = (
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

                state[
                    "completed_steps"
                ].append(
                    step.id
                )

                state[
                    "step_results"
                ][
                    step.id
                ] = (
                    result.outputs
                )

                state[
                    "outputs"
                ][
                    step.id
                ] = outputs

                return state

            except Exception as error:
                logger.exception(
                    "Graph step failed",
                    exc_info=error,
                    extra={
                        "step_id": (
                            step.id
                        )
                    },
                )

                if (
                    step.can_retry
                ):
                    step.mark_retrying(
                        str(error)
                    )

                else:
                    step.mark_failed(
                        str(error)
                    )

                state[
                    "failed_steps"
                ].append(
                    step.id
                )

                state[
                    "step_results"
                ][
                    step.id
                ] = {
                    "error": str(
                        error
                    )
                }

                return state

        return node

    """
    =====================================================
    Result Mapping
    =====================================================
    """

    def _build_result(
        self,
        plan: ExecutionPlan,
        state: ExecutionState,
    ) -> ExecutionResult:
        """
        Build domain execution result.
        """

        status = (
            ResultStatus.SUCCESS
        )

        if (
            state[
                "failed_steps"
            ]
        ):
            status = (
                ResultStatus.FAILED
            )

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
                status=status,
                started_at=(
                    plan.started_at
                ),
                completed_at=(
                    plan.completed_at
                ),
                correlation_id=(
                    plan.correlation_id
                ),
                outputs=(
                    state[
                        "outputs"
                    ]
                ),
                context=(
                    state[
                        "context"
                    ]
                ),
                metadata=(
                    state[
                        "metadata"
                    ]
                ),
            )
        )

        for step in plan.steps:
            if (
                step.status
                == StepExecutionStatus.COMPLETED
            ):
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
                        outputs=(
                            step.outputs
                        ),
                    )
                )

            elif (
                step.status
                == StepExecutionStatus.FAILED
            ):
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
                        error=(
                            step.error
                        ),
                    )
                )

        return result

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _resolve_handler(
        self,
        name: str,
    ) -> StepHandler:
        """
        Resolve registered handler.
        """

        if not self.has_node(
            name
        ):
            raise ValueError(
                f"Unknown handler: "
                f"{name}"
            )

        return self._registry[
            name
        ].handler

    def _terminal_steps(
        self,
        plan: ExecutionPlan,
    ) -> list[str]:
        """
        Resolve terminal graph nodes.
        """

        referenced = {
            dependency
            for step in (
                plan.steps
            )
            for dependency in (
                step.depends_on
            )
        }

        return [
            step.id
            for step in (
                plan.steps
            )
            if (
                step.id
                not in referenced
            )
        ]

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
    state: ExecutionState,
) -> dict[str, Any]:
    """
    No-op workflow step.
    """

    await asyncio.sleep(
        0.01
    )

    return {
        "step_id": step.id,
        "status": "ok",
    }


async def transform_handler(
    step: ExecutionStep,
    state: ExecutionState,
) -> dict[str, Any]:
    """
    Simple transformation step.
    """

    payload = (
        step.inputs.get(
            "payload",
            {},
        )
    )

    transformed = {
        "transformed": True,
        "payload": payload,
    }

    return transformed


async def aggregate_handler(
    step: ExecutionStep,
    state: ExecutionState,
) -> dict[str, Any]:
    """
    Aggregate upstream outputs.
    """

    aggregated = {}

    for dependency in (
        step.depends_on
    ):
        aggregated[
            dependency
        ] = state[
            "outputs"
        ].get(
            dependency,
            {},
        )

    return {
        "aggregated": (
            aggregated
        )
    }


"""
=========================================================
Factory
=========================================================
"""


def create_default_adapter(
) -> LangGraphAdapter:
    """
    Build adapter with defaults.
    """

    adapter = (
        LangGraphAdapter()
    )

    adapter.register(
        "noop",
        noop_handler,
    )

    adapter.register(
        "transform",
        transform_handler,
    )

    adapter.register(
        "aggregate",
        aggregate_handler,
    )

    return adapter