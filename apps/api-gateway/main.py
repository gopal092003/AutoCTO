"""
=========================================================
AutoCTO API Gateway
=========================================================
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from autocto_api_gateway.config import (
    Settings,
)
from autocto_api_gateway.dependencies.cache import (
    initialize_cache,
)
from autocto_api_gateway.dependencies.cache import (
    shutdown_cache,
)
from autocto_api_gateway.dependencies.db import (
    initialize_dependencies,
)
from autocto_api_gateway.dependencies.db import (
    shutdown_dependencies,
)
from autocto_api_gateway.src.interfaces.middleware.auth import (
    JWTAuthMiddleware,
)
from autocto_api_gateway.src.interfaces.middleware.cors import (
    setup_cors,
)
from autocto_api_gateway.src.interfaces.middleware.rate_limiter import (
    RateLimiterMiddleware,
)
from autocto_api_gateway.src.interfaces.middleware.request_id import (
    RequestIDMiddleware,
)
from autocto_api_gateway.src.interfaces.middleware.tenant_context import (
    TenantContextMiddleware,
)
from autocto_api_gateway.src.interfaces.routers.internal.admin import (
    router as admin_router,
)
from autocto_api_gateway.src.interfaces.routers.internal.ops import (
    router as ops_router,
)
from autocto_api_gateway.src.interfaces.routers.v1.agents import (
    router as agents_router,
)
from autocto_api_gateway.src.interfaces.routers.v1.audit import (
    router as audit_router,
)
from autocto_api_gateway.src.interfaces.routers.v1.deployments import (
    router as deployments_router,
)
from autocto_api_gateway.src.interfaces.routers.v1.health import (
    router as health_router,
)
from autocto_api_gateway.src.interfaces.routers.v1.projects import (
    router as projects_router,
)
from autocto_api_gateway.src.interfaces.routers.v1.workflows import (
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
Application Lifespan
=========================================================
"""


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    """
    Application startup/shutdown lifecycle.
    """

    logger.info(
        "Initializing AutoCTO API Gateway"
    )

    try:
        await initialize_dependencies()

        await initialize_cache()

        logger.info(
            "Infrastructure initialized"
        )

        yield

    finally:
        logger.info(
            "Shutting down AutoCTO API Gateway"
        )

        await shutdown_cache()

        await shutdown_dependencies()

        logger.info(
            "Infrastructure shutdown complete"
        )


"""
=========================================================
FastAPI Application
=========================================================
"""

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AutoCTO API Gateway"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    debug=settings.DEBUG,
    lifespan=lifespan,
)


"""
=========================================================
Middleware
=========================================================
"""

app.add_middleware(
    RequestIDMiddleware,
)

app.add_middleware(
    JWTAuthMiddleware,
    secret_key=(
        settings.JWT_SECRET_KEY
    ),
    algorithm=(
        settings.JWT_ALGORITHM
    ),
    issuer=getattr(
        settings,
        "JWT_ISSUER",
        None,
    ),
    audience=getattr(
        settings,
        "JWT_AUDIENCE",
        None,
    ),
)

app.add_middleware(
    TenantContextMiddleware,
    enforce_tenant=True,
)

"""
=========================================================
Rate Limiting
=========================================================
"""

from autocto_api_gateway.dependencies.cache import (
    get_cache,
)


async def _build_rate_limiter():
    cache = await get_cache()

    return RateLimiterMiddleware(
        app,
        redis=cache,
    )


"""
=========================================================
CORS
=========================================================
"""

setup_cors(
    app,
    environment=(
        settings.ENVIRONMENT
    ),
    frontend_url=getattr(
        settings,
        "FRONTEND_URL",
        None,
    ),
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
    projects_router
)

app.include_router(
    agents_router
)

app.include_router(
    workflows_router
)

app.include_router(
    deployments_router
)

app.include_router(
    audit_router
)

app.include_router(
    admin_router
)

app.include_router(
    ops_router
)


"""
=========================================================
Global Exception Handlers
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
    Handle domain validation errors.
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
            "error": "validation_error",
            "message": str(exc),
        },
    )


@app.exception_handler(
    Exception
)
async def unhandled_exception_handler(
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
                "Unexpected server error"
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
        "environment": (
            settings.ENVIRONMENT
        ),
        "status": "ok",
    }


"""
=========================================================
Startup Verification
=========================================================
"""


@app.on_event(
    "startup"
)
async def startup_event():
    """
    Additional startup checks.
    """

    logger.info(
        "Application startup complete"
    )


@app.on_event(
    "shutdown"
)
async def shutdown_event():
    """
    Additional shutdown hooks.
    """

    logger.info(
        "Application shutdown complete"
    )


"""
=========================================================
Entrypoint
=========================================================
"""

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        workers=1,
        log_level="info",
    )