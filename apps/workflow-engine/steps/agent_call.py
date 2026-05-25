"""
=========================================================
Workflow Agent Call Step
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

import httpx
from tenacity import retry
from tenacity import retry_if_exception_type
from tenacity import stop_after_attempt
from tenacity import wait_exponential

from autocto_workflow_engine.runner.execution_context import (
    ExecutionContext,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Agent Call Status
=========================================================
"""


class AgentCallStatus(
    str,
    Enum,
):
    """
    Agent invocation status.
    """

    PENDING = "PENDING"

    RUNNING = "RUNNING"

    COMPLETED = "COMPLETED"

    FAILED = "FAILED"

    TIMEOUT = "TIMEOUT"


"""
=========================================================
Agent Call Request
=========================================================
"""


@dataclass(slots=True)
class AgentCallRequest:
    """
    Agent invocation request.
    """

    agent_id: str

    execution_id: str

    workflow_id: str

    payload: dict[
        str,
        Any,
    ]

    timeout_seconds: int = 300

    retries: int = 3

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
Agent Call Result
=========================================================
"""


@dataclass(slots=True)
class AgentCallResult:
    """
    Agent invocation result.
    """

    agent_id: str

    status: AgentCallStatus

    output: Any = None

    error: (
        str | None
    ) = None

    latency_ms: float = 0.0

    started_at: (
        datetime | None
    ) = None

    completed_at: (
        datetime | None
    ) = None

    attempts: int = 0


"""
=========================================================
Agent Call Step
=========================================================
"""


class AgentCallStep:
    """
    Workflow step for remote agent execution.
    """

    def __init__(
        self,
        *,
        api_gateway_url: str = (
            "http://api-gateway:8080"
        ),
    ) -> None:
        self._gateway = (
            api_gateway_url.rstrip(
                "/"
            )
        )

    """
    =====================================================
    Step Execution
    =====================================================
    """

    async def execute(
        self,
        request: AgentCallRequest,
        context: ExecutionContext,
    ) -> AgentCallResult:
        """
        Execute workflow agent step.
        """

        logger.info(
            "Executing agent workflow step",
            extra={
                "agent_id": (
                    request.agent_id
                ),
                "execution_id": (
                    request.execution_id
                ),
            },
        )

        started_at = (
            datetime.now(UTC)
        )

        try:
            output = (
                await self._invoke_agent(
                    request,
                    context,
                )
            )

            completed_at = (
                datetime.now(UTC)
            )

            latency = (
                completed_at
                - started_at
            ).total_seconds() * 1000

            context.set_output(
                request.agent_id,
                output,
            )

            logger.info(
                "Agent workflow step completed",
                extra={
                    "agent_id": (
                        request.agent_id
                    ),
                    "latency_ms": (
                        latency
                    ),
                },
            )

            return AgentCallResult(
                agent_id=(
                    request.agent_id
                ),
                status=(
                    AgentCallStatus.COMPLETED
                ),
                output=output,
                latency_ms=latency,
                started_at=(
                    started_at
                ),
                completed_at=(
                    completed_at
                ),
                attempts=request.retries,
            )

        except asyncio.TimeoutError:
            logger.exception(
                "Agent workflow timeout",
                extra={
                    "agent_id": (
                        request.agent_id
                    )
                },
            )

            return AgentCallResult(
                agent_id=(
                    request.agent_id
                ),
                status=(
                    AgentCallStatus.TIMEOUT
                ),
                error=(
                    "Agent execution timeout"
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

        except Exception as error:
            logger.exception(
                "Agent workflow step failed",
                exc_info=error,
                extra={
                    "agent_id": (
                        request.agent_id
                    )
                },
            )

            return AgentCallResult(
                agent_id=(
                    request.agent_id
                ),
                status=(
                    AgentCallStatus.FAILED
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
            )

    """
    =====================================================
    Agent Invocation
    =====================================================
    """

    @retry(
        retry=retry_if_exception_type(
            (
                httpx.HTTPError,
                asyncio.TimeoutError,
            )
        ),
        wait=wait_exponential(
            multiplier=1,
            min=1,
            max=10,
        ),
        stop=stop_after_attempt(
            3
        ),
        reraise=True,
    )
    async def _invoke_agent(
        self,
        request: AgentCallRequest,
        context: ExecutionContext,
    ) -> Any:
        """
        Invoke remote orchestration agent.
        """

        endpoint = (
            f"{self._gateway}"
            "/v1/agents/"
            f"{request.agent_id}"
            "/execute"
        )

        payload = {
            "execution_id": (
                request.execution_id
            ),
            "workflow_id": (
                request.workflow_id
            ),
            "payload": (
                request.payload
            ),
            "variables": (
                context.variables
            ),
            "outputs": (
                context.outputs
            ),
            "metadata": (
                request.metadata
            ),
        }

        timeout = (
            httpx.Timeout(
                request.timeout_seconds
            )
        )

        async with httpx.AsyncClient(
            timeout=timeout
        ) as client:
            response = (
                await client.post(
                    endpoint,
                    json=payload,
                    headers={
                        "X-Correlation-ID": (
                            context.correlation_id
                            or ""
                        )
                    },
                )
            )

            response.raise_for_status()

            body = (
                response.json()
            )

            logger.debug(
                "Agent response received",
                extra={
                    "agent_id": (
                        request.agent_id
                    ),
                    "status_code": (
                        response.status_code
                    ),
                },
            )

            return body.get(
                "result",
                body,
            )

    """
    =====================================================
    Batch Execution
    =====================================================
    """

    async def execute_batch(
        self,
        requests: list[
            AgentCallRequest
        ],
        context: ExecutionContext,
    ) -> list[
        AgentCallResult
    ]:
        """
        Execute multiple agent steps concurrently.
        """

        logger.info(
            "Executing workflow agent batch",
            extra={
                "requests": (
                    len(requests)
                )
            },
        )

        tasks = [
            self.execute(
                request,
                context,
            )
            for request in requests
        ]

        results = (
            await asyncio.gather(
                *tasks,
                return_exceptions=True,
            )
        )

        normalized: list[
            AgentCallResult
        ] = []

        for (
            request,
            result,
        ) in zip(
            requests,
            results,
            strict=False,
        ):
            if isinstance(
                result,
                Exception,
            ):
                normalized.append(
                    AgentCallResult(
                        agent_id=(
                            request.agent_id
                        ),
                        status=(
                            AgentCallStatus.FAILED
                        ),
                        error=str(
                            result
                        ),
                        completed_at=(
                            datetime.now(
                                UTC
                            )
                        ),
                    )
                )

            else:
                normalized.append(
                    result
                )

        return normalized

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate(
        self,
        request: AgentCallRequest,
    ) -> bool:
        """
        Validate agent request.
        """

        if not (
            request.agent_id
        ):
            logger.error(
                "Agent request missing agent_id"
            )

            return False

        if not (
            request.execution_id
        ):
            logger.error(
                "Agent request missing execution_id"
            )

            return False

        if (
            request.timeout_seconds
            <= 0
        ):
            logger.error(
                "Invalid workflow timeout"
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
        result: AgentCallResult,
    ) -> dict[str, Any]:
        """
        Serialize workflow result.
        """

        return {
            "agent_id": (
                result.agent_id
            ),
            "status": (
                result.status.value
            ),
            "output": (
                result.output
            ),
            "error": (
                result.error
            ),
            "latency_ms": (
                result.latency_ms
            ),
            "started_at": (
                result.started_at.isoformat()
                if result.started_at
                else None
            ),
            "completed_at": (
                result.completed_at.isoformat()
                if result.completed_at
                else None
            ),
            "attempts": (
                result.attempts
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
            "gateway": (
                self._gateway
            ),
            "component": (
                "workflow-agent-step"
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_agent_call_step(
) -> AgentCallStep:
    """
    Build workflow agent call step.
    """

    return AgentCallStep()