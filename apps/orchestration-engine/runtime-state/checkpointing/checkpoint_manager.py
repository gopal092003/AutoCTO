"""
=========================================================
Execution Checkpoint Manager
=========================================================
"""

from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import asdict
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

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
Checkpoint Metadata
=========================================================
"""


@dataclass(slots=True)
class CheckpointMetadata:
    """
    Checkpoint metadata descriptor.
    """

    checkpoint_id: str

    execution_id: str

    workflow_id: str

    created_at: datetime

    status: str

    completed_steps: int

    failed_steps: int

    pending_steps: int

    checksum: str | None = None

    version: str = "1.0.0"


"""
=========================================================
Checkpoint Snapshot
=========================================================
"""


@dataclass(slots=True)
class CheckpointSnapshot:
    """
    Serialized execution snapshot.
    """

    metadata: CheckpointMetadata

    payload: dict[
        str,
        Any,
    ]


"""
=========================================================
Checkpoint Store
=========================================================
"""


class CheckpointStore:
    """
    Filesystem-backed checkpoint store.
    """

    def __init__(
        self,
        *,
        root: str = (
            "./runtime-checkpoints"
        ),
    ) -> None:
        self._root = Path(
            root
        )

        self._root.mkdir(
            parents=True,
            exist_ok=True,
        )

    """
    =====================================================
    Persistence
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

        path = (
            self._root
            / f"{snapshot.metadata.execution_id}"
        )

        path.mkdir(
            parents=True,
            exist_ok=True,
        )

        filename = (
            path
            / (
                f"{snapshot.metadata.checkpoint_id}.json"
            )
        )

        content = {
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
            filename.write_text,
            json.dumps(
                content,
                indent=2,
            ),
        )

        logger.info(
            "Checkpoint persisted",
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
            filename
        )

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

        filename = (
            self._root
            / execution_id
            / f"{checkpoint_id}.json"
        )

        if not (
            filename.exists()
        ):
            return None

        raw = (
            await asyncio.to_thread(
                filename.read_text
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

        return CheckpointSnapshot(
            metadata=metadata,
            payload=content[
                "payload"
            ],
        )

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

        directory = (
            self._root
            / execution_id
        )

        if not (
            directory.exists()
        ):
            return None

        files = sorted(
            directory.glob(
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

        metadata = (
            self._deserialize_metadata(
                content[
                    "metadata"
                ]
            )
        )

        return CheckpointSnapshot(
            metadata=metadata,
            payload=content[
                "payload"
            ],
        )

    async def delete(
        self,
        execution_id: str,
        checkpoint_id: str,
    ) -> bool:
        """
        Delete checkpoint file.
        """

        filename = (
            self._root
            / execution_id
            / f"{checkpoint_id}.json"
        )

        if not (
            filename.exists()
        ):
            return False

        await asyncio.to_thread(
            filename.unlink
        )

        logger.warning(
            "Checkpoint deleted",
            extra={
                "checkpoint_id": (
                    checkpoint_id
                )
            },
        )

        return True

    async def list(
        self,
        execution_id: str,
    ) -> list[
        CheckpointMetadata
    ]:
        """
        List checkpoints for execution.
        """

        directory = (
            self._root
            / execution_id
        )

        if not (
            directory.exists()
        ):
            return []

        metadata: list[
            CheckpointMetadata
        ] = []

        for file in sorted(
            directory.glob(
                "*.json"
            )
        ):
            raw = (
                await asyncio.to_thread(
                    file.read_text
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
=========================================================
Checkpoint Manager
=========================================================
"""


class CheckpointManager:
    """
    Execution checkpoint orchestrator.
    """

    def __init__(
        self,
        *,
        store: (
            CheckpointStore
            | None
        ) = None,
    ) -> None:
        self._store = (
            store
            or CheckpointStore()
        )

    """
    =====================================================
    Checkpoint Creation
    =====================================================
    """

    async def create_checkpoint(
        self,
        plan: ExecutionPlan,
    ) -> (
        CheckpointSnapshot
    ):
        """
        Create execution checkpoint.
        """

        metadata = (
            CheckpointMetadata(
                checkpoint_id=str(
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
                status=(
                    plan.status.value
                ),
                completed_steps=(
                    len(
                        [
                            step
                            for step in (
                                plan.steps
                            )
                            if (
                                step.status
                                == StepExecutionStatus.COMPLETED
                            )
                        ]
                    )
                ),
                failed_steps=(
                    len(
                        [
                            step
                            for step in (
                                plan.steps
                            )
                            if (
                                step.status
                                == StepExecutionStatus.FAILED
                            )
                        ]
                    )
                ),
                pending_steps=(
                    len(
                        [
                            step
                            for step in (
                                plan.steps
                            )
                            if (
                                step.status
                                in {
                                    StepExecutionStatus.PENDING,
                                    StepExecutionStatus.READY,
                                    StepExecutionStatus.RUNNING,
                                }
                            )
                        ]
                    )
                ),
            )
        )

        snapshot = (
            CheckpointSnapshot(
                metadata=metadata,
                payload=(
                    self._serialize_plan(
                        plan
                    )
                ),
            )
        )

        await self._store.save(
            snapshot
        )

        return snapshot

    """
    =====================================================
    Recovery
    =====================================================
    """

    async def recover_latest(
        self,
        execution_id: str,
    ) -> (
        ExecutionPlan
        | None
    ):
        """
        Recover latest checkpoint.
        """

        snapshot = (
            await self._store.latest(
                execution_id
            )
        )

        if not snapshot:
            return None

        logger.warning(
            "Recovering execution from checkpoint",
            extra={
                "execution_id": (
                    execution_id
                ),
                "checkpoint_id": (
                    snapshot.metadata.checkpoint_id
                ),
            },
        )

        return self._deserialize_plan(
            snapshot.payload
        )

    async def recover_checkpoint(
        self,
        execution_id: str,
        checkpoint_id: str,
    ) -> (
        ExecutionPlan
        | None
    ):
        """
        Recover named checkpoint.
        """

        snapshot = (
            await self._store.load(
                execution_id,
                checkpoint_id,
            )
        )

        if not snapshot:
            return None

        return self._deserialize_plan(
            snapshot.payload
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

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
    Deserialization
    =====================================================
    """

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
    Introspection
    =====================================================
    """

    async def list_checkpoints(
        self,
        execution_id: str,
    ) -> list[
        CheckpointMetadata
    ]:
        """
        Retrieve checkpoint metadata.
        """

        return (
            await self._store.list(
                execution_id
            )
        )

    async def delete_checkpoint(
        self,
        execution_id: str,
        checkpoint_id: str,
    ) -> bool:
        """
        Remove checkpoint.
        """

        return (
            await self._store.delete(
                execution_id,
                checkpoint_id,
            )
        )


"""
=========================================================
Factory
=========================================================
"""


def create_checkpoint_manager(
) -> CheckpointManager:
    """
    Build checkpoint manager.
    """

    return (
        CheckpointManager()
    )