from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from contextlib import asynccontextmanager
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

=====================================================
# APPLICATION IMPORTS
=====================================================

from application.deploy_project import (
    create_deployment_orchestrator,
)
from application.rollback_deployment import (
    create_rollback_deployment_orchestrator,
)

=====================================================
# ENVIRONMENT IMPORTS
=====================================================

from envs.injector import (
    create_environment_injector,
)
from envs.manager import (
    create_environment_manager,
)

=====================================================
# HEALTH IMPORTS
=====================================================

from health.health_checker import (
    create_health_checker,
)
from health.uptime_monitor import (
    create_monitored_target,
)
from health.uptime_monitor import (
    create_uptime_monitor,
)

=====================================================
# INFRASTRUCTURE IMPORTS
=====================================================

from infrastructure.render_adapter import (
    create_render_adapter,
)
from infrastructure.supabase_adapter import (
    create_supabase_adapter,
)
from infrastructure.vercel_adapter import (
    create_vercel_adapter,
)

=====================================================
# INTERFACE IMPORTS
=====================================================

from interfaces.deployment_api import (
    configure_deployment_api,
)
from interfaces.deployment_api import (
    create_deployment_api_runtime,
)
from interfaces.deployment_api import (
    router as deployment_router,
)

=====================================================
# LOGGER CONFIGURATION
=====================================================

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
    __name__,
)

=====================================================
# GLOBAL SERVICES
=====================================================

environment_manager = (
    create_environment_manager(
        environments_directory=(
            "/tmp/autocto-deployment-envs"
        ),
    )
)

environment_injector = (
    create_environment_injector(
        environment_manager=(
            environment_manager
        ),
    )
)

health_checker = (
    create_health_checker(
        default_timeout_seconds=10,
    )
)

uptime_monitor = (
    create_uptime_monitor(
        health_checker=(
            health_checker
        ),
    )
)

deployment_orchestrator = (
    create_deployment_orchestrator()
)

rollback_orchestrator = (
    create_rollback_deployment_orchestrator()
)

vercel_adapter = (
    create_vercel_adapter()
)

render_adapter = (
    create_render_adapter()
)

supabase_adapter = (
    create_supabase_adapter()
)

=====================================================
# APPLICATION LIFECYCLE
=====================================================


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    logger.info(
        "deployment_service_startup_started",
    )

    runtime = (
        create_deployment_api_runtime(
            orchestrator=(
                deployment_orchestrator
            ),
            rollback_orchestrator=(
                rollback_orchestrator
            ),
            vercel_adapter=(
                vercel_adapter
            ),
            render_adapter=(
                render_adapter
            ),
            supabase_adapter=(
                supabase_adapter
            ),
        )
    )

    configure_deployment_api(
        runtime,
    )

    monitored_targets = [
        create_monitored_target(
            target_name=(
                "deployment-service-health"
            ),
            endpoint=(
                "http://localhost:8080/health"
            ),
            interval_seconds=30,
            metadata={
                "service": (
                    "deployment-service"
                ),
            },
        ),
    ]

    await uptime_monitor.start_monitoring(
        monitored_targets,
    )

    logger.info(
        "deployment_service_startup_completed",
    )

    yield

    logger.info(
        "deployment_service_shutdown_started",
    )

    await uptime_monitor.stop_monitoring()

    logger.info(
        "deployment_service_shutdown_completed",
    )


=====================================================
# FASTAPI APPLICATION
=====================================================

app = FastAPI(
    title=(
        "AutoCTO Deployment Service"
    ),
    description=(
        "Deployment orchestration, "
        "provider integrations, "
        "rollback management, "
        "environment management, "
        "and health monitoring."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

=====================================================
# ROUTERS
=====================================================

app.include_router(
    deployment_router,
)

=====================================================
# ROOT ENDPOINT
=====================================================


@app.get(
    "/",
)
async def root(
) -> dict[str, Any]:
    return {
        "service": (
            "autocto-deployment-service"
        ),
        "status": "running",
        "version": "1.0.0",
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# HEALTH ENDPOINT
=====================================================


@app.get(
    "/health",
)
async def healthcheck(
) -> JSONResponse:
    return JSONResponse(
        status_code=200,
        content={
            "service": (
                "deployment-service"
            ),
            "status": "healthy",
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        },
    )


=====================================================
# READINESS ENDPOINT
=====================================================


@app.get(
    "/ready",
)
async def readiness(
) -> JSONResponse:
    runtime_snapshot = (
        await health_checker.snapshot()
    )

    return JSONResponse(
        status_code=200,
        content={
            "service": (
                "deployment-service"
            ),
            "status": "ready",
            "runtime": (
                runtime_snapshot
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        },
    )


=====================================================
# METRICS ENDPOINT
=====================================================


@app.get(
    "/metrics",
)
async def metrics(
) -> dict[str, Any]:
    uptime_snapshot = (
        await uptime_monitor.snapshot()
    )

    environment_snapshot = (
        await environment_manager.snapshot()
    )

    injector_snapshot = (
        await environment_injector.snapshot()
    )

    return {
        "service": (
            "deployment-service"
        ),
        "uptime_monitor": (
            uptime_snapshot
        ),
        "environment_manager": (
            environment_snapshot
        ),
        "environment_injector": (
            injector_snapshot
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# ENVIRONMENT ENDPOINTS
=====================================================


@app.get(
    "/envs",
)
async def list_environments(
) -> dict[str, Any]:
    environments = (
        await environment_manager.list_environments()
    )

    return {
        "environments": (
            environments
        ),
        "count": len(
            environments,
        ),
    }


@app.post(
    "/envs/{environment_name}/inject",
)
async def inject_environment(
    environment_name: str,
) -> dict[str, Any]:
    result = (
        await environment_injector.inject_environment(
            environment_name=(
                environment_name
            ),
        )
    )

    return result.serialize()


@app.delete(
    "/envs/{environment_name}",
)
async def delete_environment(
    environment_name: str,
) -> dict[str, Any]:
    deleted = (
        await environment_manager.delete_environment(
            environment_name,
        )
    )

    return {
        "environment_name": (
            environment_name
        ),
        "deleted": deleted,
    }


=====================================================
# UPTIME SUMMARY ENDPOINT
=====================================================


@app.get(
    "/uptime",
)
async def uptime_summary(
) -> dict[str, Any]:
    summaries = (
        await uptime_monitor.all_summaries()
    )

    return {
        "summaries": [
            summary.serialize()
            for summary in (
                summaries
            )
        ],
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# EXCEPTION HANDLERS
=====================================================


@app.exception_handler(
    Exception,
)
async def unhandled_exception_handler(
    _request,
    exception: Exception,
) -> JSONResponse:
    logger.exception(
        "unhandled_exception",
        extra={
            "exception": str(
                exception,
            ),
        },
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": (
                "internal_server_error"
            ),
            "message": str(
                exception,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        },
    )


=====================================================
# ENTRYPOINT
=====================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=False,
        log_level="info",
    )