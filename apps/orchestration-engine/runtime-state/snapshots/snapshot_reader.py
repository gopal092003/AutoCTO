"""
=========================================================
Runtime Snapshot Reader
=========================================================
"""

from __future__ import annotations

import asyncio
import gzip
import json
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from autocto_orchestration_engine.runtime_state.snapshots.snapshot_writer import (
    RuntimeSnapshot,
)
from autocto_orchestration_engine.runtime_state.snapshots.snapshot_writer import (
    SnapshotMetadata,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionPlan,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStatus,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    ExecutionStep,
)
from autocto_orchestration_engine.src.domain.execution.ExecutionPlan import (
    StepExecutionStatus,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Snapshot Read Result
=========================================================
"""


@dataclass(slots=True)
class SnapshotReadResult:
    """
    Snapshot read operation result.
    """

    snapshot: (
        RuntimeSnapshot
        | None
    )

    found: bool

    path: (
        str | None
    ) = None

    error: (
        str | None
    ) = None


"""
=========================================================
Snapshot Reader
=========================================================
"""


class SnapshotReader:
    """
    Runtime snapshot loader and recovery utility.
    """

    def __init__(
        self,
        *,
        root_path: str = (
            "./runtime-snapshots"
        ),
    ) -> None:
        self._root = Path(
            root_path
        )

        self._root.mkdir(
            parents=True,
            exist_ok=True,
        )

    """
    =====================================================
    Snapshot Loading
    =====================================================
    """

    async def read(
        self,
        execution_id: str,
        snapshot_id: str,
    ) -> SnapshotReadResult:
        """
        Read runtime snapshot.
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
            logger.warning(
                "Snapshot not found",
                extra={
                    "execution_id": (
                        execution_id
                    ),
                    "snapshot_id": (
                        snapshot_id
                    ),
                },
            )

            return SnapshotReadResult(
                snapshot=None,
                found=False,
                error=(
                    "Snapshot not found"
                ),
            )

        try:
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

            snapshot = (
                RuntimeSnapshot(
                    metadata=(
                        self._deserialize_metadata(
                            content[
                                "metadata"
                            ]
                        )
                    ),
                    payload=content[
                        "payload"
                    ],
                )
            )

            logger.info(
                "Loaded runtime snapshot",
                extra={
                    "snapshot_id": (
                        snapshot_id
                    ),
                    "execution_id": (
                        execution_id
                    ),
                },
            )

            return SnapshotReadResult(
                snapshot=snapshot,
                found=True,
                path=str(
                    target
                ),
            )

        except Exception as error:
            logger.exception(
                "Failed to read snapshot",
                exc_info=error,
            )

            return SnapshotReadResult(
                snapshot=None,
                found=False,
                path=str(
                    target
                ),
                error=str(
                    error
                ),
            )

    async def latest(
        self,
        execution_id: str,
    ) -> SnapshotReadResult:
        """
        Read latest snapshot.
        """

        execution_dir = (
            self._root
            / execution_id
        )

        if not (
            execution_dir.exists()
        ):
            return SnapshotReadResult(
                snapshot=None,
                found=False,
                error=(
                    "Execution snapshots "
                    "not found"
                ),
            )

        files = sorted(
            execution_dir.glob(
                "*.json*"
            ),
            key=lambda item: (
                item.stat().st_mtime
            ),
            reverse=True,
        )

        if not files:
            return SnapshotReadResult(
                snapshot=None,
                found=False,
                error=(
                    "No snapshots available"
                ),
            )

        latest_file = files[0]

        snapshot_id = (
            latest_file.name.replace(
                ".json.gz",
                "",
            ).replace(
                ".json",
                "",
            )
        )

        return await self.read(
            execution_id,
            snapshot_id,
        )

    """
    =====================================================
    Recovery
    =====================================================
    """

    async def restore_plan(
        self,
        execution_id: str,
        snapshot_id: str,
    ) -> (
        ExecutionPlan
        | None
    ):
        """
        Restore execution plan.
        """

        result = await self.read(
            execution_id,
            snapshot_id,
        )

        if not (
            result.found
            and result.snapshot
        ):
            return None

        return self._deserialize_plan(
            result.snapshot.payload
        )

    async def restore_latest(
        self,
        execution_id: str,
    ) -> (
        ExecutionPlan
        | None
    ):
        """
        Restore latest execution snapshot.
        """

        result = await self.latest(
            execution_id
        )

        if not (
            result.found
            and result.snapshot
        ):
            return None

        return self._deserialize_plan(
            result.snapshot.payload
        )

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
        List snapshot metadata.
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
            try:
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

            except Exception:
                logger.exception(
                    "Failed loading snapshot metadata",
                    extra={
                        "file": str(
                            file_path
                        )
                    },
                )

        return metadata

    """
    =====================================================
    Serialization
    =====================================================
    """

    def _deserialize_metadata(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> SnapshotMetadata:
        """
        Deserialize snapshot metadata.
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

    def _deserialize_plan(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> ExecutionPlan:
        """
        Restore execution plan.
        """

        steps = [
            self._deserialize_step(
                item
            )
            for item in (
                payload[
                    "steps"
                ]
            )
        ]

        plan = ExecutionPlan(
            id=payload["id"],
            workflow_id=(
                payload[
                    "workflow_id"
                ]
            ),
            triggered_by_id=(
                payload[
                    "triggered_by_id"
                ]
            ),
            steps=steps,
            input_data=payload.get(
                "input_data",
                {},
            ),
            context=payload.get(
                "context",
                {},
            ),
            metadata=payload.get(
                "metadata",
                {},
            ),
            correlation_id=payload.get(
                "correlation_id"
            ),
        )

        plan.status = (
            ExecutionStatus[
                payload[
                    "status"
                ]
            ]
        )

        plan.outputs = payload.get(
            "outputs",
            {},
        )

        if payload.get(
            "started_at"
        ):
            plan.started_at = (
                datetime.fromisoformat(
                    payload[
                        "started_at"
                    ]
                )
            )

        if payload.get(
            "completed_at"
        ):
            plan.completed_at = (
                datetime.fromisoformat(
                    payload[
                        "completed_at"
                    ]
                )
            )

        return plan

    def _deserialize_step(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> ExecutionStep:
        """
        Restore execution step.
        """

        step = ExecutionStep(
            id=payload["id"],
            name=payload["name"],
            step_type=(
                payload[
                    "step_type"
                ]
            ),
            handler=payload[
                "handler"
            ],
            depends_on=payload.get(
                "depends_on",
                [],
            ),
            configuration=payload.get(
                "configuration",
                {},
            ),
            inputs=payload.get(
                "inputs",
                {},
            ),
            metadata=payload.get(
                "metadata",
                {},
            ),
            timeout_ms=payload.get(
                "timeout_ms",
                30000,
            ),
        )

        step.outputs = payload.get(
            "outputs",
            {}
        )

        step.status = (
            StepExecutionStatus[
                payload[
                    "status"
                ]
            ]
        )

        step.attempts = payload.get(
            "attempts",
            0,
        )

        step.error = payload.get(
            "error"
        )

        if payload.get(
            "started_at"
        ):
            step.started_at = (
                datetime.fromisoformat(
                    payload[
                        "started_at"
                    ]
                )
            )

        if payload.get(
            "completed_at"
        ):
            step.completed_at = (
                datetime.fromisoformat(
                    payload[
                        "completed_at"
                    ]
                )
            )

        return step

    """
    =====================================================
    Compression Utilities
    =====================================================
    """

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
            "executions": (
                executions
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_snapshot_reader(
) -> SnapshotReader:
    """
    Build snapshot reader.
    """

    return SnapshotReader()