"""
=========================================================
Workflow Engine Entry Point
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
import signal
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import uvicorn
import yaml
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi import status

from autocto_workflow_engine.conditions.evaluator import (
    ConditionEvaluator,
)
from autocto_workflow_engine.conditions.expressions import (
    ExpressionEngine,
)
from autocto_workflow_engine.runner.dag_runner import (
    DAGRunner,
)
from autocto_workflow_engine.runner.dag_runner import (
    WorkflowNode,
)
from autocto_workflow_engine.runner.execution_context import (
    ExecutionContext,
)
from autocto_workflow_engine.runner.execution_context import (
    create_execution_context,
)
from autocto_workflow_engine.steps.agent_call import (
    AgentCallRequest,
)
from autocto_workflow_engine.steps.agent_call import (
    AgentCallStep,
)
from autocto_workflow_engine.steps.branch import (
    BranchCondition,
)
from autocto_workflow_engine.steps.branch import (
    BranchOperator,
)
from autocto_workflow_engine.steps.branch import (
    BranchRequest,
)
from autocto_workflow_engine.steps.branch import (
    BranchStep,
)
from autocto_workflow_engine.steps.parallel import (
    ParallelRequest,
)
from autocto_workflow_engine.steps.parallel import (
    ParallelStep,
)
from autocto_workflow_engine.steps.parallel import (
    ParallelTask,
)
from autocto_workflow_engine.steps.wait import (
    WaitRequest,
)
from autocto_workflow_engine.steps.wait import (
    WaitStep,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s "
        "%(levelname)s "
        "%(name)s "
        "%(message)s"
    ),
)

logger = logging.getLogger(
    __name__
)


"""
=========================================================
Application State
=========================================================
"""


class ApplicationState:
    """
    Shared workflow runtime state.
    """

    def __init__(
        self,
    ) -> None:
        self.dag_runner = (
            DAGRunner()
        )

        self.agent_step = (
            AgentCallStep()
        )

        self.wait_step = (
            WaitStep()
        )

        self.branch_step = (
            BranchStep()
        )

        self.parallel_step = (
            ParallelStep()
        )

        self.conditions = (
            ConditionEvaluator()
        )

        self.expressions = (
            ExpressionEngine()
        )

        self.active_contexts: dict[
            str,
            ExecutionContext,
        ] = {}

        self.templates: dict[
            str,
            dict[str, Any],
        ] = {}

    """
    =====================================================
    Templates
    =====================================================
    """

    def load_templates(
        self,
        directory: str,
    ) -> None:
        """
        Load workflow templates.
        """

        template_path = Path(
            directory
        )

        if not (
            template_path.exists()
        ):
            logger.warning(
                "Workflow template directory missing",
                extra={
                    "directory": (
                        directory
                    )
                },
            )

            return

        for file in (
            template_path.glob(
                "*.yaml"
            )
        ):
            with file.open(
                "r",
                encoding="utf-8",
            ) as handle:
                data = yaml.safe_load(
                    handle
                )

            workflow = data.get(
                "workflow",
                {},
            )

            workflow_id = (
                workflow.get(
                    "id"
                )
            )

            if workflow_id:
                self.templates[
                    workflow_id
                ] = data

                logger.info(
                    "Workflow template loaded",
                    extra={
                        "workflow_id": (
                            workflow_id
                        )
                    },
                )


state = (
    ApplicationState()
)


"""
=========================================================
Lifecycle
=========================================================
"""


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    """
    FastAPI lifespan manager.
    """

    logger.info(
        "Starting workflow engine"
    )

    state.load_templates(
        "templates"
    )

    shutdown_event = (
        asyncio.Event()
    )

    def _shutdown(
        *_: Any,
    ) -> None:
        logger.warning(
            "Workflow engine shutdown signal"
        )

        shutdown_event.set()

    signal.signal(
        signal.SIGINT,
        _shutdown,
    )

    signal.signal(
        signal.SIGTERM,
        _shutdown,
    )

    app.state.runtime = (
        state
    )

    yield

    logger.warning(
        "Stopping workflow engine"
    )


"""
=========================================================
Application
=========================================================
"""


app = FastAPI(
    title=(
        "AutoCTO "
        "Workflow Engine"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


"""
=========================================================
Health
=========================================================
"""


@app.get(
    "/health"
)
async def health(
) -> dict[str, Any]:
    """
    Health check endpoint.
    """

    return {
        "status": "healthy",
        "service": (
            "workflow-engine"
        ),
        "templates": list(
            state.templates.keys()
        ),
        "contexts": (
            len(
                state.active_contexts
            )
        ),
    }


"""
=========================================================
Templates
=========================================================
"""


@app.get(
    "/v1/templates"
)
async def list_templates(
) -> dict[str, Any]:
    """
    List workflow templates.
    """

    return {
        "templates": [
            {
                "id": (
                    workflow[
                        "workflow"
                    ][
                        "id"
                    ]
                ),
                "name": (
                    workflow[
                        "workflow"
                    ][
                        "name"
                    ]
                ),
                "version": (
                    workflow[
                        "workflow"
                    ][
                        "version"
                    ]
                ),
            }
            for workflow in (
                state.templates.values()
            )
        ]
    }


@app.get(
    "/v1/templates/{workflow_id}"
)
async def get_template(
    workflow_id: str,
) -> dict[str, Any]:
    """
    Retrieve workflow template.
    """

    workflow = (
        state.templates.get(
            workflow_id
        )
    )

    if not workflow:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=(
                "Workflow template not found"
            ),
        )

    return workflow


"""
=========================================================
Workflow Execution
=========================================================
"""


@app.post(
    "/v1/workflows/{workflow_id}/execute"
)
async def execute_workflow(
    workflow_id: str,
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Execute workflow template.
    """

    template = (
        state.templates.get(
            workflow_id
        )
    )

    if not template:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=(
                "Workflow template not found"
            ),
        )

    workflow = template[
        "workflow"
    ]

    execution_id = payload.get(
        "execution_id"
    )

    if not execution_id:
        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=(
                "execution_id required"
            ),
        )

    context = (
        create_execution_context(
            execution_id=(
                execution_id
            ),
            workflow_id=(
                workflow_id
            ),
            correlation_id=(
                payload.get(
                    "correlation_id"
                )
            ),
        )
    )

    context.update(
        workflow.get(
            "variables",
            {},
        ),
        source="template",
    )

    context.update(
        payload.get(
            "variables",
            {},
        ),
        source="request",
    )

    state.active_contexts[
        execution_id
    ] = context

    nodes = []

    for step in workflow.get(
        "steps",
        [],
    ):
        nodes.append(
            WorkflowNode(
                id=step["id"],
                name=step["id"],
                handler=(
                    step["type"]
                ),
                dependencies=(
                    step.get(
                        "depends_on",
                        [],
                    )
                ),
                configuration=(
                    step.get(
                        "configuration",
                        {},
                    )
                ),
            )
        )

    try:
        result = (
            await state.dag_runner.execute(
                workflow_id=(
                    workflow_id
                ),
                nodes=nodes,
                context=context,
            )
        )

        return {
            "execution_id": (
                result.execution_id
            ),
            "workflow_id": (
                result.workflow_id
            ),
            "status": (
                result.status
            ),
            "started_at": (
                result.started_at.isoformat()
            ),
            "completed_at": (
                result.completed_at.isoformat()
            ),
            "outputs": (
                result.outputs
            ),
            "errors": (
                result.errors
            ),
        }

    except Exception as error:
        logger.exception(
            "Workflow execution failed",
            exc_info=error,
        )

        raise HTTPException(
            status_code=(
                status.HTTP_500_INTERNAL_SERVER_ERROR
            ),
            detail=str(
                error
            ),
        ) from error


