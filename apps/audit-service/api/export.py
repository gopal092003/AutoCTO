from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import csv
import io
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

from fastapi import APIRouter
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from pydantic import Field

=====================================================
# LOCAL IMPORTS
=====================================================

from api.query import (
    AuditQueryRequestModel,
)
from api.query import (
    AuditQueryService,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ROUTER
=====================================================

router = APIRouter(
    prefix="/v1/export",
    tags=[
        "audit-export",
    ],
)

=====================================================
# EXPORT REQUEST MODELS
=====================================================


class AuditExportFilterModel(
    BaseModel,
):
    tenant_id: str | None = None

    project_id: str | None = None

    execution_id: str | None = None

    actor_id: str | None = None

    event_type: str | None = None

    service_name: str | None = None


class AuditExportRequestModel(
    BaseModel,
):
    filters: AuditExportFilterModel

    output_format: str = Field(
        default="json",
    )

    include_metadata: bool = True

    include_checksum: bool = True

    limit: int = 10000


=====================================================
# EXPORT RESPONSE
=====================================================


@dataclass(slots=True)
class AuditExportResponse:
    export_id: str

    output_format: str

    exported_records: int

    generated_at: datetime

    payload: str

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "export_id": (
                self.export_id
            ),
            "output_format": (
                self.output_format
            ),
            "exported_records": (
                self.exported_records
            ),
            "generated_at": (
                self.generated_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "export_id": (
                self.export_id
            ),
            "output_format": (
                self.output_format
            ),
            "exported_records": (
                self.exported_records
            ),
        }


=====================================================
# EXPORT SERVICE
=====================================================


@dataclass(slots=True)
class AuditExportService:
    query_service: AuditQueryService

    async def export(
        self,
        request: (
            AuditExportRequestModel
        ),
    ) -> AuditExportResponse:
        logger.info(
            "audit_export_generation_started",
            extra={
                "output_format": (
                    request.output_format
                ),
            },
        )

        query_request = (
            AuditQueryRequestModel(
                tenant_id=(
                    request.filters.tenant_id
                ),
                project_id=(
                    request.filters.project_id
                ),
                execution_id=(
                    request.filters.execution_id
                ),
                actor_id=(
                    request.filters.actor_id
                ),
                event_type=(
                    request.filters.event_type
                ),
                service_name=(
                    request.filters.service_name
                ),
                limit=(
                    request.limit
                ),
            )
        )

        records = (
            await self.query_service.query_logs(
                request=query_request,
            )
        )

        normalized_records = (
            self._normalize_records(
                records=records,
                include_metadata=(
                    request.include_metadata
                ),
                include_checksum=(
                    request.include_checksum
                ),
            )
        )

        if (
            request.output_format
            == "json"
        ):
            payload = (
                self._export_json(
                    normalized_records,
                )
            )

        elif (
            request.output_format
            == "csv"
        ):
            payload = (
                self._export_csv(
                    normalized_records,
                )
            )

        elif (
            request.output_format
            == "jsonl"
        ):
            payload = (
                self._export_jsonl(
                    normalized_records,
                )
            )

        else:
            raise ValueError(
                "unsupported_export_format"
            )

        response = (
            AuditExportResponse(
                export_id=(
                    self._generate_export_id()
                ),
                output_format=(
                    request.output_format
                ),
                exported_records=len(
                    normalized_records,
                ),
                generated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                payload=payload,
            )
        )

        logger.info(
            "audit_export_generation_completed",
            extra={
                "response": (
                    response.snapshot()
                ),
            },
        )

        return response

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "audit_export_service"
            ),
            "supported_formats": [
                "json",
                "csv",
                "jsonl",
            ],
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    def _normalize_records(
        self,
        records: list[Any],
        include_metadata: bool,
        include_checksum: bool,
    ) -> list[dict[str, Any]]:
        normalized = []

        for record in records:
            payload = dict(
                record.payload,
            )

            if not include_metadata:
                payload.pop(
                    "metadata",
                    None,
                )

            if not include_checksum:
                payload.pop(
                    "checksum",
                    None,
                )

            normalized.append(
                payload,
            )

        return normalized

    def _export_json(
        self,
        records: list[
            dict[str, Any]
        ],
    ) -> str:
        return json.dumps(
            {
                "records": records,
                "record_count": len(
                    records,
                ),
                "exported_at": (
                    datetime.now(
                        UTC,
                    ).isoformat()
                ),
            },
            indent=2,
            sort_keys=True,
        )

    def _export_jsonl(
        self,
        records: list[
            dict[str, Any]
        ],
    ) -> str:
        lines = []

        for record in records:
            lines.append(
                json.dumps(
                    record,
                    sort_keys=True,
                )
            )

        return "\n".join(
            lines,
        )

    def _export_csv(
        self,
        records: list[
            dict[str, Any]
        ],
    ) -> str:
        if not records:
            return ""

        output = io.StringIO()

        fieldnames = sorted(
            {
                key
                for record in records
                for key in (
                    record.keys()
                )
            },
        )

        writer = csv.DictWriter(
            output,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        for record in records:
            flattened = {
                key: (
                    json.dumps(value)
                    if isinstance(
                        value,
                        (
                            dict,
                            list,
                        ),
                    )
                    else value
                )
                for key, value in (
                    record.items()
                )
            }

            writer.writerow(
                flattened,
            )

        return output.getvalue()

    def _generate_export_id(
        self,
    ) -> str:
        timestamp = datetime.now(
            UTC,
        ).strftime(
            "%Y%m%d%H%M%S",
        )

        return (
            f"audit-export-{timestamp}"
        )


=====================================================
# GLOBAL EXPORT SERVICE
=====================================================

export_service: (
    AuditExportService | None
) = None

=====================================================
# CONFIGURATION
=====================================================


def configure_audit_export_service(
    service: AuditExportService,
) -> None:
    global export_service

    export_service = service

    logger.info(
        "audit_export_service_configured",
    )


=====================================================
# EXPORT ENDPOINT
=====================================================


@router.post(
    "/logs",
)
async def export_logs_endpoint(
    request: (
        AuditExportRequestModel
    ),
):
    global export_service

    if export_service is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "export_service_unavailable"
            ),
        )

    try:
        export_response = (
            await export_service.export(
                request=request,
            )
        )

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=(
                "unsupported_export_format"
            ),
        )

    if (
        export_response.output_format
        == "json"
    ):
        return JSONResponse(
            content=json.loads(
                export_response.payload,
            ),
        )

    media_type = (
        "text/csv"
        if (
            export_response.output_format
            == "csv"
        )
        else "application/x-ndjson"
    )

    return PlainTextResponse(
        content=(
            export_response.payload
        ),
        media_type=media_type,
        headers={
            "X-Export-ID": (
                export_response.export_id
            ),
        },
    )


=====================================================
# DIAGNOSTICS ENDPOINT
=====================================================


@router.get(
    "/diagnostics",
)
async def export_diagnostics_endpoint(
) -> dict[str, Any]:
    global export_service

    if export_service is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "export_service_unavailable"
            ),
        )

    return (
        await export_service.snapshot()
    )


=====================================================
# FACTORY
=====================================================


def create_audit_export_service(
    query_service: (
        AuditQueryService
    ),
) -> AuditExportService:
    return AuditExportService(
        query_service=query_service,
    )