from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

import structlog
import uvicorn
from fastapi import FastAPI

from loader.discovery import (
    PluginDiscovery,
)
from loader.discovery import (
    create_plugin_discovery,
)
from loader.loader import (
    PluginLoader,
)
from loader.loader import (
    create_plugin_loader,
)
from registry.registry import (
    PluginRegistry,
)
from registry.registry import (
    create_plugin_registry,
)
from registry.versioning import (
    PluginVersionRegistry,
)
from sandbox.isolation import (
    SandboxIsolationManager,
)
from sandbox.isolation import (
    create_sandbox_isolation_manager,
)
from sandbox.wasm_sandbox import (
    WasmSandboxManager,
)
from sandbox.wasm_sandbox import (
    create_wasm_sandbox_manager,
)


logger = structlog.get_logger(__name__)


BASE_DIRECTORY = Path(
    __file__
).resolve().parent


plugin_registry: (
    PluginRegistry
    | None
) = None

plugin_discovery: (
    PluginDiscovery
    | None
) = None

plugin_loader: (
    PluginLoader
    | None
) = None

sandbox_isolation_manager: (
    SandboxIsolationManager
    | None
) = None

wasm_sandbox_manager: (
    WasmSandboxManager
    | None
) = None

version_registry: (
    PluginVersionRegistry
    | None
) = None


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:

    global plugin_registry
    global plugin_discovery
    global plugin_loader
    global sandbox_isolation_manager
    global wasm_sandbox_manager
    global version_registry

    logger.info(
        "Starting plugin service",
        extra={
            "started_at": (
                datetime.now(
                    tz=UTC,
                ).isoformat()
            ),
        },
    )

    plugin_registry = (
        create_plugin_registry()
    )

    plugin_discovery = (
        create_plugin_discovery()
    )

    plugin_loader = (
        create_plugin_loader(
            discovery=(
                plugin_discovery
            ),
        )
    )

    sandbox_isolation_manager = (
        create_sandbox_isolation_manager()
    )

    wasm_sandbox_manager = (
        create_wasm_sandbox_manager()
    )

    version_registry = (
        plugin_registry
        .version_registry
    )

    app.state.plugin_registry = (
        plugin_registry
    )

    app.state.plugin_discovery = (
        plugin_discovery
    )

    app.state.plugin_loader = (
        plugin_loader
    )

    app.state.sandbox_isolation_manager = (
        sandbox_isolation_manager
    )

    app.state.wasm_sandbox_manager = (
        wasm_sandbox_manager
    )

    app.state.version_registry = (
        version_registry
    )

    logger.info(
        "Plugin service started",
        extra={
            "plugin_registry_ready": (
                plugin_registry
                is not None
            ),
            "plugin_discovery_ready": (
                plugin_discovery
                is not None
            ),
            "plugin_loader_ready": (
                plugin_loader
                is not None
            ),
            "sandbox_isolation_ready": (
                sandbox_isolation_manager
                is not None
            ),
            "wasm_sandbox_ready": (
                wasm_sandbox_manager
                is not None
            ),
        },
    )

    yield

    logger.info(
        "Shutting down plugin service",
        extra={
            "shutdown_at": (
                datetime.now(
                    tz=UTC,
                ).isoformat()
            ),
        },
    )


app = FastAPI(
    title="AutoCTO Plugin Service",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, object]:

    logger.info(
        "Plugin service healthcheck requested",
        extra={},
    )

    return {
        "service": (
            "plugin-service"
        ),
        "status": "healthy",
        "timestamp": (
            datetime.now(
                tz=UTC,
            ).isoformat()
        ),
        "components": {
            "plugin_registry": (
                plugin_registry
                is not None
            ),
            "plugin_discovery": (
                plugin_discovery
                is not None
            ),
            "plugin_loader": (
                plugin_loader
                is not None
            ),
            "sandbox_isolation_manager": (
                sandbox_isolation_manager
                is not None
            ),
            "wasm_sandbox_manager": (
                wasm_sandbox_manager
                is not None
            ),
            "version_registry": (
                version_registry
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
        "Plugin service metrics requested",
        extra={},
    )

    return {
        "plugin_registry": (
            plugin_registry
            .metrics()
            .snapshot()
            if (
                plugin_registry
                is not None
            )
            else {}
        ),
        "plugin_discovery": (
            plugin_discovery
            .metrics()
            .snapshot()
            if (
                plugin_discovery
                is not None
            )
            else {}
        ),
        "plugin_loader": (
            plugin_loader
            .metrics()
            .snapshot()
            if (
                plugin_loader
                is not None
            )
            else {}
        ),
        "sandbox_isolation_manager": (
            sandbox_isolation_manager
            .metrics()
            .snapshot()
            if (
                sandbox_isolation_manager
                is not None
            )
            else {}
        ),
        "wasm_sandbox_manager": (
            wasm_sandbox_manager
            .metrics()
            .snapshot()
            if (
                wasm_sandbox_manager
                is not None
            )
            else {}
        ),
        "version_registry": (
            version_registry
            .metrics()
            .snapshot()
            if (
                version_registry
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
        "Plugin service snapshot requested",
        extra={},
    )

    return {
        "plugin_registry": (
            plugin_registry
            .snapshot()
            if (
                plugin_registry
                is not None
            )
            else {}
        ),
        "plugin_discovery": (
            plugin_discovery
            .snapshot()
            if (
                plugin_discovery
                is not None
            )
            else {}
        ),
        "plugin_loader": (
            plugin_loader
            .snapshot()
            if (
                plugin_loader
                is not None
            )
            else {}
        ),
        "sandbox_isolation_manager": (
            sandbox_isolation_manager
            .snapshot()
            if (
                sandbox_isolation_manager
                is not None
            )
            else {}
        ),
        "wasm_sandbox_manager": (
            wasm_sandbox_manager
            .snapshot()
            if (
                wasm_sandbox_manager
                is not None
            )
            else {}
        ),
        "version_registry": (
            version_registry
            .snapshot()
            if (
                version_registry
                is not None
            )
            else {}
        ),
    }


def create_application() -> FastAPI:

    logger.info(
        "Creating plugin service application",
        extra={},
    )

    return app


if __name__ == "__main__":

    logger.info(
        "Launching plugin service",
        extra={
            "host": "0.0.0.0",
            "port": 8011,
        },
    )

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8011,
        reload=False,
    )