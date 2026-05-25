from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

from fastapi import APIRouter
from fastapi import HTTPException
from pydantic import BaseModel
from pydantic import Field

=====================================================
# LOCAL IMPORTS
=====================================================

from application.run_agent_code import (
    AgentCodeRunner,
)
from application.run_agent_code import (
    RunAgentCodeRequest,
)
from application.teardown_sandbox import (
    SandboxTeardownService,
)
from application.teardown_sandbox import (
    TeardownSandboxRequest,
)
from domain.Sandbox import Sandbox
from domain.Sandbox import SandboxRuntime
from domain.Sandbox import create_sandbox
from domain.SandboxPolicy import (
    SandboxPolicy,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# API ROUTER
=====================================================

router = APIRouter(
    prefix="/v1/sandboxes",
    tags=[
        "sandboxes",
    ],
)

=====================================================
# IN-MEMORY SANDBOX STORE
=====================================================

sandbox_registry: dict[
    str,
    Sandbox
] = {}

=====================================================
# REQUEST MODELS
=====================================================


class CreateSandboxRequestModel(
    BaseModel,
):
    image: str = Field(
        ...,
        description=(
            "Container or VM image"
        ),
    )

    workspace_path: str = Field(
        ...,
        description=(
            "Sandbox workspace path"
        ),
    )

    runtime: str = Field(
        default="docker",
    )


class RunCodeRequestModel(
    BaseModel,
):
    command: str

    requested_domains: (
        list[str]
    ) = Field(
        default_factory=list,
    )

    requested_paths: (
        list[str]
    ) = Field(
        default_factory=list,
    )

    execution_timeout_seconds: int = (
        300
    )


class TeardownSandboxRequestModel(
    BaseModel,
):
    remove_workspace: bool = True

    force: bool = False


=====================================================
# API DEPENDENCY RUNTIME
=====================================================


@dataclass(slots=True)
class SandboxAPIRuntime:
    runner: AgentCodeRunner

    policy: SandboxPolicy

    teardown_service: (
        SandboxTeardownService
    )

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "sandbox_count": len(
                sandbox_registry,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# GLOBAL API RUNTIME
=====================================================

api_runtime: (
    SandboxAPIRuntime | None
) = None

=====================================================
# CONFIGURATION
=====================================================


def configure_sandbox_api(
    runtime: SandboxAPIRuntime,
) -> None:
    global api_runtime

    api_runtime = runtime

    logger.info(
        "sandbox_api_configured",
    )


=====================================================
# CREATE SANDBOX
=====================================================


@router.post(
    "",
)
async def create_sandbox_endpoint(
    request: (
        CreateSandboxRequestModel
    ),
) -> dict[str, Any]:
    logger.info(
        "sandbox_create_request_received",
        extra={
            "image": request.image,
            "runtime": (
                request.runtime
            ),
        },
    )

    runtime = SandboxRuntime(
        request.runtime,
    )

    sandbox = create_sandbox(
        image=request.image,
        workspace_path=(
            request.workspace_path
        ),
        runtime=runtime,
    )

    await sandbox.start()

    sandbox_registry[
        sandbox.sandbox_id
    ] = sandbox

    logger.info(
        "sandbox_created",
        extra={
            "sandbox": (
                sandbox.snapshot()
            ),
        },
    )

    return {
        "sandbox": (
            sandbox.serialize_sandbox()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# LIST SANDBOXES
=====================================================


@router.get(
    "",
)
async def list_sandboxes_endpoint(
) -> dict[str, Any]:
    sandboxes = [
        sandbox.serialize_sandbox()
        for sandbox in (
            sandbox_registry.values()
        )
    ]

    return {
        "sandbox_count": len(
            sandboxes,
        ),
        "sandboxes": sandboxes,
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# GET SANDBOX
=====================================================


@router.get(
    "/{sandbox_id}",
)
async def get_sandbox_endpoint(
    sandbox_id: str,
) -> dict[str, Any]:
    sandbox = sandbox_registry.get(
        sandbox_id,
    )

    if sandbox is None:
        raise HTTPException(
            status_code=404,
            detail="sandbox_not_found",
        )

    return {
        "sandbox": (
            sandbox.serialize_sandbox()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# RUN CODE
=====================================================


@router.post(
    "/{sandbox_id}/execute",
)
async def run_code_endpoint(
    sandbox_id: str,
    request: RunCodeRequestModel,
) -> dict[str, Any]:
    global api_runtime

    if api_runtime is None:
        raise HTTPException(
            status_code=503,
            detail="api_runtime_unavailable",
        )

    sandbox = sandbox_registry.get(
        sandbox_id,
    )

    if sandbox is None:
        raise HTTPException(
            status_code=404,
            detail="sandbox_not_found",
        )

    logger.info(
        "sandbox_execution_request_received",
        extra={
            "sandbox_id": (
                sandbox_id
            ),
            "command": (
                request.command
            ),
        },
    )

    execution_request = (
        RunAgentCodeRequest(
            sandbox=sandbox,
            policy=(
                api_runtime.policy
            ),
            command=request.command,
            requested_domains=(
                request.requested_domains
            ),
            requested_paths=(
                request.requested_paths
            ),
            execution_timeout_seconds=(
                request.execution_timeout_seconds
            ),
        )
    )

    result = (
        await api_runtime.runner.run(
            request=(
                execution_request
            ),
        )
    )

    return {
        "result": (
            result.serialize_result()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# STOP SANDBOX
=====================================================


@router.post(
    "/{sandbox_id}/stop",
)
async def stop_sandbox_endpoint(
    sandbox_id: str,
) -> dict[str, Any]:
    sandbox = sandbox_registry.get(
        sandbox_id,
    )

    if sandbox is None:
        raise HTTPException(
            status_code=404,
            detail="sandbox_not_found",
        )

    await sandbox.stop()

    logger.info(
        "sandbox_stopped_via_api",
        extra={
            "sandbox_id": (
                sandbox_id
            ),
        },
    )

    return {
        "sandbox": (
            sandbox.serialize_sandbox()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# TEARDOWN SANDBOX
=====================================================


@router.delete(
    "/{sandbox_id}",
)
async def teardown_sandbox_endpoint(
    sandbox_id: str,
    request: (
        TeardownSandboxRequestModel
    ),
) -> dict[str, Any]:
    global api_runtime

    if api_runtime is None:
        raise HTTPException(
            status_code=503,
            detail="api_runtime_unavailable",
        )

    sandbox = sandbox_registry.get(
        sandbox_id,
    )

    if sandbox is None:
        raise HTTPException(
            status_code=404,
            detail="sandbox_not_found",
        )

    teardown_request = (
        TeardownSandboxRequest(
            sandbox=sandbox,
            remove_workspace=(
                request.remove_workspace
            ),
            force=request.force,
        )
    )

    result = (
        await api_runtime.teardown_service.teardown(
            request=(
                teardown_request
            ),
        )
    )

    sandbox_registry.pop(
        sandbox_id,
        None,
    )

    logger.info(
        "sandbox_teardown_completed_via_api",
        extra={
            "sandbox_id": (
                sandbox_id
            ),
        },
    )

    return {
        "result": (
            result.serialize_result()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# SANDBOX DIAGNOSTICS
=====================================================


@router.get(
    "/diagnostics/runtime",
)
async def sandbox_runtime_diagnostics(
) -> dict[str, Any]:
    global api_runtime

    if api_runtime is None:
        raise HTTPException(
            status_code=503,
            detail="api_runtime_unavailable",
        )

    return await api_runtime.snapshot()


=====================================================
# FACTORY
=====================================================


def create_sandbox_api_runtime(
    runner: AgentCodeRunner,
    policy: SandboxPolicy,
    teardown_service: (
        SandboxTeardownService
    ),
) -> SandboxAPIRuntime:
    return SandboxAPIRuntime(
        runner=runner,
        policy=policy,
        teardown_service=(
            teardown_service
        ),
    )