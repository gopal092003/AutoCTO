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
# DEPLOYMENT EVENT
=====================================================


@dataclass(slots=True)
class DeploymentEvent:
    event_id: str

    deployment_id: str

    deployment_name: str

    deployment_version: str

    environment: str

    tenant_id: str

    project_id: str

    execution_id: str | None

    actor_id: str | None

    orchestrator: str

    deployment_status: str

    deployment_strategy: str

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
            "deployment_id": (
                self.deployment_id
            ),
            "deployment_name": (
                self.deployment_name
            ),
            "deployment_version": (
                self.deployment_version
            ),
            "environment": (
                self.environment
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
            "actor_id": (
                self.actor_id
            ),
            "orchestrator": (
                self.orchestrator
            ),
            "deployment_status": (
                self.deployment_status
            ),
            "deployment_strategy": (
                self.deployment_strategy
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
            "deployment_id": (
                self.deployment_id
            ),
            "environment": (
                self.environment
            ),
            "deployment_status": (
                self.deployment_status
            ),
            "deployment_strategy": (
                self.deployment_strategy
            ),
        }


=====================================================
# COLLECT DEPLOYMENT EVENT REQUEST
=====================================================


@dataclass(slots=True)
class CollectDeploymentEventRequest:
    deployment_id: str

    deployment_name: str

    deployment_version: str

    environment: str

    tenant_id: str

    project_id: str

    orchestrator: str

    deployment_status: str

    deployment_strategy: str

    payload: dict[str, Any]

    execution_id: str | None = None

    actor_id: str | None = None

    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment_id
            ),
            "deployment_name": (
                self.deployment_name
            ),
            "deployment_version": (
                self.deployment_version
            ),
            "environment": (
                self.environment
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
            "actor_id": (
                self.actor_id
            ),
            "orchestrator": (
                self.orchestrator
            ),
            "deployment_status": (
                self.deployment_status
            ),
            "deployment_strategy": (
                self.deployment_strategy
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
            "deployment_id": (
                self.deployment_id
            ),
            "environment": (
                self.environment
            ),
            "deployment_status": (
                self.deployment_status
            ),
            "deployment_strategy": (
                self.deployment_strategy
            ),
        }


=====================================================
# COLLECT DEPLOYMENT EVENT RESPONSE
=====================================================


@dataclass(slots=True)
class CollectDeploymentEventResponse:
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
# DEPLOYMENT EVENT COLLECTOR
=====================================================


@dataclass(slots=True)
class DeploymentEventCollector:
    audit_logger: AppendAuditLogger

    async def collect_event(
        self,
        request: (
            CollectDeploymentEventRequest
        ),
    ) -> (
        CollectDeploymentEventResponse
    ):
        logger.info(
            "deployment_event_collection_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        deployment_event = (
            DeploymentEvent(
                event_id=str(
                    uuid.uuid4(),
                ),
                deployment_id=(
                    request.deployment_id
                ),
                deployment_name=(
                    request.deployment_name
                ),
                deployment_version=(
                    request.deployment_version
                ),
                environment=(
                    request.environment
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
                actor_id=(
                    request.actor_id
                ),
                orchestrator=(
                    request.orchestrator
                ),
                deployment_status=(
                    request.deployment_status
                ),
                deployment_strategy=(
                    request.deployment_strategy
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
        )

        audit_request = (
            AppendAuditLogRequest(
                event_type=(
                    "deployment_event"
                ),
                tenant_id=(
                    deployment_event.tenant_id
                ),
                project_id=(
                    deployment_event.project_id
                ),
                execution_id=(
                    deployment_event.execution_id
                ),
                actor_id=(
                    deployment_event.actor_id
                ),
                service_name=(
                    "deployment-service"
                ),
                payload=(
                    deployment_event.serialize_event()
                ),
                metadata={
                    "deployment_id": (
                        deployment_event.deployment_id
                    ),
                    "deployment_name": (
                        deployment_event.deployment_name
                    ),
                    "deployment_version": (
                        deployment_event.deployment_version
                    ),
                    "environment": (
                        deployment_event.environment
                    ),
                    "deployment_status": (
                        deployment_event.deployment_status
                    ),
                    "deployment_strategy": (
                        deployment_event.deployment_strategy
                    ),
                    "orchestrator": (
                        deployment_event.orchestrator
                    ),
                    "collector": (
                        "deployment_events"
                    ),
                    **deployment_event.metadata,
                },
            )
        )

        audit_response = (
            await self.audit_logger.append(
                request=audit_request,
            )
        )

        response = (
            CollectDeploymentEventResponse(
                collected=True,
                event_id=(
                    deployment_event.event_id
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
            "deployment_event_collection_completed",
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
            CollectDeploymentEventRequest
        ],
    ) -> list[
        CollectDeploymentEventResponse
    ]:
        logger.info(
            "deployment_event_batch_collection_started",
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
            "deployment_event_batch_collection_completed",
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
                "deployment_event_collector"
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


def create_deployment_event_collector(
    audit_logger: AppendAuditLogger,
) -> DeploymentEventCollector:
    return (
        DeploymentEventCollector(
            audit_logger=audit_logger,
        )
    )