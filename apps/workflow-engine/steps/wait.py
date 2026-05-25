"""
=========================================================
Workflow Wait Step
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

from autocto_workflow_engine.runner.execution_context import (
    ExecutionContext,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Wait Status
=========================================================
"""


class WaitStatus(
    str,
    Enum,
):
    """
    Wait execution status.
    """

    PENDING = "PENDING"

    WAITING = "WAITING"

    COMPLETED = "COMPLETED"

    CANCELLED = "CANCELLED"

    FAILED = "FAILED"


"""
=========================================================
Wait Request
=========================================================
"""


@dataclass(slots=True)
class WaitRequest:
    """
    Workflow wait request.
    """

    step_id: str

    execution_id: str

    workflow_id: str

    duration_seconds: int

    reason: (
        str | None
    ) = None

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
Wait Result
=========================================================
"""


@dataclass(slots=True)
class WaitResult:
    """
    Wait step execution result.
    """

    step_id: str

    status: WaitStatus

    started_at: datetime

    completed_at: datetime

    waited_seconds: int

    reason: (
        str | None
    ) = None

    error: (
        str | None
    ) = None


"""
=========================================================
Workflow Wait Step
=========================================================
"""


class WaitStep:
    """
    Async workflow delay / pause step.
    """

    def __init__(
        self,
    ) -> None:
        self._active_waits: dict[
            str,
            asyncio.Task[Any],
        ] = {}

    """
    =====================================================
    Wait Execution
    =====================================================
    """

    async def execute(
        self,
        request: WaitRequest,
        context: ExecutionContext,
    ) -> WaitResult:
        """
        Execute workflow wait step.
        """

        logger.info(
            "Starting workflow wait step",
            extra={
                "step_id": (
                    request.step_id
                ),
                "duration_seconds": (
                    request.duration_seconds
                ),
            },
        )

        started_at = (
            datetime.now(UTC)
        )

        try:
            task = asyncio.create_task(
                asyncio.sleep(
                    request.duration_seconds
                )
            )

            self._active_waits[
                request.step_id
            ] = task

            context.set(
                (
                    f"wait:"
                    f"{request.step_id}"
                ),
                {
                    "status": (
                        WaitStatus.WAITING.value
                    ),
                    "started_at": (
                        started_at.isoformat()
                    ),
                    "duration_seconds": (
                        request.duration_seconds
                    ),
                },
                source="wait-step",
            )

            await task

            completed_at = (
                datetime.now(UTC)
            )

            result = WaitResult(
                step_id=(
                    request.step_id
                ),
                status=(
                    WaitStatus.COMPLETED
                ),
                started_at=(
                    started_at
                ),
                completed_at=(
                    completed_at
                ),
                waited_seconds=(
                    request.duration_seconds
                ),
                reason=(
                    request.reason
                ),
            )

            context.set_output(
                request.step_id,
                self.serialize_result(
                    result
                ),
            )

            logger.info(
                "Workflow wait step completed",
                extra={
                    "step_id": (
                        request.step_id
                    )
                },
            )

            return result

        except asyncio.CancelledError:
            completed_at = (
                datetime.now(UTC)
            )

            logger.warning(
                "Workflow wait cancelled",
                extra={
                    "step_id": (
                        request.step_id
                    )
                },
            )

            return WaitResult(
                step_id=(
                    request.step_id
                ),
                status=(
                    WaitStatus.CANCELLED
                ),
                started_at=(
                    started_at
                ),
                completed_at=(
                    completed_at
                ),
                waited_seconds=0,
                reason=(
                    request.reason
                ),
                error=(
                    "Wait cancelled"
                ),
            )

        except Exception as error:
            completed_at = (
                datetime.now(UTC)
            )

            logger.exception(
                "Workflow wait failed",
                exc_info=error,
                extra={
                    "step_id": (
                        request.step_id
                    )
                },
            )

            return WaitResult(
                step_id=(
                    request.step_id
                ),
                status=(
                    WaitStatus.FAILED
                ),
                started_at=(
                    started_at
                ),
                completed_at=(
                    completed_at
                ),
                waited_seconds=0,
                reason=(
                    request.reason
                ),
                error=str(
                    error
                ),
            )

        finally:
            self._active_waits.pop(
                request.step_id,
                None,
            )

    """
    =====================================================
    Cancellation
    =====================================================
    """

    async def cancel(
        self,
        step_id: str,
    ) -> bool:
        """
        Cancel active wait.
        """

        task = (
            self._active_waits.get(
                step_id
            )
        )

        if not task:
            return False

        task.cancel()

        logger.warning(
            "Cancelled workflow wait",
            extra={
                "step_id": (
                    step_id
                )
            },
        )

        return True

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate(
        self,
        request: WaitRequest,
    ) -> bool:
        """
        Validate wait request.
        """

        if not (
            request.step_id
        ):
            logger.error(
                "Missing wait step_id"
            )

            return False

        if (
            request.duration_seconds
            < 0
        ):
            logger.error(
                "Invalid wait duration"
            )

            return False

        return True

    """
    =====================================================
    Utilities
    =====================================================
    """

    def active_waits(
        self,
    ) -> list[str]:
        """
        Retrieve active wait step ids.
        """

        return list(
            self._active_waits.keys()
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: WaitResult,
    ) -> dict[str, Any]:
        """
        Serialize wait result.
        """

        return {
            "step_id": (
                result.step_id
            ),
            "status": (
                result.status.value
            ),
            "started_at": (
                result.started_at.isoformat()
            ),
            "completed_at": (
                result.completed_at.isoformat()
            ),
            "waited_seconds": (
                result.waited_seconds
            ),
            "reason": (
                result.reason
            ),
            "error": (
                result.error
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
            "active_waits": (
                len(
                    self._active_waits
                )
            ),
            "step_ids": (
                self.active_waits()
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_wait_step(
) -> WaitStep:
    """
    Build workflow wait step.
    """

    return WaitStep()