"""
=========================================================
Workflow DAG Runner
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from autocto_workflow_engine.runner.execution_context import (
    ExecutionContext,
)
from autocto_workflow_engine.runner.execution_context import (
    create_execution_context,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Node Status
=========================================================
"""


class NodeStatus(
    str,
    Enum,
):
    """
    DAG node lifecycle state.
    """

    PENDING = "PENDING"

    READY = "READY"

    RUNNING = "RUNNING"

    COMPLETED = "COMPLETED"

    FAILED = "FAILED"

    SKIPPED = "SKIPPED"


"""
=========================================================
Workflow Node
=========================================================
"""


@dataclass(slots=True)
class WorkflowNode:
    """
    Executable workflow node.
    """

    id: str

    name: str

    handler: str

    dependencies: list[
        str
    ]

    configuration: dict[
        str,
        Any
    ]

    timeout_seconds: int = 300

    retry_attempts: int = 0

    metadata: dict[
        str,
        Any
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
Node Result
=========================================================
"""


@dataclass(slots=True)
class NodeResult:
    """
    Workflow node execution result.
    """

    node_id: str

    status: NodeStatus

    output: Any = None

    error: (
        str | None
    ) = None

    started_at: (
        datetime | None
    ) = None

    completed_at: (
        datetime | None
    ) = None

    attempts: int = 0


"""
=========================================================
DAG Execution Result
=========================================================
"""


@dataclass(slots=True)
class DAGExecutionResult:
    """
    DAG workflow execution result.
    """

    execution_id: str

    workflow_id: str

    status: str

    started_at: datetime

    completed_at: datetime

    node_results: dict[
        str,
        NodeResult
    ]

    outputs: dict[
        str,
        Any
    ]

    errors: list[
        str
    ]


"""
=========================================================
Workflow DAG Runner
=========================================================
"""


class DAGRunner:
    """
    Concurrent DAG workflow execution engine.
    """

    def __init__(
        self,
    ) -> None:
        self._handlers: dict[
            str,
            Any,
        ] = {}

    """
    =====================================================
    Handler Registration
    =====================================================
    """

    def register_handler(
        self,
        name: str,
        handler: Any,
    ) -> None:
        """
        Register workflow node handler.
        """

        self._handlers[
            name
        ] = handler

        logger.info(
            "Workflow handler registered",
            extra={
                "handler": name
            },
        )

    """
    =====================================================
    DAG Execution
    =====================================================
    """

    async def execute(
        self,
        *,
        workflow_id: str,
        nodes: list[
            WorkflowNode
        ],
        context: (
            ExecutionContext
            | None
        ) = None,
    ) -> DAGExecutionResult:
        """
        Execute workflow DAG.
        """

        execution_id = (
            context.execution_id
            if context
            else str(
                uuid4()
            )
        )

        runtime_context = (
            context
            or create_execution_context(
                execution_id,
                workflow_id,
            )
        )

        logger.info(
            "Starting DAG workflow execution",
            extra={
                "execution_id": (
                    execution_id
                ),
                "workflow_id": (
                    workflow_id
                ),
                "nodes": (
                    len(nodes)
                ),
            },
        )

        started_at = (
            datetime.now(UTC)
        )

        node_map = {
            node.id: node
            for node in nodes
        }

        results: dict[
            str,
            NodeResult,
        ] = {}

        errors: list[
            str
        ] = []

        adjacency = (
            self._build_graph(
                nodes
            )
        )

        in_degree = (
            self._build_in_degree(
                nodes
            )
        )

        ready = [
            node.id
            for node in nodes
            if (
                in_degree[
                    node.id
                ]
                == 0
            )
        ]

        while ready:
            current_batch = list(
                ready
            )

            ready.clear()

            tasks = [
                self._execute_node(
                    node=node_map[
                        node_id
                    ],
                    context=(
                        runtime_context
                    ),
                    results=results,
                )
                for node_id in (
                    current_batch
                )
            ]

            batch_results = (
                await asyncio.gather(
                    *tasks,
                    return_exceptions=True,
                )
            )

            for result in (
                batch_results
            ):
                if isinstance(
                    result,
                    Exception,
                ):
                    errors.append(
                        str(result)
                    )

                    continue

                results[
                    result.node_id
                ] = result

                if (
                    result.status
                    == NodeStatus.FAILED
                ):
                    errors.append(
                        result.error
                        or "Unknown DAG failure"
                    )

                for downstream in (
                    adjacency[
                        result.node_id
                    ]
                ):
                    in_degree[
                        downstream
                    ] -= 1

                    if (
                        in_degree[
                            downstream
                        ]
                        == 0
                    ):
                        dependencies = (
                            node_map[
                                downstream
                            ].dependencies
                        )

                        dependency_failed = any(
                            (
                                results[
                                    dependency
                                ].status
                                == NodeStatus.FAILED
                            )
                            for dependency in (
                                dependencies
                            )
                        )

                        if (
                            dependency_failed
                        ):
                            results[
                                downstream
                            ] = (
                                NodeResult(
                                    node_id=(
                                        downstream
                                    ),
                                    status=(
                                        NodeStatus.SKIPPED
                                    ),
                                    error=(
                                        "Dependency failure"
                                    ),
                                    completed_at=(
                                        datetime.now(
                                            UTC
                                        )
                                    ),
                                )
                            )

                            continue

                        ready.append(
                            downstream
                        )

        completed_at = (
            datetime.now(UTC)
        )

        status = (
            "COMPLETED"
        )

        if errors:
            status = (
                "FAILED"
            )

        logger.info(
            "DAG workflow execution completed",
            extra={
                "execution_id": (
                    execution_id
                ),
                "status": status,
            },
        )

        return DAGExecutionResult(
            execution_id=(
                execution_id
            ),
            workflow_id=(
                workflow_id
            ),
            status=status,
            started_at=(
                started_at
            ),
            completed_at=(
                completed_at
            ),
            node_results=(
                results
            ),
            outputs=(
                runtime_context.outputs
            ),
            errors=errors,
        )

    """
    =====================================================
    Node Execution
    =====================================================
    """

    async def _execute_node(
        self,
        *,
        node: WorkflowNode,
        context: ExecutionContext,
        results: dict[
            str,
            NodeResult
        ],
    ) -> NodeResult:
        """
        Execute workflow node.
        """

        logger.info(
            "Executing DAG node",
            extra={
                "node_id": (
                    node.id
                ),
                "handler": (
                    node.handler
                ),
            },
        )

        started_at = (
            datetime.now(UTC)
        )

        handler = (
            self._handlers.get(
                node.handler
            )
        )

        if not handler:
            return NodeResult(
                node_id=node.id,
                status=(
                    NodeStatus.FAILED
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
                dependency_outputs = {
                    dependency: (
                        context.output(
                            dependency
                        )
                    )
                    for dependency in (
                        node.dependencies
                    )
                }

                payload = {
                    "node_id": (
                        node.id
                    ),
                    "workflow_id": (
                        context.workflow_id
                    ),
                    "execution_id": (
                        context.execution_id
                    ),
                    "configuration": (
                        node.configuration
                    ),
                    "dependencies": (
                        dependency_outputs
                    ),
                    "variables": (
                        context.variables
                    ),
                }

                output = (
                    await asyncio.wait_for(
                        handler(
                            payload
                        ),
                        timeout=(
                            node.timeout_seconds
                        ),
                    )
                )

                context.set_output(
                    node.id,
                    output,
                )

                logger.info(
                    "DAG node completed",
                    extra={
                        "node_id": (
                            node.id
                        )
                    },
                )

                return NodeResult(
                    node_id=node.id,
                    status=(
                        NodeStatus.COMPLETED
                    ),
                    output=output,
                    started_at=(
                        started_at
                    ),
                    completed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    attempts=attempts,
                )

            except Exception as error:
                logger.exception(
                    "DAG node execution failed",
                    exc_info=error,
                    extra={
                        "node_id": (
                            node.id
                        ),
                        "attempt": (
                            attempts
                        ),
                    },
                )

                if (
                    attempts
                    > node.retry_attempts
                ):
                    return NodeResult(
                        node_id=node.id,
                        status=(
                            NodeStatus.FAILED
                        ),
                        error=str(
                            error
                        ),
                        started_at=(
                            started_at
                        ),
                        completed_at=(
                            datetime.now(
                                UTC
                            )
                        ),
                        attempts=attempts,
                    )

                await asyncio.sleep(
                    min(
                        attempts,
                        5,
                    )
                )

    """
    =====================================================
    Graph Utilities
    =====================================================
    """

    def _build_graph(
        self,
        nodes: list[
            WorkflowNode
        ],
    ) -> dict[
        str,
        list[str],
    ]:
        """
        Build DAG adjacency list.
        """

        graph: dict[
            str,
            list[str],
        ] = defaultdict(
            list
        )

        for node in nodes:
            for dependency in (
                node.dependencies
            ):
                graph[
                    dependency
                ].append(
                    node.id
                )

        return graph

    def _build_in_degree(
        self,
        nodes: list[
            WorkflowNode
        ],
    ) -> dict[
        str,
        int,
    ]:
        """
        Build DAG in-degree map.
        """

        degrees: dict[
            str,
            int,
        ] = {}

        for node in nodes:
            degrees[
                node.id
            ] = len(
                node.dependencies
            )

        return degrees

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate(
        self,
        nodes: list[
            WorkflowNode
        ],
    ) -> bool:
        """
        Validate DAG structure.
        """

        node_ids = {
            node.id
            for node in nodes
        }

        for node in nodes:
            for dependency in (
                node.dependencies
            ):
                if (
                    dependency
                    not in node_ids
                ):
                    logger.error(
                        "Missing DAG dependency",
                        extra={
                            "node_id": (
                                node.id
                            ),
                            "dependency": (
                                dependency
                            ),
                        },
                    )

                    return False

        return not (
            self._detect_cycle(
                nodes
            )
        )

    def _detect_cycle(
        self,
        nodes: list[
            WorkflowNode
        ],
    ) -> bool:
        """
        Detect cyclic dependency.
        """

        graph = {
            node.id: (
                node.dependencies
            )
            for node in nodes
        }

        visited: set[
            str
        ] = set()

        active: set[
            str
        ] = set()

        def visit(
            node_id: str,
        ) -> bool:
            if (
                node_id
                in active
            ):
                return True

            if (
                node_id
                in visited
            ):
                return False

            visited.add(
                node_id
            )

            active.add(
                node_id
            )

            for dependency in (
                graph.get(
                    node_id,
                    [],
                )
            ):
                if visit(
                    dependency
                ):
                    return True

            active.remove(
                node_id
            )

            return False

        return any(
            visit(node.id)
            for node in nodes
        )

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


def create_dag_runner(
) -> DAGRunner:
    """
    Build DAG workflow runner.
    """

    return DAGRunner()