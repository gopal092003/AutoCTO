from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
import os
from contextlib import asynccontextmanager
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import uvicorn
from fastapi import FastAPI

=====================================================
# LOCAL IMPORTS
=====================================================

from application.approve_deployment import (
    create_deployment_approval_service,
)
from application.evaluate_policy import (
    create_policy_evaluator,
)
from application.enforce_ai_policy import (
    create_ai_policy_enforcement_service,
)
from infrastructure.opa_client import (
    OPAClient,
)
from infrastructure.opa_client import (
    create_opa_client,
)
from interfaces.policy_api import (
    configure_policy_api,
)
from interfaces.policy_api import (
    create_policy_api_runtime,
)
from interfaces.policy_api import (
    router as policy_router,
)
from runtime_enforcement.decision_logger import (
    PolicyDecisionLogger,
)
from runtime_enforcement.decision_logger import (
    create_policy_decision_logger,
)
from runtime_enforcement.interceptor import (
    RuntimePolicyInterceptor,
)
from runtime_enforcement.interceptor import (
    create_runtime_policy_interceptor,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(
    __name__,
)

=====================================================
# POLICY ENGINE RUNTIME
=====================================================


class PolicyEngineRuntime:
    def __init__(
        self,
        opa_client: OPAClient,
        interceptor: (
            RuntimePolicyInterceptor
        ),
        decision_logger: (
            PolicyDecisionLogger
        ),
    ) -> None:
        self.opa_client = (
            opa_client
        )

        self.interceptor = (
            interceptor
        )

        self.decision_logger = (
            decision_logger
        )

        self.policy_evaluator = (
            create_policy_evaluator()
        )

        self.approval_service = (
            create_deployment_approval_service()
        )

        self.ai_policy_service = (
            create_ai_policy_enforcement_service()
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
                "policy-engine"
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "opa_client": (
                await self.opa_client.snapshot()
            ),
            "interceptor": (
                await self.interceptor.snapshot()
            ),
            "decision_logger": (
                await self.decision_logger.snapshot()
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
    PolicyEngineRuntime | None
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
        "policy_engine_startup_started",
    )

    opa_base_url = os.getenv(
        "OPA_BASE_URL",
        "http://localhost:8181",
    )

    policy_log_directory = (
        os.getenv(
            "POLICY_LOG_DIRECTORY",
            "/tmp/autocto-policy-logs",
        )
    )

    opa_client = (
        create_opa_client(
            base_url=(
                opa_base_url
            ),
        )
    )

    interceptor = (
        create_runtime_policy_interceptor(
            opa_client=(
                opa_client
            ),
        )
    )

    decision_logger = (
        create_policy_decision_logger(
            log_directory=(
                policy_log_directory
            ),
        )
    )

    runtime = (
        PolicyEngineRuntime(
            opa_client=(
                opa_client
            ),
            interceptor=(
                interceptor
            ),
            decision_logger=(
                decision_logger
            ),
        )
    )

    api_runtime = (
        create_policy_api_runtime(
            evaluator=(
                runtime.policy_evaluator
            ),
            approval_service=(
                runtime.approval_service
            ),
            ai_policy_service=(
                runtime.ai_policy_service
            ),
        )
    )

    configure_policy_api(
        runtime=api_runtime,
    )

    logger.info(
        "policy_engine_startup_completed",
        extra={
            "opa_base_url": (
                opa_base_url
            ),
            "policy_log_directory": (
                policy_log_directory
            ),
        },
    )

    yield

    logger.info(
        "policy_engine_shutdown_started",
    )

    if runtime is not None:
        await runtime.opa_client.close()

    logger.info(
        "policy_engine_shutdown_completed",
    )


=====================================================
# FASTAPI APPLICATION
=====================================================

app = FastAPI(
    title="AutoCTO Policy Engine",
    version="1.0.0",
    lifespan=lifespan,
)

=====================================================
# ROUTERS
=====================================================

app.include_router(
    policy_router,
)

=====================================================
# HEALTH ENDPOINT
=====================================================


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "status": "initializing",
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    opa_healthy = (
        await runtime.opa_client.healthcheck()
    )

    return {
        "status": (
            "healthy"
            if opa_healthy
            else "degraded"
        ),
        "service": (
            "policy-engine"
        ),
        "opa_healthy": (
            opa_healthy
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
async def diagnostics_endpoint(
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

    return (
        await runtime.snapshot()
    )


=====================================================
# POLICY INTERCEPT ENDPOINT
=====================================================


@app.post(
    "/v1/intercept",
)
async def intercept_policy_endpoint(
    payload: dict[str, Any],
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "error": (
                "runtime_unavailable"
            ),
        }

    policy_path = payload.get(
        "policy_path",
    )

    if not policy_path:
        return {
            "error": (
                "policy_path_required"
            ),
        }

    from runtime_enforcement.interceptor import (
        RuntimeInterceptionRequest,
    )

    request = (
        RuntimeInterceptionRequest(
            policy_path=policy_path,
            execution_id=payload.get(
                "execution_id",
            ),
            payload=payload.get(
                "input",
                {},
            ),
            metadata=payload.get(
                "metadata",
                {},
            ),
        )
    )

    result = (
        await runtime.interceptor.intercept(
            request=request,
        )
    )

    await runtime.decision_logger.log_decision(
        result=result,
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
# POLICY LOGS ENDPOINT
=====================================================


@app.get(
    "/v1/logs",
)
async def list_policy_logs_endpoint(
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "error": (
                "runtime_unavailable"
            ),
        }

    logs = (
        await runtime.decision_logger.list_recent_logs(
            limit=50,
        )
    )

    return {
        "logs": logs,
        "count": len(
            logs,
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# APPLICATION ENTRYPOINT
=====================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8095,
        reload=False,
    )