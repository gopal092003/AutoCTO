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
# AGENT EVENT
=====================================================


@dataclass(slots=True)
class AgentEvent:
    event_id: str

    event_type: str

    tenant_id: str

    project_id: str

    execution_id: str

    agent_id: str

    agent_role: str

    service_name: str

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
            "event_type": (
                self.event_type
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "agent_id": (
                self.agent_id
            ),
            "agent_role": (
                self.agent_role
            ),
            "service_name": (
                self.service_name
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
            "event_type": (
                self.event_type
            ),
            "agent_id": (
                self.agent_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "service_name": (
                self.service_name
            ),
        }


=====================================================
# COLLECT AGENT EVENT REQUEST
=====================================================


@dataclass(slots=True)
class CollectAgentEventRequest:
    event_type: str

    tenant_id: str

    project_id: str

    execution_id: str

    agent_id: str

    agent_role: str

    service_name: str

    payload: dict[str, Any]

    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "event_type": (
                self.event_type
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "agent_id": (
                self.agent_id
            ),
            "agent_role": (
                self.agent_role
            ),
            "service_name": (
                self.service_name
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
            "event_type": (
                self.event_type
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "agent_id": (
                self.agent_id
            ),
        }


=====================================================
# COLLECT AGENT EVENT RESPONSE
=====================================================


@dataclass(slots=True)
class CollectAgentEventResponse:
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
# AGENT EVENT COLLECTOR
=====================================================


@dataclass(slots=True)
class AgentEventCollector:
    audit_logger: AppendAuditLogger

    async def collect_event(
        self,
        request: (
            CollectAgentEventRequest
        ),
    ) -> CollectAgentEventResponse:
        logger.info(
            "agent_event_collection_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        event = AgentEvent(
            event_id=str(
                uuid.uuid4(),
            ),
            event_type=(
                request.event_type
            ),
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            execution_id=(
                request.execution_id
            ),
            agent_id=(
                request.agent_id
            ),
            agent_role=(
                request.agent_role
            ),
            service_name=(
                request.service_name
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
                    "agent_event"
                ),
                tenant_id=(
                    event.tenant_id
                ),
                project_id=(
                    event.project_id
                ),
                execution_id=(
                    event.execution_id
                ),
                actor_id=(
                    event.agent_id
                ),
                service_name=(
                    event.service_name
                ),
                payload=(
                    event.serialize_event()
                ),
                metadata={
                    "agent_role": (
                        event.agent_role
                    ),
                    "collector": (
                        "agent_events"
                    ),
                    **event.metadata,
                },
            )
        )

        audit_response = (
            await self.audit_logger.append(
                request=audit_request,
            )
        )

        response = (
            CollectAgentEventResponse(
                collected=True,
                event_id=(
                    event.event_id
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
            "agent_event_collection_completed",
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
            CollectAgentEventRequest
        ],
    ) -> list[
        CollectAgentEventResponse
    ]:
        logger.info(
            "agent_event_batch_collection_started",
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
            "agent_event_batch_collection_completed",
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
                "agent_event_collector"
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


def create_agent_event_collector(
    audit_logger: AppendAuditLogger,
) -> AgentEventCollector:
    return AgentEventCollector(
        audit_logger=audit_logger,
    )