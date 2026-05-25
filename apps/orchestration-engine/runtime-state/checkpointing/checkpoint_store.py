"""
=========================================================
Persistent Checkpoint Store
=========================================================
"""

from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import asdict
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

from autocto_orchestration_engine.runtime_state.checkpointing.checkpoint_manager import (
    CheckpointMetadata,
)
from autocto_orchestration_engine.runtime_state.checkpointing.checkpoint_manager import (
    CheckpointSnapshot,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Checkpoint Store
=========================================================
"""


class PersistentCheckpointStore:
    """
    Filesystem-backed checkpoint persistence.
    """

    def __init__(
        self,
        *,
        root_path: str = (
            "./runtime-checkpoints"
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
    Save
    =====================================================
    """

    async def save(
        self,
        snapshot: (
            CheckpointSnapshot
        ),
    ) -> str:
        """
        Persist checkpoint snapshot.
        """

        execution_dir = (
            self._root
            / snapshot.metadata.execution_id
        )

        execution_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        file_path = (
            execution_dir
            / (
                f"{snapshot.metadata.checkpoint_id}.json"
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

        await asyncio.to_thread(
            file_path.write_text,
            json.dumps(
                payload,
                indent=2,
                ensure_ascii=False,
            ),
        )

        logger.info(
            "Checkpoint saved",
            extra={
                "checkpoint_id": (
                    snapshot.metadata.checkpoint_id
                ),
                "execution_id": (
                    snapshot.metadata.execution_id
                ),
            },
        )

        return str(
            file_path
        )

    """
    =====================================================
    Load
    =====================================================
    """

    async def load(
        self,
        execution_id: str,
        checkpoint_id: str,
    ) -> (
        CheckpointSnapshot
        | None
    ):
        """
        Load checkpoint snapshot.
        """

        file_path = (
            self._root
            / execution_id
            / f"{checkpoint_id}.json"
        )

        if not (
            file_path.exists()
        ):
            logger.warning(
                "Checkpoint not found",
                extra={
                    "execution_id": (
                        execution_id
                    ),
                    "checkpoint_id": (
                        checkpoint_id
                    ),
                },
            )

            return None

        raw = (
            await asyncio.to_thread(
                file_path.read_text
            )
        )

        content = json.loads(
            raw
        )

        return (
            CheckpointSnapshot(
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

    """
    =====================================================
    Latest Snapshot
    =====================================================
    """

    async def latest(
        self,
        execution_id: str,
    ) -> (
        CheckpointSnapshot
        | None
    ):
        """
        Retrieve latest checkpoint.
        """

        execution_dir = (
            self._root
            / execution_id
        )

        if not (
            execution_dir.exists()
        ):
            return None

        files = sorted(
            execution_dir.glob(
                "*.json"
            ),
            key=lambda item: (
                item.stat().st_mtime
            ),
            reverse=True,
        )

        if not files:
            return None

        latest_file = files[0]

        raw = (
            await asyncio.to_thread(
                latest_file.read_text
            )
        )

        content = json.loads(
            raw
        )

        logger.info(
            "Loaded latest checkpoint",
            extra={
                "execution_id": (
                    execution_id
                ),
                "checkpoint_file": (
                    latest_file.name
                ),
            },
        )

        return (
            CheckpointSnapshot(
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

    """
    =====================================================
    Listing
    =====================================================
    """

    async def list(
        self,
        execution_id: str,
    ) -> list[
        CheckpointMetadata
    ]:
        """
        List checkpoint metadata.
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
            CheckpointMetadata
        ] = []

        for file_path in sorted(
            execution_dir.glob(
                "*.json"
            )
        ):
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
    Delete
    =====================================================
    """

    async def delete(
        self,
        execution_id: str,
        checkpoint_id: str,
    ) -> bool:
        """
        Delete checkpoint snapshot.
        """

        file_path = (
            self._root
            / execution_id
            / f"{checkpoint_id}.json"
        )

        if not (
            file_path.exists()
        ):
            return False

        await asyncio.to_thread(
            file_path.unlink
        )

        logger.warning(
            "Checkpoint deleted",
            extra={
                "execution_id": (
                    execution_id
                ),
                "checkpoint_id": (
                    checkpoint_id
                ),
            },
        )

        return True

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def prune(
        self,
        execution_id: str,
        *,
        keep_latest: int = 5,
    ) -> int:
        """
        Remove older checkpoints.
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
                "*.json"
            ),
            key=lambda item: (
                item.stat().st_mtime
            ),
            reverse=True,
        )

        stale = files[
            keep_latest:
        ]

        for file_path in stale:
            await asyncio.to_thread(
                file_path.unlink
            )

        if stale:
            logger.warning(
                "Pruned checkpoints",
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
            CheckpointMetadata
        ),
    ) -> dict[str, Any]:
        """
        Serialize metadata.
        """

        payload = asdict(
            metadata
        )

        payload[
            "created_at"
        ] = (
            metadata.created_at.isoformat()
        )

        return payload

    def _deserialize_metadata(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> CheckpointMetadata:
        """
        Deserialize metadata.
        """

        return (
            CheckpointMetadata(
                checkpoint_id=(
                    payload[
                        "checkpoint_id"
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
                status=payload[
                    "status"
                ],
                completed_steps=(
                    payload[
                        "completed_steps"
                    ]
                ),
                failed_steps=(
                    payload[
                        "failed_steps"
                    ]
                ),
                pending_steps=(
                    payload[
                        "pending_steps"
                    ]
                ),
                checksum=payload.get(
                    "checksum"
                ),
                version=payload.get(
                    "version",
                    "1.0.0",
                ),
            )
        )

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build storage snapshot.
        """

        executions = {}

        for execution_dir in (
            self._root.iterdir()
        ):
            if not (
                execution_dir.is_dir()
            ):
                continue

            files = list(
                execution_dir.glob(
                    "*.json"
                )
            )

            executions[
                execution_dir.name
            ] = {
                "checkpoints": (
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


def create_checkpoint_store(
) -> PersistentCheckpointStore:
    """
    Build persistent checkpoint store.
    """

    return (
        PersistentCheckpointStore()
    )