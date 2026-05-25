"""
=========================================================
Semantic Memory Store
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

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
)
from qdrant_client.models import (
    FieldCondition,
)
from qdrant_client.models import (
    Filter,
)
from qdrant_client.models import (
    MatchValue,
)
from qdrant_client.models import (
    PointStruct,
)
from qdrant_client.models import (
    VectorParams,
)
from sentence_transformers import (
    SentenceTransformer,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Semantic Memory Type
=========================================================
"""


class SemanticMemoryType(
    str,
    Enum,
):
    """
    Semantic memory category.
    """

    DOCUMENTATION = (
        "DOCUMENTATION"
    )

    ARCHITECTURE = (
        "ARCHITECTURE"
    )

    CODE_CONTEXT = (
        "CODE_CONTEXT"
    )

    EXECUTION_CONTEXT = (
        "EXECUTION_CONTEXT"
    )

    KNOWLEDGE = (
        "KNOWLEDGE"
    )

    USER_INTENT = (
        "USER_INTENT"
    )

    CONVERSATION = (
        "CONVERSATION"
    )


"""
=========================================================
Semantic Memory
=========================================================
"""


@dataclass(slots=True)
class SemanticMemory:
    """
    Vectorized semantic memory.
    """

    memory_id: str

    tenant_id: str

    project_id: str

    memory_type: (
        SemanticMemoryType
    )

    content: str

    embedding: list[
        float
    ]

    created_at: datetime

    metadata: dict[
        str,
        Any,
    ]

    tags: list[str]


"""
=========================================================
Search Result
=========================================================
"""


@dataclass(slots=True)
class SemanticSearchResult:
    """
    Semantic similarity search result.
    """

    memory: SemanticMemory

    score: float


"""
=========================================================
Semantic Store Result
=========================================================
"""


@dataclass(slots=True)
class SemanticStoreResult:
    """
    Semantic persistence result.
    """

    success: bool

    memory_id: str

    created_at: datetime

    error: (
        str | None
    ) = None


"""
=========================================================
Semantic Memory Store
=========================================================
"""


