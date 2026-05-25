"""
=========================================================
Temporal Workflow Adapter
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import timedelta
from typing import Any
from uuid import uuid4

from temporalio.client import Client
from temporalio.client import WorkflowHandle
from temporalio.common import RetryPolicy

from autocto_orchestration_engine.config import (
    Settings,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionResult import (
    ExecutionResult,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Temporal Activity Payload
=========================================================
"""


@dataclass(slots=True)
class TemporalActivityPayload:
    """
    Serialized workflow step payload.
    """

    execution_id: str

    workflow_id: str

    step_id: str

    step_name: str

    step_type: str

    handler: str

    configuration: dict[
        str,
        Any,
    ]

    inputs: dict[
        str,
        Any,
    ]

    metadata: dict[
        str,
        Any,
    ]

    correlation_id: (
        str | None
    ) = None


"""
=========================================================
Temporal Adapter
=========================================================
"""


class TemporalAdapter:
    """
    Temporal orchestration adapter.
    """

    def __init__(
        self,
        settings: Settings,
    ) -> None:
        self._settings = (
            settings
        )

        self._client: (
            Client | None
        ) = None

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    async def connect(
        self,
    ) -> None:
        """
        Connect Temporal client.
        """

        if self._client:
            return

        logger.info(
            "Connecting Temporal client",
            extra={
                "host": (
                    self._settings.TEMPORAL_HOST
                )
            },
        )

        self._client = (
            await Client.connect(
                target_host=(
                    self._settings.TEMPORAL_HOST
                ),
                namespace=(
                    self._settings.TEMPORAL_NAMESPACE
                ),
            )
        )

    async def disconnect(
        self,
    ) -> None:
        """
        Dispose adapter.
        """

        self._client = None

    """
    =====================================================
    Workflow Execution
    =====================================================
    """

    async def execute_plan(
        self,
        plan: ExecutionPlan,
    ) -> WorkflowHandle:
        """
        Submit workflow execution plan.
        """

        client = (
            await self._require_client()
        )

        workflow_id = (
            f"execution-{plan.id}"
        )

        payload = (
            self._serialize_plan(
                plan
            )
        )

        logger.info(
            "Submitting Temporal workflow",
            extra={
                "workflow_id": (
                    workflow_id
                ),
                "execution_id": (
                    plan.id
                ),
            },
        )

        return await client.start_workflow(
            self._settings.TEMPORAL_WORKFLOW_NAME,
            payload,
            id=workflow_id,
            task_queue=(
                self._settings.TEMPORAL_TASK_QUEUE
            ),
            retry_policy=RetryPolicy(
                maximum_attempts=3,
            ),
            execution_timeout=(
                timedelta(
                    minutes=30
                )
            ),
        )

    async def resume_execution(
        self,
        execution_id: str,
        *,
        signal: str = (
            "resume_execution"
        ),
    ) -> None:
        """
        Resume paused execution.
        """

        client = (
            await self._require_client()
        )

        workflow_id = (
            f"execution-{execution_id}"
        )

        handle = (
            client.get_workflow_handle(
                workflow_id
            )
        )

        logger.info(
            "Sending resume signal",
            extra={
                "execution_id": (
                    execution_id
                )
            },
        )

        await handle.signal(
            signal
        )

    async def cancel_execution(
        self,
        execution_id: str,
        *,
        reason: str | None = None,
    ) -> None:
        """
        Cancel workflow execution.
        """

        client = (
            await self._require_client()
        )

        workflow_id = (
            f"execution-{execution_id}"
        )

        handle = (
            client.get_workflow_handle(
                workflow_id
            )
        )

        logger.warning(
            "Cancelling Temporal workflow",
            extra={
                "execution_id": (
                    execution_id
                ),
                "reason": reason,
            },
        )

        await handle.cancel()

    """
    =====================================================
    Workflow Queries
    =====================================================
    """

    async def describe_execution(
        self,
        execution_id: str,
    ) -> dict[str, Any]:
        """
        Describe Temporal workflow execution.
        """

        client = (
            await self._require_client()
        )

        workflow_id = (
            f"execution-{execution_id}"
        )

        handle = (
            client.get_workflow_handle(
                workflow_id
            )
        )

        description = (
            await handle.describe()
        )

        return {
            "workflow_id": (
                workflow_id
            ),
            "run_id": (
                description.run_id
            ),
            "task_queue": (
                description.task_queue
            ),
            "status": str(
                description.status
            ),
        }

    async def wait_for_result(
        self,
        execution_id: str,
    ) -> Any:
        """
        Wait for workflow completion.
        """

        client = (
            await self._require_client()
        )

        workflow_id = (
            f"execution-{execution_id}"
        )

        handle = (
            client.get_workflow_handle(
                workflow_id
            )
        )

        return await handle.result()

    """
    =====================================================
    Step Execution
    =====================================================
    """

    async def execute_step(
        self,
        step: ExecutionStep,
        *,
        execution_id: str,
        workflow_id: str,
        correlation_id: (
            str | None
        ) = None,
    ) -> dict[str, Any]:
        """
        Execute individual step activity.
        """

        client = (
            await self._require_client()
        )

        activity_name = (
            step.handler
        )

        payload = (
            TemporalActivityPayload(
                execution_id=(
                    execution_id
                ),
                workflow_id=(
                    workflow_id
                ),
                step_id=step.id,
                step_name=step.name,
                step_type=(
                    step.step_type
                ),
                handler=(
                    step.handler
                ),
                configuration=(
                    step.configuration
                ),
                inputs=step.inputs,
                metadata=(
                    step.metadata
                ),
                correlation_id=(
                    correlation_id
                ),
            )
        )

        logger.info(
            "Executing Temporal activity",
            extra={
                "execution_id": (
                    execution_id
                ),
                "step_id": (
                    step.id
                ),
                "activity": (
                    activity_name
                ),
            },
        )

        workflow_handle = (
            await client.start_workflow(
                self._settings.TEMPORAL_ACTIVITY_WORKFLOW,
                payload.__dict__,
                id=f"activity-{uuid4()}",
                task_queue=(
                    self._settings.TEMPORAL_TASK_QUEUE
                ),
                execution_timeout=(
                    timedelta(
                        milliseconds=(
                            step.timeout_ms
                        )
                    )
                ),
            )
        )

        return await workflow_handle.result()

    """
    =====================================================
    Heartbeats
    =====================================================
    """

    async def heartbeat(
        self,
        execution_id: str,
        details: (
            dict[str, Any]
            | None
        ) = None,
    ) -> None:
        """
        Emit execution heartbeat.
        """

        logger.debug(
            "Execution heartbeat",
            extra={
                "execution_id": (
                    execution_id
                ),
                "details": (
                    details
                    or {}
                ),
            },
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def _serialize_plan(
        self,
        plan: ExecutionPlan,
    ) -> dict[str, Any]:
        """
        Serialize execution plan.
        """

        return {
            "id": plan.id,
            "workflow_id": (
                plan.workflow_id
            ),
            "triggered_by_id": (
                plan.triggered_by_id
            ),
            "status": (
                plan.status.value
            ),
            "correlation_id": (
                plan.correlation_id
            ),
            "input_data": (
                plan.input_data
            ),
            "context": (
                plan.context
            ),
            "metadata": (
                plan.metadata
            ),
            "steps": [
                {
                    "id": (
                        step.id
                    ),
                    "name": (
                        step.name
                    ),
                    "step_type": (
                        step.step_type
                    ),
                    "handler": (
                        step.handler
                    ),
                    "depends_on": (
                        step.depends_on
                    ),
                    "configuration": (
                        step.configuration
                    ),
                    "inputs": (
                        step.inputs
                    ),
                    "metadata": (
                        step.metadata
                    ),
                    "timeout_ms": (
                        step.timeout_ms
                    ),
                    "retry_policy": {
                        "attempts": (
                            step.retry_policy.attempts
                        ),
                        "delay_ms": (
                            step.retry_policy.delay_ms
                        ),
                        "backoff_multiplier": (
                            step.retry_policy.backoff_multiplier
                        ),
                    },
                }
                for step in (
                    plan.steps
                )
            ],
        }

    """
    =====================================================
    Helpers
    =====================================================
    """

    async def _require_client(
        self,
    ) -> Client:
        """
        Resolve active Temporal client.
        """

        if not self._client:
            await self.connect()

        assert self._client

        return self._client


"""
=========================================================
Temporal Worker Adapter
=========================================================
"""


class TemporalWorkerAdapter:
    """
    Lightweight Temporal worker wrapper.
    """

    def __init__(
        self,
        adapter: TemporalAdapter,
    ) -> None:
        self._adapter = (
            adapter
        )

        self._running = False

        self._worker_task: (
            asyncio.Task[Any]
            | None
        ) = None

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    async def start(
        self,
    ) -> None:
        """
        Start worker loop.
        """

        if self._running:
            return

        self._running = True

        self._worker_task = (
            asyncio.create_task(
                self._worker_loop()
            )
        )

        logger.info(
            "Temporal worker started"
        )

    async def stop(
        self,
    ) -> None:
        """
        Stop worker loop.
        """

        self._running = False

        if self._worker_task:
            self._worker_task.cancel()

            await asyncio.gather(
                self._worker_task,
                return_exceptions=True,
            )

        logger.info(
            "Temporal worker stopped"
        )

    """
    =====================================================
    Worker Loop
    =====================================================
    """

    async def _worker_loop(
        self,
    ) -> None:
        """
        Placeholder worker loop.
        """

        while self._running:
            await asyncio.sleep(1)


"""
=========================================================
Result Mapping
=========================================================
"""


def map_temporal_result(
    payload: dict[str, Any],
) -> ExecutionResult:
    """
    Convert Temporal payload into domain result.
    """

    return ExecutionResult(
        execution_id=(
            payload["execution_id"]
        ),
        workflow_id=(
            payload["workflow_id"]
        ),
        triggered_by_id=(
            payload[
                "triggered_by_id"
            ]
        ),
        status=payload["status"],
        started_at=payload[
            "started_at"
        ],
        completed_at=payload[
            "completed_at"
        ],
        outputs=payload.get(
            "outputs",
            {},
        ),
        metadata=payload.get(
            "metadata",
            {},
        ),
        correlation_id=payload.get(
            "correlation_id"
        ),
    )