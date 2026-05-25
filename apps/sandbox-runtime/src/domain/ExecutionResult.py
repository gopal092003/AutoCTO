from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import json
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import StrEnum
from typing import Any

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ENUMS
=====================================================


class ExecutionStatus(StrEnum):
    PENDING = "pending"

    RUNNING = "running"

    COMPLETED = "completed"

    FAILED = "failed"

    TIMED_OUT = "timed_out"

    CANCELLED = "cancelled"

    TERMINATED = "terminated"


class ExecutionOutputType(StrEnum):
    STDOUT = "stdout"

    STDERR = "stderr"

    SYSTEM = "system"

    SECURITY = "security"


=====================================================
# EXECUTION OUTPUT CHUNK
=====================================================


@dataclass(slots=True)
class ExecutionOutputChunk:
    chunk_id: str
    output_type: (
        ExecutionOutputType
    )
    content: str
    created_at: datetime

    def serialize_chunk(
        self,
    ) -> dict[str, Any]:
        return {
            "chunk_id": (
                self.chunk_id
            ),
            "output_type": (
                self.output_type.value
            ),
            "content": self.content,
            "created_at": (
                self.created_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "chunk_id": (
                self.chunk_id
            ),
            "output_type": (
                self.output_type.value
            ),
            "content_length": len(
                self.content,
            ),
        }


=====================================================
# EXECUTION RESOURCE USAGE
=====================================================


@dataclass(slots=True)
class ExecutionResourceUsage:
    cpu_percent: float
    memory_mb: float
    disk_read_mb: float
    disk_write_mb: float
    network_ingress_mb: float
    network_egress_mb: float

    def serialize_usage(
        self,
    ) -> dict[str, Any]:
        return {
            "cpu_percent": (
                self.cpu_percent
            ),
            "memory_mb": (
                self.memory_mb
            ),
            "disk_read_mb": (
                self.disk_read_mb
            ),
            "disk_write_mb": (
                self.disk_write_mb
            ),
            "network_ingress_mb": (
                self.network_ingress_mb
            ),
            "network_egress_mb": (
                self.network_egress_mb
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return (
            self.serialize_usage()
        )


=====================================================
# EXECUTION SECURITY EVENT
=====================================================


@dataclass(slots=True)
class ExecutionSecurityEvent:
    event_id: str
    severity: str
    category: str
    message: str
    created_at: datetime

    def serialize_event(
        self,
    ) -> dict[str, Any]:
        return {
            "event_id": (
                self.event_id
            ),
            "severity": (
                self.severity
            ),
            "category": (
                self.category
            ),
            "message": self.message,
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
            "severity": (
                self.severity
            ),
            "category": (
                self.category
            ),
        }


=====================================================
# EXECUTION RESULT
=====================================================


@dataclass(slots=True)
class ExecutionResult:
    execution_id: str
    sandbox_id: str
    command: str
    status: ExecutionStatus
    exit_code: int | None
    started_at: datetime
    completed_at: datetime | None
    duration_seconds: float | None
    output_chunks: list[
        ExecutionOutputChunk
    ]
    resource_usage: (
        ExecutionResourceUsage
    )
    security_events: list[
        ExecutionSecurityEvent
    ]

    def add_output(
        self,
        output_type: (
            ExecutionOutputType
        ),
        content: str,
    ) -> None:
        chunk = (
            ExecutionOutputChunk(
                chunk_id=str(
                    uuid.uuid4(),
                ),
                output_type=(
                    output_type
                ),
                content=content,
                created_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        self.output_chunks.append(
            chunk,
        )

        logger.info(
            "execution_output_added",
            extra={
                "execution_id": (
                    self.execution_id
                ),
                "chunk": (
                    chunk.snapshot()
                ),
            },
        )

    def add_security_event(
        self,
        severity: str,
        category: str,
        message: str,
    ) -> None:
        event = (
            ExecutionSecurityEvent(
                event_id=str(
                    uuid.uuid4(),
                ),
                severity=severity,
                category=category,
                message=message,
                created_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        self.security_events.append(
            event,
        )

        logger.warning(
            "execution_security_event_added",
            extra={
                "execution_id": (
                    self.execution_id
                ),
                "event": (
                    event.snapshot()
                ),
            },
        )

    def complete(
        self,
        exit_code: int,
    ) -> None:
        self.status = (
            ExecutionStatus.COMPLETED
            if exit_code == 0
            else ExecutionStatus.FAILED
        )

        self.exit_code = exit_code

        self.completed_at = (
            datetime.now(
                UTC,
            )
        )

        self.duration_seconds = (
            (
                self.completed_at -
                self.started_at
            ).total_seconds()
        )

        logger.info(
            "execution_completed",
            extra={
                "execution": (
                    self.snapshot()
                ),
            },
        )

    def terminate(
        self,
        reason: str,
    ) -> None:
        self.status = (
            ExecutionStatus.TERMINATED
        )

        self.completed_at = (
            datetime.now(
                UTC,
            )
        )

        self.duration_seconds = (
            (
                self.completed_at -
                self.started_at
            ).total_seconds()
        )

        self.add_security_event(
            severity="critical",
            category="termination",
            message=reason,
        )

        logger.warning(
            "execution_terminated",
            extra={
                "execution_id": (
                    self.execution_id
                ),
                "reason": reason,
            },
        )

    def serialize_result(
        self,
    ) -> dict[str, Any]:
        return {
            "execution_id": (
                self.execution_id
            ),
            "sandbox_id": (
                self.sandbox_id
            ),
            "command": self.command,
            "status": (
                self.status.value
            ),
            "exit_code": (
                self.exit_code
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "completed_at": (
                self.completed_at.isoformat()
                if self.completed_at
                else None
            ),
            "duration_seconds": (
                self.duration_seconds
            ),
            "output_chunks": [
                chunk.serialize_chunk()
                for chunk in (
                    self.output_chunks
                )
            ],
            "resource_usage": (
                self.resource_usage.serialize_usage()
            ),
            "security_events": [
                event.serialize_event()
                for event in (
                    self.security_events
                )
            ],
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "execution_id": (
                self.execution_id
            ),
            "sandbox_id": (
                self.sandbox_id
            ),
            "status": (
                self.status.value
            ),
            "exit_code": (
                self.exit_code
            ),
            "output_chunk_count": len(
                self.output_chunks,
            ),
            "security_event_count": len(
                self.security_events,
            ),
        }

    def to_json(
        self,
    ) -> str:
        return json.dumps(
            self.serialize_result(),
            indent=2,
        )


=====================================================
# FACTORY
=====================================================


def create_execution_result(
    sandbox_id: str,
    command: str,
) -> ExecutionResult:
    now = datetime.now(
        UTC,
    )

    return ExecutionResult(
        execution_id=str(
            uuid.uuid4(),
        ),
        sandbox_id=sandbox_id,
        command=command,
        status=ExecutionStatus.PENDING,
        exit_code=None,
        started_at=now,
        completed_at=None,
        duration_seconds=None,
        output_chunks=[],
        resource_usage=(
            ExecutionResourceUsage(
                cpu_percent=0.0,
                memory_mb=0.0,
                disk_read_mb=0.0,
                disk_write_mb=0.0,
                network_ingress_mb=0.0,
                network_egress_mb=0.0,
            )
        ),
        security_events=[],
    )
}