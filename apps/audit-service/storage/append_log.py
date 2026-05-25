from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import hashlib
import json
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import aiofiles

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# AUDIT LOG ENTRY
=====================================================


@dataclass(slots=True)
class AuditLogEntry:
    audit_id: str

    event_type: str

    tenant_id: str

    project_id: str

    execution_id: str | None

    actor_id: str | None

    service_name: str

    payload: dict[str, Any]

    metadata: dict[str, Any]

    checksum: str

    created_at: datetime

    def serialize_entry(
        self,
    ) -> dict[str, Any]:
        return {
            "audit_id": (
                self.audit_id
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
            "actor_id": (
                self.actor_id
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
            "checksum": (
                self.checksum
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "audit_id": (
                self.audit_id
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
            "service_name": (
                self.service_name
            ),
        }


=====================================================
# APPEND AUDIT REQUEST
=====================================================


@dataclass(slots=True)
class AppendAuditLogRequest:
    event_type: str

    tenant_id: str

    project_id: str

    service_name: str

    payload: dict[str, Any]

    execution_id: str | None = None

    actor_id: str | None = None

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
            "service_name": (
                self.service_name
            ),
            "execution_id": (
                self.execution_id
            ),
            "actor_id": (
                self.actor_id
            ),
            "payload": (
                self.payload
            ),
            "metadata": (
                self.metadata or {}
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
            "service_name": (
                self.service_name
            ),
        }


=====================================================
# APPEND AUDIT RESPONSE
=====================================================


@dataclass(slots=True)
class AppendAuditLogResponse:
    audit_id: str

    persisted: bool

    file_path: str

    checksum: str

    appended_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "audit_id": (
                self.audit_id
            ),
            "persisted": (
                self.persisted
            ),
            "file_path": (
                self.file_path
            ),
            "checksum": (
                self.checksum
            ),
            "appended_at": (
                self.appended_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "audit_id": (
                self.audit_id
            ),
            "persisted": (
                self.persisted
            ),
            "file_path": (
                self.file_path
            ),
        }


=====================================================
# APPEND AUDIT LOGGER
=====================================================


@dataclass(slots=True)
class AppendAuditLogger:
    log_directory: Path

    async def append(
        self,
        request: (
            AppendAuditLogRequest
        ),
    ) -> AppendAuditLogResponse:
        logger.info(
            "audit_log_append_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        await asyncio.to_thread(
            self.log_directory.mkdir,
            parents=True,
            exist_ok=True,
        )

        created_at = datetime.now(
            UTC,
        )

        audit_id = str(
            uuid.uuid4(),
        )

        checksum = (
            self._generate_checksum(
                request=request,
                audit_id=audit_id,
            )
        )

        entry = AuditLogEntry(
            audit_id=audit_id,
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
            actor_id=(
                request.actor_id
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
            checksum=checksum,
            created_at=created_at,
        )

        date_partition = (
            created_at.strftime(
                "%Y-%m-%d",
            )
        )

        partition_directory = (
            self.log_directory
            / date_partition
        )

        await asyncio.to_thread(
            partition_directory.mkdir,
            parents=True,
            exist_ok=True,
        )

        file_path = (
            partition_directory
            / f"{audit_id}.json"
        )

        serialized = json.dumps(
            entry.serialize_entry(),
            indent=2,
            sort_keys=True,
        )

        async with aiofiles.open(
            file_path,
            mode="w",
            encoding="utf-8",
        ) as file:
            await file.write(
                serialized,
            )

        response = (
            AppendAuditLogResponse(
                audit_id=audit_id,
                persisted=True,
                file_path=str(
                    file_path,
                ),
                checksum=checksum,
                appended_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        logger.info(
            "audit_log_append_completed",
            extra={
                "response": (
                    response.snapshot()
                ),
            },
        )

        return response

    async def append_batch(
        self,
        requests: list[
            AppendAuditLogRequest
        ],
    ) -> list[
        AppendAuditLogResponse
    ]:
        logger.info(
            "audit_log_batch_append_started",
            extra={
                "request_count": len(
                    requests,
                ),
            },
        )

        responses = await asyncio.gather(
            *[
                self.append(
                    request=request,
                )
                for request in (
                    requests
                )
            ],
        )

        logger.info(
            "audit_log_batch_append_completed",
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
        total_files = (
            await asyncio.to_thread(
                self._count_log_files,
            )
        )

        return {
            "service": (
                "append_audit_logger"
            ),
            "log_directory": str(
                self.log_directory,
            ),
            "total_log_files": (
                total_files
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _generate_checksum(
        self,
        request: (
            AppendAuditLogRequest
        ),
        audit_id: str,
    ) -> str:
        serialized = json.dumps(
            {
                "audit_id": audit_id,
                "event_type": (
                    request.event_type
                ),
                "tenant_id": (
                    request.tenant_id
                ),
                "project_id": (
                    request.project_id
                ),
                "execution_id": (
                    request.execution_id
                ),
                "actor_id": (
                    request.actor_id
                ),
                "service_name": (
                    request.service_name
                ),
                "payload": (
                    request.payload
                ),
                "metadata": (
                    request.metadata
                    or {}
                ),
            },
            sort_keys=True,
        )

        return hashlib.sha256(
            serialized.encode(
                "utf-8",
            ),
        ).hexdigest()

    def _count_log_files(
        self,
    ) -> int:
        if not self.log_directory.exists():
            return 0

        return len(
            list(
                self.log_directory.rglob(
                    "*.json",
                ),
            ),
        )


=====================================================
# FACTORY
=====================================================


def create_append_audit_logger(
    log_directory: str = (
        "/tmp/autocto-audit-logs"
    ),
) -> AppendAuditLogger:
    return AppendAuditLogger(
        log_directory=Path(
            log_directory,
        ),
    )