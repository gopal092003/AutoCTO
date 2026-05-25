"""
=========================================================
Orchestration Engine Startup
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Any
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from autocto_orchestration_engine.config import (
    Settings,
)
from autocto_orchestration_engine.src.application.runtime.ExecutionRuntime import (
    ExecutionRuntime,
)
from autocto_orchestration_engine.src.application.runtime.StepRegistry import (
    StepRegistry,
)
from autocto_orchestration_engine.src.infrastructure.cache.redis_adapter import (
    RedisAdapter,
)
from autocto_orchestration_engine.src.infrastructure.messaging.kafka_consumer import (
    KafkaConsumer,
)
from autocto_orchestration_engine.src.infrastructure.messaging.kafka_publisher import (
    KafkaPublisher,
)
from autocto_orchestration_engine.src.infrastructure.persistence.execution_repository import (
    ExecutionRepository,
)
from autocto_orchestration_engine.src.interfaces.routes.health import (
    router as health_router,
)
from autocto_orchestration_engine.src.interfaces.routes.executions import (
    router as executions_router,
)
from autocto_orchestration_engine.src.interfaces.routes.workflows import (
    router as workflows_router,
)


"""
=========================================================
Logging
=========================================================
"""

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
Settings
=========================================================
"""

settings = Settings()


"""
=========================================================
Global Runtime State
=========================================================
"""

redis_adapter: (
    RedisAdapter | None
) = None

kafka_publisher: (
    KafkaPublisher | None
) = None

kafka_consumer: (
    KafkaConsumer | None
) = None

execution_repository: (
    ExecutionRepository
    | None
) = None

execution_runtime: (
    ExecutionRuntime
    | None
) = None

step_registry: (
    StepRegistry | None
) = None

background_tasks: list[
    asyncio.Task[Any]
] = []


"""
=========================================================
Infrastructure Bootstrap
=========================================================
"""


async def initialize_cache(
) -> RedisAdapter:
    """
    Initialize Redis adapter.
    """

    global redis_adapter

    adapter = RedisAdapter(
        url=settings.REDIS_URL,
        namespace=(
            settings.REDIS_NAMESPACE
        ),
    )

    await adapter.connect()

    redis_adapter = adapter

    logger.info(
        "Redis initialized"
    )

    return adapter


async def initialize_messaging(
) -> tuple[
    KafkaPublisher,
    KafkaConsumer,
]:
    """
    Initialize Kafka infrastructure.
    """

    global kafka_publisher
    global kafka_consumer

    publisher = KafkaPublisher(
        bootstrap_servers=(
            settings.KAFKA_BOOTSTRAP_SERVERS
        ),
        client_id=(
            settings.KAFKA_CLIENT_ID
        ),
    )

    consumer = KafkaConsumer(
        bootstrap_servers=(
            settings.KAFKA_BOOTSTRAP_SERVERS
        ),
        topic=(
            settings.KAFKA_WORKFLOW_TOPIC
        ),
        group_id=(
            settings.KAFKA_CONSUMER_GROUP
        ),
    )

    await publisher.start()

    await consumer.start()

    kafka_publisher = publisher

    kafka_consumer = consumer

    logger.info(
        "Kafka initialized"
    )

    return (
        publisher,
        consumer,
    )


async def initialize_repository(
) -> ExecutionRepository:
    """
    Initialize execution repository.
    """

    global execution_repository

    repository = (
        ExecutionRepository(
            supabase_url=(
                settings.SUPABASE_URL
            ),
            supabase_key=(
                settings.SUPABASE_SERVICE_KEY
            ),
        )
    )

    await repository.connect()

    execution_repository = (
        repository
    )

    logger.info(
        "Execution repository initialized"
    )

    return repository


async def initialize_runtime(
) -> ExecutionRuntime:
    """
    Initialize execution runtime.
    """

    global execution_runtime
    global step_registry

    registry = StepRegistry()

    runtime = ExecutionRuntime(
        repository=(
            execution_repository
        ),
        publisher=(
            kafka_publisher
        ),
        cache=redis_adapter,
        registry=registry,
    )

    await runtime.initialize()

    execution_runtime = runtime

    step_registry = registry

    logger.info(
        "Execution runtime initialized"
    )

    return runtime


"""
=========================================================
Background Workers
=========================================================
"""


async def workflow_consumer_loop(
) -> None:
    """
    Consume workflow trigger events.
    """

    assert kafka_consumer
    assert execution_runtime

    logger.info(
        "Workflow consumer loop started"
    )

    async for message in (
        kafka_consumer.consume()
    ):
        try:
            await execution_runtime.handle_event(
                message
            )

        except Exception as error:
            logger.exception(
                "Workflow event handling failed",
                exc_info=error,
            )


