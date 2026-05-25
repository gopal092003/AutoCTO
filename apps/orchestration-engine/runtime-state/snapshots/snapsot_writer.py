"""
=========================================================
Runtime Snapshot Writer
=========================================================
"""

from __future__ import annotations

import asyncio
import gzip
import json
import logging
from dataclasses import dataclass
from dataclasses import field
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Snapshot Metadata
=========================================================
"""


@dataclass(slots=True)
class SnapshotMetadata:
    """
    Runtime snapshot metadata.
    """

    snapshot_id: str

    execution_id: str

    workflow_id: str

    created_at: datetime

    version: str = "1.0.0"

    compressed: bool = False

    tags: list[str] = field(
        default_factory=list
    )

    checksum: (
        str | None
    ) = None


"""
=========================================================
Runtime Snapshot
=========================================================
"""


@dataclass(slots=True)
class RuntimeSnapshot:
    """
    Runtime execution snapshot.
    """

    metadata: SnapshotMetadata

    payload: dict[
        str,
        Any,
    ]


"""
=========================================================
Snapshot Writer
=========================================================
"""


class SnapshotWriter:
    """
    Persist runtime execution snapshots.
    """

    def __init__(
        self,
        *,
        root_path: str = (
            "./runtime-snapshots"
        ),
        compress: bool = True,
    ) -> None:
        self._root = Path(
            root_path
        )

        self._compress = (
            compress
        )

        self._root.mkdir(
            parents=True,
            exist_ok=True,
        )

    """
    =====================================================
    Snapshot Creation
    =====================================================
    """

    async def write(
        self,
        plan: ExecutionPlan,
        *,
        tags: (
            list[str]
            | None
        ) = None,
    ) -> RuntimeSnapshot:
        """
        Persist runtime snapshot.
        """

        snapshot = (
            RuntimeSnapshot(
                metadata=(
                    SnapshotMetadata(
                        snapshot_id=str(
                            uuid4()
                        ),
                        execution_id=(
                            plan.id
                        ),
                        workflow_id=(
                            plan.workflow_id
                        ),
                        created_at=(
                            datetime.now(
                                UTC
                            )
                        ),
                        compressed=(
                            self._compress
                        ),
                        tags=(
                            tags
                            or []
                        ),
                    )
                ),
                payload=(
                    self._serialize_plan(
                        plan
                    )
                ),
            )
        )

        await self._persist(
            snapshot
        )

        logger.info(
            "Runtime snapshot written",
            extra={
                "snapshot_id": (
                    snapshot.metadata.snapshot_id
                ),
                "execution_id": (
                    plan.id
                ),
            },
        )

        return snapshot

    """
    =====================================================
    Snapshot Persistence
    =====================================================
    """

    async def _persist(
        self,
        snapshot: (
            RuntimeSnapshot
        ),
    ) -> None:
        """
        Persist snapshot to disk.
        """

        execution_dir = (
            self._root
            / snapshot.metadata.execution_id
        )

        execution_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        extension = (
            ".json.gz"
            if self._compress
            else ".json"
        )

        file_path = (
            execution_dir
            / (
                f"{snapshot.metadata.snapshot_id}"
                f"{extension}"
            )
        )

        payload = {
            "metadata": (
                self._serialize_metadata(
                    snapshot.metadata
                )
            ),
            "payload": (
                snapshot.payload
            ),
        }

        raw = json.dumps(
            payload,
            indent=2,
            ensure_ascii=False,
        )

        if self._compress:
            await asyncio.to_thread(
                self._write_compressed,
                file_path,
                raw,
            )

        else:
            await asyncio.to_thread(
                file_path.write_text,
                raw,
            )

    def _write_compressed(
        self,
        path: Path,
        content: str,
    ) -> None:
        """
        Write compressed snapshot.
        """

        with gzip.open(
            path,
            mode="wt",
            encoding="utf-8",
        ) as handle:
            handle.write(
                content
            )

    """
    =====================================================
    Snapshot Loading
    =====================================================
    """

    async def load(
        self,
        execution_id: str,
        snapshot_id: str,
    ) -> (
        RuntimeSnapshot
        | None
    ):
        """
        Load runtime snapshot.
        """

        execution_dir = (
            self._root
            / execution_id
        )

        json_file = (
            execution_dir
            / (
                f"{snapshot_id}.json"
            )
        )

        gzip_file = (
            execution_dir
            / (
                f"{snapshot_id}.json.gz"
            )
        )

        target: (
            Path | None
        ) = None

        compressed = False

        if gzip_file.exists():
            target = gzip_file

            compressed = True

        elif json_file.exists():
            target = json_file

        if not target:
            return None

        if compressed:
            raw = (
                await asyncio.to_thread(
                    self._read_compressed,
                    target,
                )
            )

        else:
            raw = (
                await asyncio.to_thread(
                    target.read_text
                )
            )

        content = json.loads(
            raw
        )

        metadata = (
            self._deserialize_metadata(
                content[
                    "metadata"
                ]
            )
        )

        return RuntimeSnapshot(
            metadata=metadata,
            payload=content[
                "payload"
            ],
        )

    def _read_compressed(
        self,
        path: Path,
    ) -> str:
        """
        Read compressed snapshot.
        """

        with gzip.open(
            path,
            mode="rt",
            encoding="utf-8",
        ) as handle:
            return handle.read()

    """
    =====================================================
    Snapshot Listing
    =====================================================
    """

    async def list(
        self,
        execution_id: str,
    ) -> list[
        SnapshotMetadata
    ]:
        """
        List runtime snapshots.
        """

        execution_dir = (
            self._root
            / execution_id
        )

        if not (
            execution_dir.exists()
        ):
            return []

        metadata: list[
            SnapshotMetadata
        ] = []

        for file_path in sorted(
            execution_dir.glob(
                "*.json*"
            )
        ):
            if (
                file_path.suffix
                == ".gz"
            ):
                raw = (
                    await asyncio.to_thread(
                        self._read_compressed,
                        file_path,
                    )
                )

            else:
                raw = (
                    await asyncio.to_thread(
                        file_path.read_text
                    )
                )

            content = json.loads(
                raw
            )

            metadata.append(
                self._deserialize_metadata(
                    content[
                        "metadata"
                    ]
                )
            )

        return metadata

    """
    =====================================================
    Snapshot Cleanup
    =====================================================
    """

    async def delete(
        self,
        execution_id: str,
        snapshot_id: str,
    ) -> bool:
        """
        Delete runtime snapshot.
        """

        execution_dir = (
            self._root
            / execution_id
        )

        candidates = [
            execution_dir
            / (
                f"{snapshot_id}.json"
            ),
            execution_dir
            / (
                f"{snapshot_id}.json.gz"
            ),
        ]

        for candidate in (
            candidates
        ):
            if candidate.exists():
                await asyncio.to_thread(
                    candidate.unlink
                )

                logger.warning(
                    "Deleted runtime snapshot",
                    extra={
                        "snapshot_id": (
                            snapshot_id
                        )
                    },
                )

                return True

        return False

    async def prune(
        self,
        execution_id: str,
        *,
        keep_latest: int = 10,
    ) -> int:
        """
        Remove stale snapshots.
        """

        execution_dir = (
            self._root
            / execution_id
        )

        if not (
            execution_dir.exists()
        ):
            return 0

        files = sorted(
            execution_dir.glob(
                "*.json*"
            ),
            key=lambda item: (
                item.stat().st_mtime
            ),
            reverse=True,
        )

        stale = files[
            keep_latest:
        ]

        for item in stale:
            await asyncio.to_thread(
                item.unlink
            )

        if stale:
            logger.warning(
                "Pruned snapshots",
                extra={
                    "execution_id": (
                        execution_id
                    ),
                    "removed": (
                        len(stale)
                    ),
                },
            )

        return len(
            stale
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def _serialize_metadata(
        self,
        metadata: (
            SnapshotMetadata
        ),
    ) -> dict[str, Any]:
        """
        Serialize metadata.
        """

        return {
            "snapshot_id": (
                metadata.snapshot_id
            ),
            "execution_id": (
                metadata.execution_id
            ),
            "workflow_id": (
                metadata.workflow_id
            ),
            "created_at": (
                metadata.created_at.isoformat()
            ),
            "version": (
                metadata.version
            ),
            "compressed": (
                metadata.compressed
            ),
            "tags": (
                metadata.tags
            ),
            "checksum": (
                metadata.checksum
            ),
        }

    def _deserialize_metadata(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> SnapshotMetadata:
        """
        Deserialize metadata.
        """

        return (
            SnapshotMetadata(
                snapshot_id=(
                    payload[
                        "snapshot_id"
                    ]
                ),
                execution_id=(
                    payload[
                        "execution_id"
                    ]
                ),
                workflow_id=(
                    payload[
                        "workflow_id"
                    ]
                ),
                created_at=(
                    datetime.fromisoformat(
                        payload[
                            "created_at"
                        ]
                    )
                ),
                version=payload.get(
                    "version",
                    "1.0.0",
                ),
                compressed=payload.get(
                    "compressed",
                    False,
                ),
                tags=payload.get(
                    "tags",
                    [],
                ),
                checksum=payload.get(
                    "checksum"
                ),
            )
        )

    def _serialize_plan(
        self,
        plan: ExecutionPlan,
    ) -> dict[str, Any]:
        """
        Serialize execution plan.
        """

        return {
            "id": plan.id,
            "workflow_id": (
                plan.workflow_id
            ),
            "triggered_by_id": (
                plan.triggered_by_id
            ),
            "status": (
                plan.status.value
            ),
            "input_data": (
                plan.input_data
            ),
            "context": (
                plan.context
            ),
            "outputs": (
                plan.outputs
            ),
            "metadata": (
                plan.metadata
            ),
            "correlation_id": (
                plan.correlation_id
            ),
            "started_at": (
                plan.started_at.isoformat()
                if plan.started_at
                else None
            ),
            "completed_at": (
                plan.completed_at.isoformat()
                if plan.completed_at
                else None
            ),
            "steps": [
                self._serialize_step(
                    step
                )
                for step in (
                    plan.steps
                )
            ],
        }

    def _serialize_step(
        self,
        step: ExecutionStep,
    ) -> dict[str, Any]:
        """
        Serialize execution step.
        """

        return {
            "id": step.id,
            "name": step.name,
            "step_type": (
                step.step_type
            ),
            "handler": (
                step.handler
            ),
            "depends_on": (
                step.depends_on
            ),
            "configuration": (
                step.configuration
            ),
            "inputs": (
                step.inputs
            ),
            "outputs": (
                step.outputs
            ),
            "metadata": (
                step.metadata
            ),
            "status": (
                step.status.value
            ),
            "attempts": (
                step.attempts
            ),
            "error": (
                step.error
            ),
            "timeout_ms": (
                step.timeout_ms
            ),
            "started_at": (
                step.started_at.isoformat()
                if step.started_at
                else None
            ),
            "completed_at": (
                step.completed_at.isoformat()
                if step.completed_at
                else None
            ),
        }

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build storage diagnostics.
        """

        executions = {}

        for directory in (
            self._root.iterdir()
        ):
            if not (
                directory.is_dir()
            ):
                continue

            files = list(
                directory.glob(
                    "*.json*"
                )
            )

            executions[
                directory.name
            ] = {
                "snapshots": (
                    len(files)
                ),
                "latest_modified": (
                    max(
                        (
                            item.stat().st_mtime
                            for item in files
                        ),
                        default=None,
                    )
                ),
            }

        return {
            "root_path": str(
                self._root
            ),
            "compressed": (
                self._compress
            ),
            "executions": (
                executions
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_snapshot_writer(
) -> SnapshotWriter:
    """
    Build snapshot writer.
    """

    return SnapshotWriter()