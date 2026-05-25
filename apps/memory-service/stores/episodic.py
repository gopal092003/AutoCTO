"""
=========================================================
Episodic Memory Store
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

from pymongo import ASCENDING
from pymongo.asynchronous.collection import (
    AsyncCollection,
)
from pymongo.asynchronous.database import (
    AsyncDatabase,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Memory Type
=========================================================
"""


class EpisodicMemoryType(
    str,
    Enum,
):
    """
    Episodic memory classification.
    """

    EXECUTION = "EXECUTION"

    AGENT_ACTIVITY = (
        "AGENT_ACTIVITY"
    )

    USER_ACTION = (
        "USER_ACTION"
    )

    TOOL_CALL = (
        "TOOL_CALL"
    )

    ERROR = "ERROR"

    DEPLOYMENT = (
        "DEPLOYMENT"
    )

    WORKFLOW = (
        "WORKFLOW"
    )


"""
=========================================================
Memory Record
=========================================================
"""


@dataclass(slots=True)
class EpisodicMemory:
    """
    Episodic runtime memory entry.
    """

    memory_id: str

    tenant_id: str

    project_id: str

    execution_id: str

    memory_type: (
        EpisodicMemoryType
    )

    content: dict[
        str,
        Any,
    ]

    tags: list[str]

    created_at: datetime

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Store Result
=========================================================
"""


@dataclass(slots=True)
class EpisodicStoreResult:
    """
    Memory persistence result.
    """

    success: bool

    memory_id: str

    created_at: datetime

    error: (
        str | None
    ) = None


"""
=========================================================
Episodic Memory Store
=========================================================
"""


class EpisodicMemoryStore:
    """
    Mongo-backed episodic memory store.
    """

    COLLECTION_NAME = (
        "episodic_memory"
    )

    def __init__(
        self,
        *,
        database: (
            AsyncDatabase
        ),
    ) -> None:
        self._database = (
            database
        )

        self._collection: (
            AsyncCollection
        ) = database[
            self.COLLECTION_NAME
        ]

        self._initialized = (
            False
        )

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Initialization
    =====================================================
    """

    async def initialize(
        self,
    ) -> None:
        """
        Initialize indexes.
        """

        async with self._lock:
            if self._initialized:
                return

            await (
                self._collection.create_index(
                    [
                        (
                            "tenant_id",
                            ASCENDING,
                        ),
                        (
                            "project_id",
                            ASCENDING,
                        ),
                    ]
                )
            )

            await (
                self._collection.create_index(
                    [
                        (
                            "execution_id",
                            ASCENDING,
                        )
                    ]
                )
            )

            await (
                self._collection.create_index(
                    [
                        (
                            "memory_type",
                            ASCENDING,
                        )
                    ]
                )
            )

            await (
                self._collection.create_index(
                    [
                        (
                            "created_at",
                            ASCENDING,
                        )
                    ]
                )
            )

            await (
                self._collection.create_index(
                    [
                        (
                            "tags",
                            ASCENDING,
                        )
                    ]
                )
            )

            self._initialized = (
                True
            )

        logger.info(
            "Episodic memory store initialized"
        )

    """
    =====================================================
    Persistence
    =====================================================
    """

    async def store(
        self,
        *,
        tenant_id: str,
        project_id: str,
        execution_id: str,
        memory_type: (
            EpisodicMemoryType
        ),
        content: dict[
            str,
            Any,
        ],
        tags: (
            list[str]
            | None
        ) = None,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> EpisodicStoreResult:
        """
        Persist episodic memory.
        """

        memory_id = str(
            uuid.uuid4()
        )

        created_at = (
            datetime.now(
                UTC
            )
        )

        memory = (
            EpisodicMemory(
                memory_id=(
                    memory_id
                ),
                tenant_id=(
                    tenant_id
                ),
                project_id=(
                    project_id
                ),
                execution_id=(
                    execution_id
                ),
                memory_type=(
                    memory_type
                ),
                content=content,
                tags=(
                    tags
                    or []
                ),
                created_at=(
                    created_at
                ),
                metadata=(
                    metadata
                    or {}
                ),
            )
        )

        try:
            await (
                self._collection.insert_one(
                    self.serialize(
                        memory
                    )
                )
            )

            logger.info(
                "Episodic memory stored",
                extra={
                    "memory_id": (
                        memory_id
                    ),
                    "execution_id": (
                        execution_id
                    ),
                    "memory_type": (
                        memory_type.value
                    ),
                },
            )

            return (
                EpisodicStoreResult(
                    success=True,
                    memory_id=(
                        memory_id
                    ),
                    created_at=(
                        created_at
                    ),
                )
            )

        except Exception as error:
            logger.exception(
                "Failed to store episodic memory",
                exc_info=error,
            )

            return (
                EpisodicStoreResult(
                    success=False,
                    memory_id=(
                        memory_id
                    ),
                    created_at=(
                        created_at
                    ),
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    Retrieval
    =====================================================
    """

    async def get(
        self,
        memory_id: str,
    ) -> (
        EpisodicMemory
        | None
    ):
        """
        Retrieve memory by id.
        """

        document = (
            await self._collection.find_one(
                {
                    "memory_id": (
                        memory_id
                    )
                }
            )
        )

        if not document:
            return None

        return self.deserialize(
            document
        )

    async def list_by_execution(
        self,
        *,
        execution_id: str,
        limit: int = 100,
    ) -> list[
        EpisodicMemory
    ]:
        """
        Retrieve execution memories.
        """

        cursor = (
            self._collection.find(
                {
                    "execution_id": (
                        execution_id
                    )
                }
            )
            .sort(
                "created_at",
                ASCENDING,
            )
            .limit(limit)
        )

        documents = (
            await cursor.to_list(
                length=limit
            )
        )

        return [
            self.deserialize(
                item
            )
            for item in documents
        ]

    async def list_by_project(
        self,
        *,
        tenant_id: str,
        project_id: str,
        limit: int = 100,
    ) -> list[
        EpisodicMemory
    ]:
        """
        Retrieve project episodic memories.
        """

        cursor = (
            self._collection.find(
                {
                    "tenant_id": (
                        tenant_id
                    ),
                    "project_id": (
                        project_id
                    ),
                }
            )
            .sort(
                "created_at",
                -1,
            )
            .limit(limit)
        )

        documents = (
            await cursor.to_list(
                length=limit
            )
        )

        return [
            self.deserialize(
                item
            )
            for item in documents
        ]

    async def search_by_tags(
        self,
        *,
        tenant_id: str,
        tags: list[str],
        limit: int = 50,
    ) -> list[
        EpisodicMemory
    ]:
        """
        Search memories by tags.
        """

        cursor = (
            self._collection.find(
                {
                    "tenant_id": (
                        tenant_id
                    ),
                    "tags": {
                        "$in": tags
                    },
                }
            )
            .sort(
                "created_at",
                -1,
            )
            .limit(limit)
        )

        documents = (
            await cursor.to_list(
                length=limit
            )
        )

        return [
            self.deserialize(
                item
            )
            for item in documents
        ]

    """
    =====================================================
    Deletion
    =====================================================
    """

    async def delete(
        self,
        memory_id: str,
    ) -> bool:
        """
        Delete episodic memory.
        """

        result = (
            await self._collection.delete_one(
                {
                    "memory_id": (
                        memory_id
                    )
                }
            )
        )

        deleted = (
            result.deleted_count
            > 0
        )

        if deleted:
            logger.info(
                "Episodic memory deleted",
                extra={
                    "memory_id": (
                        memory_id
                    )
                },
            )

        return deleted

    async def purge_execution(
        self,
        execution_id: str,
    ) -> int:
        """
        Delete execution memories.
        """

        result = (
            await self._collection.delete_many(
                {
                    "execution_id": (
                        execution_id
                    )
                }
            )
        )

        logger.warning(
            "Execution episodic memory purged",
            extra={
                "execution_id": (
                    execution_id
                ),
                "deleted": (
                    result.deleted_count
                ),
            },
        )

        return int(
            result.deleted_count
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
        memory: (
            EpisodicMemory
        ),
    ) -> dict[str, Any]:
        """
        Serialize episodic memory.
        """

        return {
            "memory_id": (
                memory.memory_id
            ),
            "tenant_id": (
                memory.tenant_id
            ),
            "project_id": (
                memory.project_id
            ),
            "execution_id": (
                memory.execution_id
            ),
            "memory_type": (
                memory.memory_type.value
            ),
            "content": (
                memory.content
            ),
            "tags": (
                memory.tags
            ),
            "created_at": (
                memory.created_at
            ),
            "metadata": (
                memory.metadata
            ),
        }

    def deserialize(
        self,
        document: dict[
            str,
            Any,
        ],
    ) -> (
        EpisodicMemory
    ):
        """
        Deserialize episodic memory.
        """

        return (
            EpisodicMemory(
                memory_id=(
                    document[
                        "memory_id"
                    ]
                ),
                tenant_id=(
                    document[
                        "tenant_id"
                    ]
                ),
                project_id=(
                    document[
                        "project_id"
                    ]
                ),
                execution_id=(
                    document[
                        "execution_id"
                    ]
                ),
                memory_type=(
                    EpisodicMemoryType(
                        document[
                            "memory_type"
                        ]
                    )
                ),
                content=(
                    document.get(
                        "content",
                        {},
                    )
                ),
                tags=list(
                    document.get(
                        "tags",
                        [],
                    )
                ),
                created_at=(
                    document[
                        "created_at"
                    ]
                ),
                metadata=(
                    document.get(
                        "metadata",
                        {},
                    )
                ),
            )
        )

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    async def count(
        self,
    ) -> int:
        """
        Count stored memories.
        """

        return int(
            await self._collection.count_documents(
                {}
            )
        )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build runtime diagnostics.
        """

        return {
            "collection": (
                self.COLLECTION_NAME
            ),
            "initialized": (
                self._initialized
            ),
            "memory_count": (
                await self.count()
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_episodic_store(
    *,
    database: (
        AsyncDatabase
    ),
) -> (
    EpisodicMemoryStore
):
    """
    Build episodic memory store.
    """

    return (
        EpisodicMemoryStore(
            database=database
        )
    )