"""
=========================================================
Context Inspection
=========================================================
"""


@app.get(
    "/v1/executions/{execution_id}/context"
)
async def get_context(
    execution_id: str,
) -> dict[str, Any]:
    """
    Retrieve execution context.
    """

    context = (
        state.active_contexts.get(
            execution_id
        )
    )

    if not context:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=(
                "Execution context not found"
            ),
        )

    return context.serialize()


"""
=========================================================
Expression Evaluation
=========================================================
"""


@app.post(
    "/v1/expressions/evaluate"
)
async def evaluate_expression(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Evaluate workflow expression.
    """

    expression = payload.get(
        "expression"
    )

    execution_id = payload.get(
        "execution_id"
    )

    if not expression:
        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=(
                "expression required"
            ),
        )

    context = (
        state.active_contexts.get(
            execution_id
        )
        if execution_id
        else create_execution_context(
            execution_id="temp",
            workflow_id="temp",
        )
    )

    result = (
        state.expressions.evaluate(
            expression,
            context,
        )
    )

    return (
        state.expressions.serialize_result(
            result
        )
    )


"""
=========================================================
Condition Evaluation
=========================================================
"""


@app.post(
    "/v1/conditions/evaluate"
)
async def evaluate_condition(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Evaluate workflow condition.
    """

    execution_id = payload.get(
        "execution_id"
    )

    context = (
        state.active_contexts.get(
            execution_id
        )
    )

    if not context:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=(
                "Execution context not found"
            ),
        )

    condition = (
        BranchCondition(
            field=payload[
                "field"
            ],
            operator=(
                BranchOperator(
                    payload[
                        "operator"
                    ]
                )
            ),
            value=payload.get(
                "value"
            ),
        )
    )

    result = (
        state.branch_step._evaluate(
            condition,
            context,
        )
    )

    return {
        "matched": result
    }


"""
=========================================================
Diagnostics
=========================================================
"""


@app.get(
    "/v1/diagnostics"
)
async def diagnostics(
) -> dict[str, Any]:
    """
    Runtime diagnostics.
    """

    return {
        "templates": (
            len(
                state.templates
            )
        ),
        "contexts": (
            len(
                state.active_contexts
            )
        ),
        "dag_runner": (
            state.dag_runner.snapshot()
        ),
        "parallel": (
            state.parallel_step.snapshot()
        ),
        "branch": (
            state.branch_step.snapshot()
        ),
        "conditions": (
            state.conditions.snapshot()
        ),
        "expressions": (
            state.expressions.snapshot()
        ),
    }


"""
=========================================================
Main
=========================================================
"""


def run(
) -> None:
    """
    Launch workflow engine.
    """

    uvicorn.run(
        (
            "autocto_workflow_engine.main:app"
        ),
        host="0.0.0.0",
        port=8082,
        reload=False,
    )


if __name__ == "__main__":
    run()