async def execution_scheduler_loop(
) -> None:
    """
    Periodically process runnable executions.
    """

    assert execution_runtime

    logger.info(
        "Execution scheduler loop started"
    )

    while True:
        try:
            await execution_runtime.tick()

        except Exception as error:
            logger.exception(
                "Execution scheduler failure",
                exc_info=error,
            )

        await asyncio.sleep(
            settings.SCHEDULER_INTERVAL_SECONDS
        )


async def metrics_flush_loop(
) -> None:
    """
    Flush runtime metrics periodically.
    """

    assert execution_runtime

    logger.info(
        "Metrics flush loop started"
    )

    while True:
        try:
            await execution_runtime.flush_metrics()

        except Exception as error:
            logger.exception(
                "Metrics flush failure",
                exc_info=error,
            )

        await asyncio.sleep(
            settings.METRICS_FLUSH_INTERVAL_SECONDS
        )


"""
=========================================================
Shutdown Helpers
=========================================================
"""


async def shutdown_runtime(
) -> None:
    """
    Shutdown runtime resources.
    """

    global execution_runtime

    if execution_runtime:
        await execution_runtime.shutdown()

        execution_runtime = None


async def shutdown_repository(
) -> None:
    """
    Shutdown repository.
    """

    global execution_repository

    if execution_repository:
        await execution_repository.disconnect()

        execution_repository = None


async def shutdown_messaging(
) -> None:
    """
    Shutdown Kafka infrastructure.
    """

    global kafka_consumer
    global kafka_publisher

    if kafka_consumer:
        await kafka_consumer.stop()

        kafka_consumer = None

    if kafka_publisher:
        await kafka_publisher.stop()

        kafka_publisher = None


async def shutdown_cache(
) -> None:
    """
    Shutdown Redis adapter.
    """

    global redis_adapter

    if redis_adapter:
        await redis_adapter.disconnect()

        redis_adapter = None


async def cancel_background_tasks(
) -> None:
    """
    Cancel background workers.
    """

    for task in background_tasks:
        task.cancel()

    if background_tasks:
        await asyncio.gather(
            *background_tasks,
            return_exceptions=True,
        )

    background_tasks.clear()


"""
=========================================================
Application Lifespan
=========================================================
"""


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    """
    Startup and shutdown lifecycle.
    """

    logger.info(
        "Starting orchestration engine"
    )

    try:
        await initialize_cache()

        await initialize_messaging()

        await initialize_repository()

        await initialize_runtime()

        background_tasks.extend(
            [
                asyncio.create_task(
                    workflow_consumer_loop(),
                    name=(
                        "workflow-consumer"
                    ),
                ),
                asyncio.create_task(
                    execution_scheduler_loop(),
                    name=(
                        "execution-scheduler"
                    ),
                ),
                asyncio.create_task(
                    metrics_flush_loop(),
                    name=(
                        "metrics-flush"
                    ),
                ),
            ]
        )

        logger.info(
            "Orchestration engine ready"
        )

        yield

    finally:
        logger.info(
            "Shutting down orchestration engine"
        )

        await cancel_background_tasks()

        await shutdown_runtime()

        await shutdown_repository()

        await shutdown_messaging()

        await shutdown_cache()

        logger.info(
            "Orchestration engine stopped"
        )


"""
=========================================================
FastAPI Application
=========================================================
"""

app = FastAPI(
    title=(
        settings.APP_NAME
    ),
    version=(
        settings.APP_VERSION
    ),
    debug=settings.DEBUG,
    lifespan=lifespan,
)


"""
=========================================================
Routers
=========================================================
"""

app.include_router(
    health_router
)

app.include_router(
    executions_router
)

app.include_router(
    workflows_router
)


"""
=========================================================
Exception Handlers
=========================================================
"""


@app.exception_handler(
    ValueError
)
async def value_error_handler(
    request,
    exc: ValueError,
):
    """
    Handle validation errors.
    """

    logger.warning(
        "Validation error",
        extra={
            "path": (
                request.url.path
            ),
            "error": str(exc),
        },
    )

    return JSONResponse(
        status_code=400,
        content={
            "error": (
                "validation_error"
            ),
            "message": str(exc),
        },
    )


@app.exception_handler(
    Exception
)
async def exception_handler(
    request,
    exc: Exception,
):
    """
    Handle uncaught exceptions.
    """

    logger.exception(
        "Unhandled exception",
        exc_info=exc,
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": (
                "internal_server_error"
            ),
            "message": (
                "Unexpected runtime error"
            ),
        },
    )


"""
=========================================================
Root Endpoint
=========================================================
"""


@app.get("/")
async def root():
    """
    Root endpoint.
    """

    return {
        "name": (
            settings.APP_NAME
        ),
        "version": (
            settings.APP_VERSION
        ),
        "service": (
            "orchestration-engine"
        ),
        "status": "ok",
    }