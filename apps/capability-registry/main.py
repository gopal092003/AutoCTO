from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

import structlog
import uvicorn
from fastapi import FastAPI

from agent_registry.agent_discovery import (
    AgentDiscovery,
)
from agent_registry.agent_discovery import (
    create_agent_discovery,
)
from agent_registry.agent_registry import (
    AgentRegistry,
)
from agent_registry.agent_registry import (
    create_agent_registry,
)
from permission_matrix.matrix_loader import (
    MatrixLoader,
)
from permission_matrix.matrix_loader import (
    create_matrix_loader,
)
from permission_matrix.permission_checker import (
    PermissionChecker,
)
from permission_matrix.permission_checker import (
    create_permission_checker,
)
from src.interfaces.registry_api import (
    router as registry_router,
)
from tool_registry.tool_registry import (
    ToolRegistry,
)
from tool_registry.tool_registry import (
    create_tool_registry,
)


logger = structlog.get_logger(__name__)


BASE_DIRECTORY = Path(
    __file__
).resolve().parent

TOOL_REGISTRY_PATH = (
    BASE_DIRECTORY
    / "tool-registry"
    / "tool_definitions.yaml"
)

AGENT_MANIFEST_PATH = (
    BASE_DIRECTORY
    / "agent-registry"
    / "agent_manifest.yaml"
)

PERMISSION_MATRIX_PATH = (
    BASE_DIRECTORY
    / "permission-matrix"
    / "matrix.yaml"
)


tool_registry: (
    ToolRegistry
    | None
) = None

agent_registry: (
    AgentRegistry
    | None
) = None

agent_discovery: (
    AgentDiscovery
    | None
) = None

matrix_loader: (
    MatrixLoader
    | None
) = None

permission_checker: (
    PermissionChecker
    | None
) = None


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:

    global tool_registry
    global agent_registry
    global agent_discovery
    global matrix_loader
    global permission_checker

    logger.info(
        "Starting capability registry service",
        extra={
            "started_at": (
                datetime.now(
                    tz=UTC,
                ).isoformat()
            ),
        },
    )

    tool_registry = (
        await create_tool_registry(
            registry_path=(
                TOOL_REGISTRY_PATH
            ),
        )
    )

    agent_registry = (
        await create_agent_registry(
            manifest_path=(
                AGENT_MANIFEST_PATH
            ),
        )
    )

    agent_discovery = (
        await create_agent_discovery(
            manifest_path=(
                AGENT_MANIFEST_PATH
            ),
        )
    )

    matrix_loader = (
        await create_matrix_loader(
            matrix_path=(
                PERMISSION_MATRIX_PATH
            ),
        )
    )

    permission_checker = (
        await create_permission_checker(
            matrix_path=(
                PERMISSION_MATRIX_PATH
            ),
        )
    )

    app.state.tool_registry = (
        tool_registry
    )

    app.state.agent_registry = (
        agent_registry
    )

    app.state.agent_discovery = (
        agent_discovery
    )

    app.state.matrix_loader = (
        matrix_loader
    )

    app.state.permission_checker = (
        permission_checker
    )

    logger.info(
        "Capability registry service started",
        extra={
            "tool_registry_loaded": (
                tool_registry
                is not None
            ),
            "agent_registry_loaded": (
                agent_registry
                is not None
            ),
            "permission_checker_loaded": (
                permission_checker
                is not None
            ),
        },
    )

    yield

    logger.info(
        "Shutting down capability registry service",
        extra={
            "shutdown_at": (
                datetime.now(
                    tz=UTC,
                ).isoformat()
            ),
        },
    )


app = FastAPI(
    title="AutoCTO Capability Registry",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(
    registry_router,
)


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, object]:

    logger.info(
        "Healthcheck requested",
        extra={},
    )

    return {
        "service": (
            "capability-registry"
        ),
        "status": "healthy",
        "timestamp": (
            datetime.now(
                tz=UTC,
            ).isoformat()
        ),
        "components": {
            "tool_registry": (
                tool_registry
                is not None
            ),
            "agent_registry": (
                agent_registry
                is not None
            ),
            "agent_discovery": (
                agent_discovery
                is not None
            ),
            "matrix_loader": (
                matrix_loader
                is not None
            ),
            "permission_checker": (
                permission_checker
                is not None
            ),
        },
    }


@app.get(
    "/metrics",
)
async def metrics(
) -> dict[str, object]:

    logger.info(
        "Capability registry metrics requested",
        extra={},
    )

    return {
        "tool_registry": (
            tool_registry
            .metrics()
            .snapshot()
            if (
                tool_registry
                is not None
            )
            else {}
        ),
        "agent_registry": (
            agent_registry
            .metrics()
            .snapshot()
            if (
                agent_registry
                is not None
            )
            else {}
        ),
        "agent_discovery": (
            agent_discovery
            .metrics()
            .snapshot()
            if (
                agent_discovery
                is not None
            )
            else {}
        ),
        "matrix_loader": (
            matrix_loader
            .metrics()
            .snapshot()
            if (
                matrix_loader
                is not None
            )
            else {}
        ),
        "permission_checker": (
            permission_checker
            .metrics()
            .snapshot()
            if (
                permission_checker
                is not None
            )
            else {}
        ),
    }


@app.get(
    "/snapshot",
)
async def snapshot(
) -> dict[str, object]:

    logger.info(
        "Capability registry snapshot requested",
        extra={},
    )

    return {
        "tool_registry": (
            tool_registry
            .snapshot()
            if (
                tool_registry
                is not None
            )
            else {}
        ),
        "agent_registry": (
            agent_registry
            .snapshot()
            if (
                agent_registry
                is not None
            )
            else {}
        ),
        "agent_discovery": (
            agent_discovery
            .snapshot()
            if (
                agent_discovery
                is not None
            )
            else {}
        ),
        "matrix_loader": (
            matrix_loader
            .snapshot()
            if (
                matrix_loader
                is not None
            )
            else {}
        ),
        "permission_checker": (
            permission_checker
            .snapshot()
            if (
                permission_checker
                is not None
            )
            else {}
        ),
    }


def create_application() -> FastAPI:

    logger.info(
        "Creating FastAPI application",
        extra={},
    )

    return app


if __name__ == "__main__":

    logger.info(
        "Launching capability registry service",
        extra={
            "host": "0.0.0.0",
            "port": 8010,
        },
    )

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8010,
        reload=False,
    )