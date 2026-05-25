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

from fastapi import FastAPI

=====================================================
# LOCAL IMPORTS
=====================================================

from application.run_agent_code import (
    AgentCodeRunner,
)
from application.run_agent_code import (
    create_agent_code_runner,
)
from application.teardown_sandbox import (
    SandboxTeardownService,
)
from application.teardown_sandbox import (
    create_sandbox_teardown_service,
)
from domain.SandboxPolicy import (
    SandboxPolicy,
)
from domain.SandboxPolicy import (
    create_sandbox_policy,
)
from infrastructure.docker.container_runner import (
    DockerContainerRunner,
)
from infrastructure.docker.container_runner import (
    create_docker_container_runner,
)
from infrastructure.firecracker.vm_launcher import (
    FirecrackerVMLauncher,
)
from infrastructure.firecracker.vm_launcher import (
    create_firecracker_vm_launcher,
)
from infrastructure.gvisor.runsc_adapter import (
    RunscAdapter,
)
from infrastructure.gvisor.runsc_adapter import (
    create_runsc_adapter,
)
from filesystem.overlay_fs import (
    OverlayFilesystemManager,
)
from filesystem.overlay_fs import (
    create_overlay_filesystem_manager,
)
from interfaces.sandbox_api import (
    configure_sandbox_api,
)
from interfaces.sandbox_api import (
    create_sandbox_api_runtime,
)
from interfaces.sandbox_api import (
    router as sandbox_router,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(
    __name__,
)

=====================================================
# SANDBOX RUNTIME
=====================================================


class SandboxRuntime:
    def __init__(
        self,
        docker_runner: (
            DockerContainerRunner
        ),
        firecracker_launcher: (
            FirecrackerVMLauncher
        ),
        runsc_adapter: (
            RunscAdapter
        ),
        overlay_manager: (
            OverlayFilesystemManager
        ),
        policy: SandboxPolicy,
        runner: AgentCodeRunner,
        teardown_service: (
            SandboxTeardownService
        ),
    ) -> None:
        self.docker_runner = (
            docker_runner
        )

        self.firecracker_launcher = (
            firecracker_launcher
        )

        self.runsc_adapter = (
            runsc_adapter
        )

        self.overlay_manager = (
            overlay_manager
        )

        self.policy = policy

        self.runner = runner

        self.teardown_service = (
            teardown_service
        )

        self.started_at = (
            datetime.now(
                UTC,
            )
        )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "sandbox-runtime"
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "docker_runner": (
                await self.docker_runner.snapshot()
            ),
            "firecracker_launcher": (
                await self.firecracker_launcher.snapshot()
            ),
            "runsc_adapter": (
                await self.runsc_adapter.snapshot()
            ),
            "overlay_manager": (
                await self.overlay_manager.snapshot()
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# GLOBAL RUNTIME
=====================================================

runtime: (
    SandboxRuntime | None
) = None

=====================================================
# LIFESPAN
=====================================================


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    global runtime

    logger.info(
        "sandbox_runtime_startup_started",
    )

    docker_runner = (
        await create_docker_container_runner()
    )

    firecracker_launcher = (
        create_firecracker_vm_launcher()
    )

    runsc_adapter = (
        create_runsc_adapter()
    )

    overlay_manager = (
        create_overlay_filesystem_manager()
    )

    policy = (
        create_sandbox_policy()
    )

    runner = (
        create_agent_code_runner()
    )

    teardown_service = (
        create_sandbox_teardown_service()
    )

    runtime = SandboxRuntime(
        docker_runner=(
            docker_runner
        ),
        firecracker_launcher=(
            firecracker_launcher
        ),
        runsc_adapter=(
            runsc_adapter
        ),
        overlay_manager=(
            overlay_manager
        ),
        policy=policy,
        runner=runner,
        teardown_service=(
            teardown_service
        ),
    )

    api_runtime = (
        create_sandbox_api_runtime(
            runner=runner,
            policy=policy,
            teardown_service=(
                teardown_service
            ),
        )
    )

    configure_sandbox_api(
        runtime=api_runtime,
    )

    logger.info(
        "sandbox_runtime_startup_completed",
    )

    yield

    logger.info(
        "sandbox_runtime_shutdown_started",
    )

    await docker_runner.close()

    logger.info(
        "sandbox_runtime_shutdown_completed",
    )


=====================================================
# FASTAPI APPLICATION
=====================================================

app = FastAPI(
    title="AutoCTO Sandbox Runtime",
    version="1.0.0",
    lifespan=lifespan,
)

=====================================================
# ROUTERS
=====================================================

app.include_router(
    sandbox_router,
)

=====================================================
# HEALTH ENDPOINT
=====================================================


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, Any]:
    return {
        "status": "healthy",
        "service": (
            "sandbox-runtime"
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# DIAGNOSTICS ENDPOINT
=====================================================


@app.get(
    "/v1/diagnostics",
)
async def diagnostics(
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "status": (
                "runtime_unavailable"
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    return await runtime.snapshot()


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
            "AutoCTO Sandbox Runtime"
        ),
        "version": "1.0.0",
        "status": "running",
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }