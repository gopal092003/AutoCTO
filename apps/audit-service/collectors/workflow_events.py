from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# LOCAL IMPORTS
=====================================================

from storage.append_log import (
    AppendAuditLogRequest,
)
from storage.append_log import (
    AppendAuditLogResponse,
)
from storage.append_log import (
    AppendAuditLogger,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# WORKFLOW EVENT
=====================================================


@dataclass(slots=True)
class WorkflowEvent:
    event_id: str

    workflow_id: str

    workflow_name: str

    execution_id: str

    tenant_id: str

    project_id: str

    stage_id: str | None

    stage_name: str | None

    event_type: str

    status: str

    orchestrator: str

    payload: dict[str, Any]

    metadata: dict[str, Any]

    created_at: datetime

    def serialize_event(
        self,
    ) -> dict[str, Any]:
        return {
            "event_id": (
                self.event_id
            ),
            "workflow_id": (
                self.workflow_id
            ),
            "workflow_name": (
                self.workflow_name
            ),
            "execution_id": (
                self.execution_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "stage_id": (
                self.stage_id
            ),
            "stage_name": (
                self.stage_name
            ),
            "event_type": (
                self.event_type
            ),
            "status": (
                self.status
            ),
            "orchestrator": (
                self.orchestrator
            ),
            "payload": (
                self.payload
            ),
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "event_id": (
                self.event_id
            ),
            "workflow_id": (
                self.workflow_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "event_type": (
                self.event_type
            ),
            "status": (
                self.status
            ),
        }


=====================================================
# COLLECT WORKFLOW EVENT REQUEST
=====================================================


@dataclass(slots=True)
class CollectWorkflowEventRequest:
    workflow_id: str

    workflow_name: str

    execution_id: str

    tenant_id: str

    project_id: str

    event_type: str

    status: str

    orchestrator: str

    payload: dict[str, Any]

    stage_id: str | None = None

    stage_name: str | None = None

    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "workflow_id": (
                self.workflow_id
            ),
            "workflow_name": (
                self.workflow_name
            ),
            "execution_id": (
                self.execution_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "event_type": (
                self.event_type
            ),
            "status": (
                self.status
            ),
            "orchestrator": (
                self.orchestrator
            ),
            "stage_id": (
                self.stage_id
            ),
            "stage_name": (
                self.stage_name
            ),
            "payload": (
                self.payload
            ),
            "metadata": (
                self.metadata
                or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "workflow_id": (
                self.workflow_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "event_type": (
                self.event_type
            ),
            "status": (
                self.status
            ),
        }


=====================================================
# COLLECT WORKFLOW EVENT RESPONSE
=====================================================


@dataclass(slots=True)
class CollectWorkflowEventResponse:
    collected: bool

    event_id: str

    audit_id: str

    collected_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "collected": (
                self.collected
            ),
            "event_id": (
                self.event_id
            ),
            "audit_id": (
                self.audit_id
            ),
            "collected_at": (
                self.collected_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "collected": (
                self.collected
            ),
            "event_id": (
                self.event_id
            ),
            "audit_id": (
                self.audit_id
            ),
        }


=====================================================
# WORKFLOW EVENT COLLECTOR
=====================================================


@dataclass(slots=True)
class WorkflowEventCollector:
    audit_logger: AppendAuditLogger

    async def collect_event(
        self,
        request: (
            CollectWorkflowEventRequest
        ),
    ) -> (
        CollectWorkflowEventResponse
    ):
        logger.info(
            "workflow_event_collection_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        workflow_event = WorkflowEvent(
            event_id=str(
                uuid.uuid4(),
            ),
            workflow_id=(
                request.workflow_id
            ),
            workflow_name=(
                request.workflow_name
            ),
            execution_id=(
                request.execution_id
            ),
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            stage_id=(
                request.stage_id
            ),
            stage_name=(
                request.stage_name
            ),
            event_type=(
                request.event_type
            ),
            status=(
                request.status
            ),
            orchestrator=(
                request.orchestrator
            ),
            payload=(
                request.payload
            ),
            metadata=(
                request.metadata
                or {}
            ),
            created_at=(
                datetime.now(
                    UTC,
                )
            ),
        )

        audit_request = (
            AppendAuditLogRequest(
                event_type=(
                    "workflow_event"
                ),
                tenant_id=(
                    workflow_event.tenant_id
                ),
                project_id=(
                    workflow_event.project_id
                ),
                execution_id=(
                    workflow_event.execution_id
                ),
                actor_id=(
                    workflow_event.orchestrator
                ),
                service_name=(
                    "workflow-engine"
                ),
                payload=(
                    workflow_event.serialize_event()
                ),
                metadata={
                    "workflow_id": (
                        workflow_event.workflow_id
                    ),
                    "workflow_name": (
                        workflow_event.workflow_name
                    ),
                    "stage_id": (
                        workflow_event.stage_id
                    ),
                    "stage_name": (
                        workflow_event.stage_name
                    ),
                    "event_status": (
                        workflow_event.status
                    ),
                    "collector": (
                        "workflow_events"
                    ),
                    **workflow_event.metadata,
                },
            )
        )

        audit_response = (
            await self.audit_logger.append(
                request=audit_request,
            )
        )

        response = (
            CollectWorkflowEventResponse(
                collected=True,
                event_id=(
                    workflow_event.event_id
                ),
                audit_id=(
                    audit_response.audit_id
                ),
                collected_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        logger.info(
            "workflow_event_collection_completed",
            extra={
                "response": (
                    response.snapshot()
                ),
            },
        )

        return response

    async def collect_batch(
        self,
        requests: list[
            CollectWorkflowEventRequest
        ],
    ) -> list[
        CollectWorkflowEventResponse
    ]:
        logger.info(
            "workflow_event_batch_collection_started",
            extra={
                "request_count": len(
                    requests,
                ),
            },
        )

        responses = await asyncio.gather(
            *[
                self.collect_event(
                    request=request,
                )
                for request in (
                    requests
                )
            ],
        )

        logger.info(
            "workflow_event_batch_collection_completed",
            extra={
                "response_count": len(
                    responses,
                ),
            },
        )

        return responses

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        audit_snapshot = (
            await self.audit_logger.snapshot()
        )

        return {
            "service": (
                "workflow_event_collector"
            ),
            "audit_logger": (
                audit_snapshot
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_workflow_event_collector(
    audit_logger: AppendAuditLogger,
) -> WorkflowEventCollector:
    return WorkflowEventCollector(
        audit_logger=audit_logger,
    )