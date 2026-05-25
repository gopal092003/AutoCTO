from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import json
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import aiofiles
from fastapi import APIRouter
from fastapi import HTTPException
from pydantic import BaseModel
from pydantic import Field

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ROUTER
=====================================================

router = APIRouter(
    prefix="/v1/audit",
    tags=[
        "audit",
    ],
)

=====================================================
# QUERY REQUEST MODELS
=====================================================


class AuditQueryRequestModel(
    BaseModel,
):
    tenant_id: str | None = None

    project_id: str | None = None

    execution_id: str | None = None

    actor_id: str | None = None

    event_type: str | None = None

    service_name: str | None = None

    limit: int = 100

    offset: int = 0


class AuditExportRequestModel(
    BaseModel,
):
    tenant_id: str | None = None

    project_id: str | None = None

    execution_id: str | None = None

    output_format: str = "json"

    include_metadata: bool = True


=====================================================
# AUDIT RECORD
=====================================================


@dataclass(slots=True)
class AuditRecord:
    file_path: str

    payload: dict[str, Any]

    loaded_at: datetime

    def serialize_record(
        self,
    ) -> dict[str, Any]:
        return {
            "file_path": (
                self.file_path
            ),
            "payload": (
                self.payload
            ),
            "loaded_at": (
                self.loaded_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "file_path": (
                self.file_path
            ),
            "audit_id": (
                self.payload.get(
                    "audit_id",
                )
            ),
            "event_type": (
                self.payload.get(
                    "event_type",
                )
            ),
        }


=====================================================
# AUDIT QUERY SERVICE
=====================================================


@dataclass(slots=True)
class AuditQueryService:
    audit_directory: Path

    async def query_logs(
        self,
        request: (
            AuditQueryRequestModel
        ),
    ) -> list[AuditRecord]:
        logger.info(
            "audit_query_started",
            extra={
                "tenant_id": (
                    request.tenant_id
                ),
                "project_id": (
                    request.project_id
                ),
                "execution_id": (
                    request.execution_id
                ),
            },
        )

        files = list(
            self.audit_directory.rglob(
                "*.json",
            ),
        )

        matched_records: list[
            AuditRecord
        ] = []

        for file_path in files:
            try:
                record = (
                    await self._load_record(
                        file_path,
                    )
                )

                if (
                    self._matches_filters(
                        record=record,
                        request=request,
                    )
                ):
                    matched_records.append(
                        record,
                    )

            except Exception:
                logger.exception(
                    "audit_record_load_failed",
                    extra={
                        "file_path": str(
                            file_path,
                        ),
                    },
                )

        matched_records.sort(
            key=lambda record: (
                record.payload.get(
                    "created_at",
                    "",
                )
            ),
            reverse=True,
        )

        sliced = matched_records[
            request.offset :
            request.offset
            + request.limit
        ]

        logger.info(
            "audit_query_completed",
            extra={
                "matched_records": len(
                    sliced,
                ),
            },
        )

        return sliced

    async def export_logs(
        self,
        request: (
            AuditExportRequestModel
        ),
    ) -> dict[str, Any]:
        logger.info(
            "audit_export_started",
            extra={
                "tenant_id": (
                    request.tenant_id
                ),
                "project_id": (
                    request.project_id
                ),
                "execution_id": (
                    request.execution_id
                ),
            },
        )

        query_request = (
            AuditQueryRequestModel(
                tenant_id=(
                    request.tenant_id
                ),
                project_id=(
                    request.project_id
                ),
                execution_id=(
                    request.execution_id
                ),
                limit=10000,
            )
        )

        records = (
            await self.query_logs(
                request=query_request,
            )
        )

        exported_records = []

        for record in records:
            payload = dict(
                record.payload,
            )

            if (
                not request.include_metadata
            ):
                payload.pop(
                    "metadata",
                    None,
                )

            exported_records.append(
                payload,
            )

        return {
            "format": (
                request.output_format
            ),
            "record_count": len(
                exported_records,
            ),
            "records": (
                exported_records
            ),
            "exported_at": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        total_files = len(
            list(
                self.audit_directory.rglob(
                    "*.json",
                ),
            )
        )

        return {
            "service": (
                "audit_query_service"
            ),
            "audit_directory": str(
                self.audit_directory,
            ),
            "total_files": (
                total_files
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _load_record(
        self,
        file_path: Path,
    ) -> AuditRecord:
        async with aiofiles.open(
            file_path,
            mode="r",
            encoding="utf-8",
        ) as file:
            content = (
                await file.read()
            )

        payload = json.loads(
            content,
        )

        return AuditRecord(
            file_path=str(
                file_path,
            ),
            payload=payload,
            loaded_at=(
                datetime.now(
                    UTC,
                )
            ),
        )

    def _matches_filters(
        self,
        record: AuditRecord,
        request: (
            AuditQueryRequestModel
        ),
    ) -> bool:
        payload = record.payload

        filters = {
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
            "event_type": (
                request.event_type
            ),
            "service_name": (
                request.service_name
            ),
        }

        for field, value in (
            filters.items()
        ):
            if (
                value is not None
                and payload.get(
                    field,
                )
                != value
            ):
                return False

        return True


=====================================================
# GLOBAL QUERY SERVICE
=====================================================

query_service: (
    AuditQueryService | None
) = None

=====================================================
# CONFIGURATION
=====================================================


def configure_audit_query_service(
    service: AuditQueryService,
) -> None:
    global query_service

    query_service = service

    logger.info(
        "audit_query_service_configured",
    )


=====================================================
# QUERY ENDPOINT
=====================================================


@router.post(
    "/query",
)
async def query_audit_logs_endpoint(
    request: (
        AuditQueryRequestModel
    ),
) -> dict[str, Any]:
    global query_service

    if query_service is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "query_service_unavailable"
            ),
        )

    records = (
        await query_service.query_logs(
            request=request,
        )
    )

    return {
        "records": [
            record.serialize_record()
            for record in records
        ],
        "count": len(
            records,
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# EXPORT ENDPOINT
=====================================================


@router.post(
    "/export",
)
async def export_audit_logs_endpoint(
    request: (
        AuditExportRequestModel
    ),
) -> dict[str, Any]:
    global query_service

    if query_service is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "query_service_unavailable"
            ),
        )

    export = (
        await query_service.export_logs(
            request=request,
        )
    )

    return export


=====================================================
# DIAGNOSTICS ENDPOINT
=====================================================


@router.get(
    "/diagnostics",
)
async def audit_query_diagnostics_endpoint(
) -> dict[str, Any]:
    global query_service

    if query_service is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "query_service_unavailable"
            ),
        )

    return (
        await query_service.snapshot()
    )


=====================================================
# FACTORY
=====================================================


def create_audit_query_service(
    audit_directory: str = (
        "/tmp/autocto-audit-logs"
    ),
) -> AuditQueryService:
    return AuditQueryService(
        audit_directory=Path(
            audit_directory,
        ),
    )