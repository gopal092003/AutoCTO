from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import gzip
import json
import logging
import tarfile
import tempfile
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import aiofiles
import boto3
from botocore.exceptions import (
    BotoCoreError,
)
from botocore.exceptions import (
    ClientError,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ARCHIVE REQUEST
=====================================================


@dataclass(slots=True)
class ArchiveAuditLogsRequest:
    source_directory: Path

    bucket_name: str

    archive_prefix: str

    compress: bool = True

    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "source_directory": str(
                self.source_directory,
            ),
            "bucket_name": (
                self.bucket_name
            ),
            "archive_prefix": (
                self.archive_prefix
            ),
            "compress": (
                self.compress
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "bucket_name": (
                self.bucket_name
            ),
            "archive_prefix": (
                self.archive_prefix
            ),
            "compress": (
                self.compress
            ),
        }


=====================================================
# ARCHIVE RESPONSE
=====================================================


@dataclass(slots=True)
class ArchiveAuditLogsResponse:
    archive_key: str

    uploaded: bool

    bucket_name: str

    archive_size_bytes: int

    archived_file_count: int

    archived_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "archive_key": (
                self.archive_key
            ),
            "uploaded": (
                self.uploaded
            ),
            "bucket_name": (
                self.bucket_name
            ),
            "archive_size_bytes": (
                self.archive_size_bytes
            ),
            "archived_file_count": (
                self.archived_file_count
            ),
            "archived_at": (
                self.archived_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "archive_key": (
                self.archive_key
            ),
            "uploaded": (
                self.uploaded
            ),
            "archive_size_bytes": (
                self.archive_size_bytes
            ),
            "archived_file_count": (
                self.archived_file_count
            ),
        }


=====================================================
# S3 AUDIT ARCHIVER
=====================================================


@dataclass(slots=True)
class S3AuditArchiver:
    s3_client: Any

    async def archive_logs(
        self,
        request: (
            ArchiveAuditLogsRequest
        ),
    ) -> ArchiveAuditLogsResponse:
        logger.info(
            "audit_log_archival_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        archive_path = (
            await self._create_archive(
                request=request,
            )
        )

        archive_size_bytes = (
            await asyncio.to_thread(
                archive_path.stat,
            )
        ).st_size

        archived_file_count = (
            await asyncio.to_thread(
                self._count_files,
                request.source_directory,
            )
        )

        timestamp = datetime.now(
            UTC,
        ).strftime(
            "%Y%m%dT%H%M%SZ",
        )

        archive_key = (
            f"{request.archive_prefix}/"
            f"audit-archive-{timestamp}.tar.gz"
        )

        await asyncio.to_thread(
            self._upload_archive,
            archive_path,
            request.bucket_name,
            archive_key,
            request.metadata or {},
        )

        response = (
            ArchiveAuditLogsResponse(
                archive_key=archive_key,
                uploaded=True,
                bucket_name=(
                    request.bucket_name
                ),
                archive_size_bytes=(
                    archive_size_bytes
                ),
                archived_file_count=(
                    archived_file_count
                ),
                archived_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        logger.info(
            "audit_log_archival_completed",
            extra={
                "response": (
                    response.snapshot()
                ),
            },
        )

        return response

    async def verify_archive_exists(
        self,
        bucket_name: str,
        archive_key: str,
    ) -> bool:
        try:
            await asyncio.to_thread(
                self.s3_client.head_object,
                Bucket=bucket_name,
                Key=archive_key,
            )

            return True

        except ClientError:
            logger.exception(
                "audit_archive_verification_failed",
                extra={
                    "bucket_name": (
                        bucket_name
                    ),
                    "archive_key": (
                        archive_key
                    ),
                },
            )

            return False

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "s3_audit_archiver"
            ),
            "client": "boto3",
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

    async def _create_archive(
        self,
        request: (
            ArchiveAuditLogsRequest
        ),
    ) -> Path:
        temp_directory = Path(
            tempfile.mkdtemp(),
        )

        archive_path = (
            temp_directory
            / "audit_logs.tar.gz"
        )

        await asyncio.to_thread(
            self._build_tar_archive,
            request.source_directory,
            archive_path,
        )

        return archive_path

    def _build_tar_archive(
        self,
        source_directory: Path,
        archive_path: Path,
    ) -> None:
        with tarfile.open(
            archive_path,
            mode="w:gz",
        ) as archive:
            archive.add(
                source_directory,
                arcname=(
                    source_directory.name
                ),
            )

    def _upload_archive(
        self,
        archive_path: Path,
        bucket_name: str,
        archive_key: str,
        metadata: dict[str, Any],
    ) -> None:
        try:
            self.s3_client.upload_file(
                str(
                    archive_path,
                ),
                bucket_name,
                archive_key,
                ExtraArgs={
                    "Metadata": {
                        key: str(value)
                        for key, value in (
                            metadata.items()
                        )
                    },
                },
            )

        except (
            BotoCoreError,
            ClientError,
        ):
            logger.exception(
                "audit_archive_upload_failed",
                extra={
                    "bucket_name": (
                        bucket_name
                    ),
                    "archive_key": (
                        archive_key
                    ),
                },
            )

            raise

    def _count_files(
        self,
        source_directory: Path,
    ) -> int:
        return len(
            list(
                source_directory.rglob(
                    "*.json",
                ),
            ),
        )


=====================================================
# FACTORY
=====================================================


def create_s3_audit_archiver(
    aws_region: str = (
        "us-east-1"
    ),
) -> S3AuditArchiver:
    s3_client = boto3.client(
        "s3",
        region_name=aws_region,
    )

    return S3AuditArchiver(
        s3_client=s3_client,
    )