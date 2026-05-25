"""
=========================================================
Orchestration Engine Entry Point
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
import signal
from contextlib import asynccontextmanager
from typing import Any

import uvicorn
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi import status

from autocto_orchestration_engine.events.publisher import (
    EventPublisher,
)
from autocto_orchestration_engine.events.subscriber import (
    EventSubscriber,
)
from autocto_orchestration_engine.executors.async_executor import (
    AsyncExecutor,
)
from autocto_orchestration_engine.executors.parallel_executor import (
    ParallelExecutor,
)
from autocto_orchestration_engine.executors.sequential_executor import (
    SequentialExecutor,
)
from autocto_orchestration_engine.orchestrator.coordinator import (
    OrchestrationCoordinator,
)
from autocto_orchestration_engine.orchestrator.core import (
    OrchestratorCore,
)
from autocto_orchestration_engine.orchestrator.result_aggregator import (
    ResultAggregator,
)
from autocto_orchestration_engine.runtime_state.checkpointing.checkpoint_manager import (
    CheckpointManager,
)
from autocto_orchestration_engine.runtime_state.recovery.crash_recovery import (
    CrashRecoveryManager,
)
from autocto_orchestration_engine.runtime_state.recovery.resume_strategy import (
    ResumeMode,
)
from autocto_orchestration_engine.runtime_state.recovery.resume_strategy import (
    ResumeStrategyEngine,
)
from autocto_orchestration_engine.runtime_state.snapshots.snapshot_reader import (
    SnapshotReader,
)
from autocto_orchestration_engine.runtime_state.snapshots.snapshot_writer import (
    SnapshotWriter,
)
from autocto_orchestration_engine.scheduler.priority_queue import (
    PriorityQueueScheduler,
)
from autocto_orchestration_engine.scheduler.task_scheduler import (
    TaskScheduler,
)
from autocto_orchestration_engine.src.application.orchestrate_startup import (
    OrchestrateStartupUseCase,
)
from autocto_orchestration_engine.src.application.resume_execution import (
    ResumeExecutionUseCase,
)
from autocto_orchestration_engine.state.machine import (
    ExecutionStateMachine,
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
    Shared runtime state.
    """

    def __init__(
        self,
    ) -> None:
        self.publisher = (
            EventPublisher()
        )

        self.subscriber = (
            EventSubscriber(
                bus=self.publisher.bus
            )
        )

        self.state_machine = (
            ExecutionStateMachine()
        )

        self.checkpoints = (
            CheckpointManager()
        )

        self.snapshots = (
            SnapshotWriter()
        )

        self.snapshot_reader = (
            SnapshotReader()
        )

        self.recovery = (
            CrashRecoveryManager(
                checkpoint_manager=(
                    self.checkpoints
                ),
            )
        )

        self.resume_engine = (
            ResumeStrategyEngine()
        )

        self.priority_queue = (
            PriorityQueueScheduler()
        )

        self.scheduler = (
            TaskScheduler(
                queue=self.priority_queue
            )
        )

        self.async_executor = (
            AsyncExecutor()
        )

        self.parallel_executor = (
            ParallelExecutor()
        )

        self.sequential_executor = (
            SequentialExecutor()
        )

        self.aggregator = (
            ResultAggregator()
        )

        self.core = (
            OrchestratorCore(
                scheduler=self.scheduler,
                aggregator=self.aggregator,
            )
        )

        self.coordinator = (
            OrchestrationCoordinator(
                orchestrator=self.core,
                state_machine=(
                    self.state_machine
                ),
            )
        )

        self.startup_use_case = (
            OrchestrateStartupUseCase(
                coordinator=(
                    self.coordinator
                ),
                publisher=(
                    self.publisher
                ),
            )
        )

        self.resume_use_case = (
            ResumeExecutionUseCase(
                coordinator=(
                    self.coordinator
                ),
                recovery_manager=(
                    self.recovery
                ),
                strategy_engine=(
                    self.resume_engine
                ),
            )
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
    FastAPI lifespan.
    """

    logger.info(
        "Starting orchestration engine"
    )

    await state.publisher.start()

    await state.subscriber.start()

    state.subscriber.register_defaults()

    shutdown_event = (
        asyncio.Event()
    )

    def _shutdown_handler(
        *_: Any,
    ) -> None:
        logger.warning(
            "Shutdown signal received"
        )

        shutdown_event.set()

    signal.signal(
        signal.SIGINT,
        _shutdown_handler,
    )

    signal.signal(
        signal.SIGTERM,
        _shutdown_handler,
    )

    app.state.runtime = (
        state
    )

    yield

    logger.warning(
        "Stopping orchestration engine"
    )

    await state.publisher.stop()

    await state.subscriber.stop()


"""
=========================================================
Application
=========================================================
"""


app = FastAPI(
    title=(
        "AutoCTO "
        "Orchestration Engine"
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
            "orchestration-engine"
        ),
        "publisher": (
            state.publisher.snapshot()
        ),
        "subscriber": (
            state.subscriber.snapshot()
        ),
    }


"""
=========================================================
Startup Orchestration
=========================================================
"""


@app.post(
    "/v1/orchestrate/startup"
)
async def orchestrate_startup(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Trigger startup orchestration.
    """

    try:
        result = (
            await state.startup_use_case.execute(
                payload
            )
        )

        return {
            "success": True,
            "execution_id": (
                result.execution_id
            ),
            "workflow_id": (
                result.workflow_id
            ),
            "status": (
                result.status
            ),
        }

    except Exception as error:
        logger.exception(
            "Startup orchestration failed",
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
Resume Execution
=========================================================
"""


@app.post(
    "/v1/executions/{execution_id}/resume"
)
async def resume_execution(
    execution_id: str,
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Resume interrupted execution.
    """

    try:
        mode = ResumeMode(
            payload.get(
                "mode",
                ResumeMode.SAFE.value,
            )
        )

        result = (
            await state.resume_use_case.execute(
                execution_id=(
                    execution_id
                ),
                mode=mode,
            )
        )

        return {
            "success": (
                result.resumed
            ),
            "execution_id": (
                result.execution_id
            ),
            "resumed_steps": (
                result.resumed_steps
            ),
            "reset_steps": (
                result.reset_steps
            ),
            "warnings": (
                result.warnings
            ),
        }

    except Exception as error:
        logger.exception(
            "Execution resume failed",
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
Recovery
=========================================================
"""


@app.post(
    "/v1/executions/{execution_id}/recover"
)
async def recover_execution(
    execution_id: str,
) -> dict[str, Any]:
    """
    Recover crashed execution.
    """

    report = (
        await state.recovery.recover(
            execution_id
        )
    )

    return {
        "execution_id": (
            report.execution_id
        ),
        "status": (
            report.status.value
        ),
        "strategy": (
            report.strategy.value
        ),
        "recovered_steps": (
            report.recovered_steps
        ),
        "failed_steps": (
            report.failed_steps
        ),
        "warnings": (
            report.warnings
        ),
        "errors": (
            report.errors
        ),
    }


"""
=========================================================
Checkpoint Inspection
=========================================================
"""


@app.get(
    "/v1/executions/{execution_id}/checkpoints"
)
async def list_checkpoints(
    execution_id: str,
) -> dict[str, Any]:
    """
    List execution checkpoints.
    """

    checkpoints = (
        await state.checkpoints.list_checkpoints(
            execution_id
        )
    )

    return {
        "execution_id": (
            execution_id
        ),
        "checkpoints": [
            {
                "checkpoint_id": (
                    item.checkpoint_id
                ),
                "created_at": (
                    item.created_at.isoformat()
                ),
                "status": (
                    item.status
                ),
                "completed_steps": (
                    item.completed_steps
                ),
            }
            for item in (
                checkpoints
            )
        ],
    }


"""
=========================================================
Snapshot Inspection
=========================================================
"""


@app.get(
    "/v1/executions/{execution_id}/snapshots"
)
async def list_snapshots(
    execution_id: str,
) -> dict[str, Any]:
    """
    List runtime snapshots.
    """

    snapshots = (
        await state.snapshot_reader.list(
            execution_id
        )
    )

    return {
        "execution_id": (
            execution_id
        ),
        "snapshots": [
            {
                "snapshot_id": (
                    item.snapshot_id
                ),
                "created_at": (
                    item.created_at.isoformat()
                ),
                "compressed": (
                    item.compressed
                ),
                "tags": (
                    item.tags
                ),
            }
            for item in (
                snapshots
            )
        ],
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
        "publisher": (
            state.publisher.snapshot()
        ),
        "subscriber": (
            state.subscriber.snapshot()
        ),
        "resume_engine": (
            state.resume_engine.snapshot()
        ),
        "event_bus": (
            state.publisher.bus.snapshot()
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
    Launch orchestration engine.
    """

    uvicorn.run(
        (
            "autocto_orchestration_engine.main:app"
        ),
        host="0.0.0.0",
        port=8081,
        reload=False,
    )


if __name__ == "__main__":
    run()