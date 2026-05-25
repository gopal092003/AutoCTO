from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
import os
from contextlib import asynccontextmanager
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import uvicorn
from fastapi import FastAPI

=====================================================
# LOCAL IMPORTS
=====================================================

from api.export import (
    configure_audit_export_service,
)
from api.export import (
    create_audit_export_service,
)
from api.export import (
    router as export_router,
)
from api.query import (
    configure_audit_query_service,
)
from api.query import (
    create_audit_query_service,
)
from api.query import (
    router as query_router,
)
from collectors.agent_events import (
    AgentEventCollector,
)
from collectors.agent_events import (
    create_agent_event_collector,
)
from collectors.deployment_events import (
    DeploymentEventCollector,
)
from collectors.deployment_events import (
    create_deployment_event_collector,
)
from collectors.workflow_events import (
    WorkflowEventCollector,
)
from collectors.workflow_events import (
    create_workflow_event_collector,
)
from storage.append_log import (
    AppendAuditLogger,
)
from storage.append_log import (
    create_append_audit_logger,
)
from storage.s3_archiver import (
    S3AuditArchiver,
)
from storage.s3_archiver import (
    create_s3_audit_archiver,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(
    __name__,
)

=====================================================
# AUDIT SERVICE RUNTIME
=====================================================


class AuditServiceRuntime:
    def __init__(
        self,
        audit_logger: (
            AppendAuditLogger
        ),
        s3_archiver: (
            S3AuditArchiver
        ),
        agent_event_collector: (
            AgentEventCollector
        ),
        workflow_event_collector: (
            WorkflowEventCollector
        ),
        deployment_event_collector: (
            DeploymentEventCollector
        ),
    ) -> None:
        self.audit_logger = (
            audit_logger
        )

        self.s3_archiver = (
            s3_archiver
        )

        self.agent_event_collector = (
            agent_event_collector
        )

        self.workflow_event_collector = (
            workflow_event_collector
        )

        self.deployment_event_collector = (
            deployment_event_collector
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
                "audit-service"
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "audit_logger": (
                await self.audit_logger.snapshot()
            ),
            "s3_archiver": (
                await self.s3_archiver.snapshot()
            ),
            "agent_event_collector": (
                await self.agent_event_collector.snapshot()
            ),
            "workflow_event_collector": (
                await self.workflow_event_collector.snapshot()
            ),
            "deployment_event_collector": (
                await self.deployment_event_collector.snapshot()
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
    AuditServiceRuntime | None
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
        "audit_service_startup_started",
    )

    audit_log_directory = (
        os.getenv(
            "AUDIT_LOG_DIRECTORY",
            "/tmp/autocto-audit-logs",
        )
    )

    aws_region = os.getenv(
        "AWS_REGION",
        "us-east-1",
    )

    audit_logger = (
        create_append_audit_logger(
            log_directory=(
                audit_log_directory
            ),
        )
    )

    s3_archiver = (
        create_s3_audit_archiver(
            aws_region=(
                aws_region
            ),
        )
    )

    agent_event_collector = (
        create_agent_event_collector(
            audit_logger=(
                audit_logger
            ),
        )
    )

    workflow_event_collector = (
        create_workflow_event_collector(
            audit_logger=(
                audit_logger
            ),
        )
    )

    deployment_event_collector = (
        create_deployment_event_collector(
            audit_logger=(
                audit_logger
            ),
        )
    )

    runtime = AuditServiceRuntime(
        audit_logger=(
            audit_logger
        ),
        s3_archiver=(
            s3_archiver
        ),
        agent_event_collector=(
            agent_event_collector
        ),
        workflow_event_collector=(
            workflow_event_collector
        ),
        deployment_event_collector=(
            deployment_event_collector
        ),
    )

    query_service = (
        create_audit_query_service(
            audit_directory=(
                audit_log_directory
            ),
        )
    )

    export_service = (
        create_audit_export_service(
            query_service=(
                query_service
            ),
        )
    )

    configure_audit_query_service(
        service=query_service,
    )

    configure_audit_export_service(
        service=export_service,
    )

    logger.info(
        "audit_service_startup_completed",
        extra={
            "audit_log_directory": (
                audit_log_directory
            ),
            "aws_region": (
                aws_region
            ),
        },
    )

    yield

    logger.info(
        "audit_service_shutdown_completed",
    )


=====================================================
# FASTAPI APPLICATION
=====================================================

app = FastAPI(
    title="AutoCTO Audit Service",
    version="1.0.0",
    lifespan=lifespan,
)

=====================================================
# ROUTERS
=====================================================

app.include_router(
    query_router,
)

app.include_router(
    export_router,
)

=====================================================
# HEALTHCHECK
=====================================================


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, Any]:
    global runtime

    return {
        "status": (
            "healthy"
            if runtime is not None
            else "initializing"
        ),
        "service": (
            "audit-service"
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# DIAGNOSTICS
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
# AGENT EVENT INGESTION
=====================================================


@app.post(
    "/v1/events/agent",
)
async def ingest_agent_event(
    payload: dict[str, Any],
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "error": (
                "runtime_unavailable"
            ),
        }

    from collectors.agent_events import (
        CollectAgentEventRequest,
    )

    request = (
        CollectAgentEventRequest(
            event_type=payload[
                "event_type"
            ],
            tenant_id=payload[
                "tenant_id"
            ],
            project_id=payload[
                "project_id"
            ],
            execution_id=payload[
                "execution_id"
            ],
            agent_id=payload[
                "agent_id"
            ],
            agent_role=payload[
                "agent_role"
            ],
            service_name=payload[
                "service_name"
            ],
            payload=payload.get(
                "payload",
                {},
            ),
            metadata=payload.get(
                "metadata",
                {},
            ),
        )
    )

    response = (
        await runtime.agent_event_collector.collect_event(
            request=request,
        )
    )

    return {
        "result": (
            response.serialize_response()
        ),
    }


=====================================================
# WORKFLOW EVENT INGESTION
=====================================================


@app.post(
    "/v1/events/workflow",
)
async def ingest_workflow_event(
    payload: dict[str, Any],
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "error": (
                "runtime_unavailable"
            ),
        }

    from collectors.workflow_events import (
        CollectWorkflowEventRequest,
    )

    request = (
        CollectWorkflowEventRequest(
            workflow_id=payload[
                "workflow_id"
            ],
            workflow_name=payload[
                "workflow_name"
            ],
            execution_id=payload[
                "execution_id"
            ],
            tenant_id=payload[
                "tenant_id"
            ],
            project_id=payload[
                "project_id"
            ],
            event_type=payload[
                "event_type"
            ],
            status=payload[
                "status"
            ],
            orchestrator=payload[
                "orchestrator"
            ],
            payload=payload.get(
                "payload",
                {},
            ),
            stage_id=payload.get(
                "stage_id",
            ),
            stage_name=payload.get(
                "stage_name",
            ),
            metadata=payload.get(
                "metadata",
                {},
            ),
        )
    )

    response = (
        await runtime.workflow_event_collector.collect_event(
            request=request,
        )
    )

    return {
        "result": (
            response.serialize_response()
        ),
    }


=====================================================
# DEPLOYMENT EVENT INGESTION
=====================================================


@app.post(
    "/v1/events/deployment",
)
async def ingest_deployment_event(
    payload: dict[str, Any],
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "error": (
                "runtime_unavailable"
            ),
        }

    from collectors.deployment_events import (
        CollectDeploymentEventRequest,
    )

    request = (
        CollectDeploymentEventRequest(
            deployment_id=payload[
                "deployment_id"
            ],
            deployment_name=payload[
                "deployment_name"
            ],
            deployment_version=payload[
                "deployment_version"
            ],
            environment=payload[
                "environment"
            ],
            tenant_id=payload[
                "tenant_id"
            ],
            project_id=payload[
                "project_id"
            ],
            orchestrator=payload[
                "orchestrator"
            ],
            deployment_status=payload[
                "deployment_status"
            ],
            deployment_strategy=payload[
                "deployment_strategy"
            ],
            payload=payload.get(
                "payload",
                {},
            ),
            execution_id=payload.get(
                "execution_id",
            ),
            actor_id=payload.get(
                "actor_id",
            ),
            metadata=payload.get(
                "metadata",
                {},
            ),
        )
    )

    response = (
        await runtime.deployment_event_collector.collect_event(
            request=request,
        )
    )

    return {
        "result": (
            response.serialize_response()
        ),
    }


=====================================================
# APPLICATION ENTRYPOINT
=====================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8096,
        reload=False,
    )