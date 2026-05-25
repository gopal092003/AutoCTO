"""
=========================================================
Vector Search Engine
=========================================================
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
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

from autocto_memory_service.embeddings.generator import (
    EmbeddingGenerator,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Vector Document
=========================================================
"""


@dataclass(slots=True)
class VectorDocument:
    """
    Vector indexed document.
    """

    document_id: str

    tenant_id: str

    project_id: str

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
Vector Search Result
=========================================================
"""


@dataclass(slots=True)
class VectorSearchResult:
    """
    Semantic vector retrieval result.
    """

    document: VectorDocument

    score: float


"""
=========================================================
Vector Search Engine
=========================================================
"""


class VectorSearchEngine:
    """
    Qdrant-backed vector retrieval engine.
    """

    COLLECTION_NAME = (
        "vector_documents"
    )

    def __init__(
        self,
        *,
        client: (
            AsyncQdrantClient
        ),
        embeddings: (
            EmbeddingGenerator
        ),
    ) -> None:
        self._client = client

        self._embeddings = (
            embeddings
        )

        self._initialized = (
            False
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
        Initialize vector collection.
        """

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
                                self._embeddings.dimensions()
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
            "Vector search engine initialized",
            extra={
                "collection": (
                    self.COLLECTION_NAME
                )
            },
        )

    """
    =====================================================
    Indexing
    =====================================================
    """

    async def index(
        self,
        *,
        document_id: str,
        tenant_id: str,
        project_id: str,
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
        VectorDocument
    ):
        """
        Index semantic vector document.
        """

        embedding_result = (
            await self._embeddings.generate(
                content
            )
        )

        document = (
            VectorDocument(
                document_id=(
                    document_id
                ),
                tenant_id=(
                    tenant_id
                ),
                project_id=(
                    project_id
                ),
                content=content,
                embedding=(
                    embedding_result.embedding
                ),
                created_at=(
                    datetime.now(
                        UTC
                    )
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

        payload = (
            self.serialize_document(
                document
            )
        )

        await self._client.upsert(
            collection_name=(
                self.COLLECTION_NAME
            ),
            points=[
                PointStruct(
                    id=document_id,
                    vector=(
                        document.embedding
                    ),
                    payload=payload,
                )
            ],
        )

        logger.info(
            "Vector document indexed",
            extra={
                "document_id": (
                    document_id
                ),
                "tenant_id": (
                    tenant_id
                ),
            },
        )

        return document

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
        tags: (
            list[str]
            | None
        ) = None,
        min_score: float = 0.0,
    ) -> list[
        VectorSearchResult
    ]:
        """
        Execute semantic vector search.
        """

        query_embedding = (
            await self._embeddings.generate(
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

        if tags:
            for tag in tags:
                conditions.append(
                    FieldCondition(
                        key="tags",
                        match=(
                            MatchValue(
                                value=tag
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
                    query_embedding.embedding
                ),
                query_filter=(
                    Filter(
                        must=conditions
                    )
                ),
                limit=limit,
                score_threshold=(
                    min_score
                ),
            )
        )

        response: list[
            VectorSearchResult
        ] = []

        for result in results:
            payload = (
                result.payload
                or {}
            )

            document = (
                self.deserialize_document(
                    payload
                )
            )

            response.append(
                VectorSearchResult(
                    document=document,
                    score=float(
                        result.score
                    ),
                )
            )

        logger.info(
            "Vector search executed",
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
    Hybrid Search
    =====================================================
    """

    async def hybrid_search(
        self,
        *,
        tenant_id: str,
        query: str,
        keyword_results: (
            list[
                VectorSearchResult
            ]
            | None
        ) = None,
        limit: int = 10,
    ) -> list[
        VectorSearchResult
    ]:
        """
        Merge semantic and keyword retrieval.
        """

        semantic_results = (
            await self.search(
                tenant_id=(
                    tenant_id
                ),
                query=query,
                limit=limit,
            )
        )

        merged: dict[
            str,
            VectorSearchResult,
        ] = {}

        for result in (
            semantic_results
        ):
            merged[
                result.document.document_id
            ] = result

        if keyword_results:
            for result in (
                keyword_results
            ):
                existing = merged.get(
                    result.document.document_id
                )

                if existing:
                    existing.score = (
                        existing.score
                        + result.score
                    ) / 2

                else:
                    merged[
                        result.document.document_id
                    ] = result

        ranked = sorted(
            merged.values(),
            key=lambda item: (
                item.score
            ),
            reverse=True,
        )

        return ranked[
            :limit
        ]

    """
    =====================================================
    Retrieval
    =====================================================
    """

    async def get(
        self,
        document_id: str,
    ) -> (
        VectorDocument
        | None
    ):
        """
        Retrieve indexed vector document.
        """

        results = (
            await self._client.retrieve(
                collection_name=(
                    self.COLLECTION_NAME
                ),
                ids=[document_id],
            )
        )

        if not results:
            return None

        payload = (
            results[
                0
            ].payload
            or {}
        )

        return (
            self.deserialize_document(
                payload
            )
        )

    """
    =====================================================
    Deletion
    =====================================================
    """

    async def delete(
        self,
        document_id: str,
    ) -> bool:
        """
        Delete vector document.
        """

        try:
            await (
                self._client.delete(
                    collection_name=(
                        self.COLLECTION_NAME
                    ),
                    points_selector=[
                        document_id
                    ],
                )
            )

            logger.info(
                "Vector document deleted",
                extra={
                    "document_id": (
                        document_id
                    )
                },
            )

            return True

        except Exception as error:
            logger.exception(
                "Vector deletion failed",
                exc_info=error,
            )

            return False

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_document(
        self,
        document: (
            VectorDocument
        ),
    ) -> dict[str, Any]:
        """
        Serialize vector document.
        """

        return {
            "document_id": (
                document.document_id
            ),
            "tenant_id": (
                document.tenant_id
            ),
            "project_id": (
                document.project_id
            ),
            "content": (
                document.content
            ),
            "created_at": (
                document.created_at.isoformat()
            ),
            "metadata": (
                document.metadata
            ),
            "tags": (
                document.tags
            ),
        }

    def deserialize_document(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> (
        VectorDocument
    ):
        """
        Deserialize vector document.
        """

        return (
            VectorDocument(
                document_id=(
                    payload[
                        "document_id"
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

    def serialize_result(
        self,
        result: (
            VectorSearchResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize search result.
        """

        return {
            "score": (
                result.score
            ),
            "document": (
                self.serialize_document(
                    result.document
                )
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
        Build vector diagnostics.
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
                self._embeddings.model_name()
            ),
            "vector_dimensions": (
                self._embeddings.dimensions()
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


def create_vector_search_engine(
    *,
    client: (
        AsyncQdrantClient
    ),
    embeddings: (
        EmbeddingGenerator
    ),
) -> (
    VectorSearchEngine
):
    """
    Build vector retrieval engine.
    """

    return (
        VectorSearchEngine(
            client=client,
            embeddings=(
                embeddings
            ),
        )
    )