class SemanticMemoryStore:
    """
    Qdrant-backed semantic memory store.
    """

    COLLECTION_NAME = (
        "semantic_memory"
    )

    EMBEDDING_MODEL = (
        "sentence-transformers/"
        "all-MiniLM-L6-v2"
    )

    VECTOR_SIZE = 384

    def __init__(
        self,
        *,
        client: (
            AsyncQdrantClient
        ),
    ) -> None:
        self._client = client

        self._encoder = (
            SentenceTransformer(
                self.EMBEDDING_MODEL
            )
        )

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
        Initialize semantic collection.
        """

        async with self._lock:
            if self._initialized:
                return

            collections = (
                await self._client.get_collections()
            )

            existing = [
                collection.name
                for collection in (
                    collections.collections
                )
            ]

            if (
                self.COLLECTION_NAME
                not in existing
            ):
                await (
                    self._client.create_collection(
                        collection_name=(
                            self.COLLECTION_NAME
                        ),
                        vectors_config=(
                            VectorParams(
                                size=(
                                    self.VECTOR_SIZE
                                ),
                                distance=(
                                    Distance.COSINE
                                ),
                            )
                        ),
                    )
                )

            self._initialized = (
                True
            )

        logger.info(
            "Semantic memory store initialized"
        )

    """
    =====================================================
    Embeddings
    =====================================================
    """

    async def embed(
        self,
        text: str,
    ) -> list[
        float
    ]:
        """
        Generate semantic embedding.
        """

        embedding = (
            self._encoder.encode(
                text
            )
        )

        return embedding.tolist()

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
        memory_type: (
            SemanticMemoryType
        ),
        content: str,
        metadata: (
            dict[str, Any]
            | None
        ) = None,
        tags: (
            list[str]
            | None
        ) = None,
    ) -> (
        SemanticStoreResult
    ):
        """
        Persist semantic memory.
        """

        memory_id = str(
            uuid.uuid4()
        )

        created_at = (
            datetime.now(
                UTC
            )
        )

        try:
            embedding = (
                await self.embed(
                    content
                )
            )

            memory = (
                SemanticMemory(
                    memory_id=(
                        memory_id
                    ),
                    tenant_id=(
                        tenant_id
                    ),
                    project_id=(
                        project_id
                    ),
                    memory_type=(
                        memory_type
                    ),
                    content=content,
                    embedding=(
                        embedding
                    ),
                    created_at=(
                        created_at
                    ),
                    metadata=(
                        metadata
                        or {}
                    ),
                    tags=(
                        tags
                        or []
                    ),
                )
            )

            await (
                self._client.upsert(
                    collection_name=(
                        self.COLLECTION_NAME
                    ),
                    points=[
                        PointStruct(
                            id=memory_id,
                            vector=(
                                embedding
                            ),
                            payload=(
                                self.serialize(
                                    memory
                                )
                            ),
                        )
                    ],
                )
            )

            logger.info(
                "Semantic memory stored",
                extra={
                    "memory_id": (
                        memory_id
                    ),
                    "memory_type": (
                        memory_type.value
                    ),
                },
            )

            return (
                SemanticStoreResult(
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
                "Semantic memory store failed",
                exc_info=error,
            )

            return (
                SemanticStoreResult(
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
    Search
    =====================================================
    """

    async def search(
        self,
        *,
        tenant_id: str,
        query: str,
        limit: int = 10,
        project_id: (
            str | None
        ) = None,
        memory_type: (
            SemanticMemoryType
            | None
        ) = None,
    ) -> list[
        SemanticSearchResult
    ]:
        """
        Execute semantic similarity search.
        """

        query_embedding = (
            await self.embed(
                query
            )
        )

        conditions = [
            FieldCondition(
                key="tenant_id",
                match=(
                    MatchValue(
                        value=(
                            tenant_id
                        )
                    )
                ),
            )
        ]

        if project_id:
            conditions.append(
                FieldCondition(
                    key="project_id",
                    match=(
                        MatchValue(
                            value=(
                                project_id
                            )
                        )
                    ),
                )
            )

        if memory_type:
            conditions.append(
                FieldCondition(
                    key="memory_type",
                    match=(
                        MatchValue(
                            value=(
                                memory_type.value
                            )
                        )
                    ),
                )
            )

        results = (
            await self._client.search(
                collection_name=(
                    self.COLLECTION_NAME
                ),
                query_vector=(
                    query_embedding
                ),
                query_filter=(
                    Filter(
                        must=conditions
                    )
                ),
                limit=limit,
            )
        )

        response: list[
            SemanticSearchResult
        ] = []

        for result in results:
            payload = (
                result.payload
                or {}
            )

            memory = (
                self.deserialize(
                    payload
                )
            )

            response.append(
                SemanticSearchResult(
                    memory=memory,
                    score=float(
                        result.score
                    ),
                )
            )

        logger.info(
            "Semantic search executed",
            extra={
                "query": query,
                "results": (
                    len(
                        response
                    )
                ),
            },
        )

        return response

    """
    =====================================================
    Retrieval
    =====================================================
    """

    async def get(
        self,
        memory_id: str,
    ) -> (
        SemanticMemory
        | None
    ):
        """
        Retrieve semantic memory.
        """

        records = (
            await self._client.retrieve(
                collection_name=(
                    self.COLLECTION_NAME
                ),
                ids=[memory_id],
            )
        )

        if not records:
            return None

        payload = (
            records[
                0
            ].payload
            or {}
        )

        return self.deserialize(
            payload
        )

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
        Delete semantic memory.
        """

        try:
            await (
                self._client.delete(
                    collection_name=(
                        self.COLLECTION_NAME
                    ),
                    points_selector=[
                        memory_id
                    ],
                )
            )

            logger.info(
                "Semantic memory deleted",
                extra={
                    "memory_id": (
                        memory_id
                    )
                },
            )

            return True

        except Exception as error:
            logger.exception(
                "Semantic memory deletion failed",
                exc_info=error,
            )

            return False

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
        memory: (
            SemanticMemory
        ),
    ) -> dict[str, Any]:
        """
        Serialize semantic memory.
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
            "memory_type": (
                memory.memory_type.value
            ),
            "content": (
                memory.content
            ),
            "created_at": (
                memory.created_at.isoformat()
            ),
            "metadata": (
                memory.metadata
            ),
            "tags": (
                memory.tags
            ),
        }

    def deserialize(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> (
        SemanticMemory
    ):
        """
        Deserialize semantic memory.
        """

        return (
            SemanticMemory(
                memory_id=(
                    payload[
                        "memory_id"
                    ]
                ),
                tenant_id=(
                    payload[
                        "tenant_id"
                    ]
                ),
                project_id=(
                    payload[
                        "project_id"
                    ]
                ),
                memory_type=(
                    SemanticMemoryType(
                        payload[
                            "memory_type"
                        ]
                    )
                ),
                content=(
                    payload[
                        "content"
                    ]
                ),
                embedding=[],
                created_at=(
                    datetime.fromisoformat(
                        payload[
                            "created_at"
                        ]
                    )
                ),
                metadata=(
                    payload.get(
                        "metadata",
                        {},
                    )
                ),
                tags=list(
                    payload.get(
                        "tags",
                        [],
                    )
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
        Build semantic diagnostics.
        """

        collections = (
            await self._client.get_collections()
        )

        return {
            "collection": (
                self.COLLECTION_NAME
            ),
            "initialized": (
                self._initialized
            ),
            "embedding_model": (
                self.EMBEDDING_MODEL
            ),
            "vector_size": (
                self.VECTOR_SIZE
            ),
            "collections": [
                collection.name
                for collection in (
                    collections.collections
                )
            ],
        }


"""
=========================================================
Factory
=========================================================
"""


def create_semantic_store(
    *,
    client: (
        AsyncQdrantClient
    ),
) -> (
    SemanticMemoryStore
):
    """
    Build semantic memory store.
    """

    return (
        SemanticMemoryStore(
            client=client
        )
    )