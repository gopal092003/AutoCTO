"""
=========================================================
Hybrid Search Engine
=========================================================
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

from autocto_memory_service.retrieval.bm25 import (
    BM25Retriever,
)
from autocto_memory_service.retrieval.bm25 import (
    BM25SearchResult,
)
from autocto_memory_service.retrieval.vector_search import (
    VectorSearchEngine,
)
from autocto_memory_service.retrieval.vector_search import (
    VectorSearchResult,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Hybrid Result
=========================================================
"""


@dataclass(slots=True)
class HybridSearchResult:
    """
    Combined hybrid retrieval result.
    """

    document_id: str

    tenant_id: str

    project_id: str

    content: str

    vector_score: float

    keyword_score: float

    combined_score: float

    metadata: dict[
        str,
        Any,
    ]

    tags: list[str]

    created_at: datetime


"""
=========================================================
Hybrid Search Engine
=========================================================
"""


class HybridSearchEngine:
    """
    Hybrid semantic + keyword retrieval engine.
    """

    def __init__(
        self,
        *,
        vector_search: (
            VectorSearchEngine
        ),
        bm25: BM25Retriever,
        vector_weight: float = 0.7,
        keyword_weight: float = 0.3,
    ) -> None:
        self._vector_search = (
            vector_search
        )

        self._bm25 = bm25

        self._vector_weight = (
            vector_weight
        )

        self._keyword_weight = (
            keyword_weight
        )

    """
    =====================================================
    Hybrid Search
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
        min_vector_score: float = 0.0,
    ) -> list[
        HybridSearchResult
    ]:
        """
        Execute hybrid retrieval search.
        """

        logger.info(
            "Hybrid retrieval started",
            extra={
                "query": query,
                "tenant_id": (
                    tenant_id
                ),
            },
        )

        vector_results = (
            await self._vector_search.search(
                tenant_id=(
                    tenant_id
                ),
                query=query,
                limit=(
                    limit * 2
                ),
                project_id=(
                    project_id
                ),
                tags=tags,
                min_score=(
                    min_vector_score
                ),
            )
        )

        keyword_results = (
            self._bm25.search(
                tenant_id=(
                    tenant_id
                ),
                query=query,
                limit=(
                    limit * 2
                ),
                project_id=(
                    project_id
                ),
            )
        )

        merged = (
            self._merge_results(
                vector_results=(
                    vector_results
                ),
                keyword_results=(
                    keyword_results
                ),
            )
        )

        ranked = sorted(
            merged.values(),
            key=lambda item: (
                item.combined_score
            ),
            reverse=True,
        )

        logger.info(
            "Hybrid retrieval completed",
            extra={
                "results": (
                    len(
                        ranked
                    )
                )
            },
        )

        return ranked[
            :limit
        ]

    """
    =====================================================
    Result Fusion
    =====================================================
    """

    def _merge_results(
        self,
        *,
        vector_results: list[
            VectorSearchResult
        ],
        keyword_results: list[
            BM25SearchResult
        ],
    ) -> dict[
        str,
        HybridSearchResult,
    ]:
        """
        Merge vector and keyword retrieval.
        """

        merged: dict[
            str,
            HybridSearchResult,
        ] = {}

        max_keyword_score = max(
            (
                result.score
                for result in (
                    keyword_results
                )
            ),
            default=1.0,
        )

        for result in (
            vector_results
        ):
            document = (
                result.document
            )

            combined_score = (
                result.score
                * self._vector_weight
            )

            merged[
                document.document_id
            ] = (
                HybridSearchResult(
                    document_id=(
                        document.document_id
                    ),
                    tenant_id=(
                        document.tenant_id
                    ),
                    project_id=(
                        document.project_id
                    ),
                    content=(
                        document.content
                    ),
                    vector_score=(
                        result.score
                    ),
                    keyword_score=0.0,
                    combined_score=(
                        combined_score
                    ),
                    metadata=(
                        document.metadata
                    ),
                    tags=(
                        document.tags
                    ),
                    created_at=(
                        document.created_at
                    ),
                )
            )

        for result in (
            keyword_results
        ):
            document = (
                result.document
            )

            normalized_keyword = (
                result.score
                / max(
                    1.0,
                    max_keyword_score,
                )
            )

            weighted_keyword = (
                normalized_keyword
                * self._keyword_weight
            )

            existing = merged.get(
                document.document_id
            )

            if existing:
                existing.keyword_score = (
                    normalized_keyword
                )

                existing.combined_score += (
                    weighted_keyword
                )

            else:
                merged[
                    document.document_id
                ] = (
                    HybridSearchResult(
                        document_id=(
                            document.document_id
                        ),
                        tenant_id=(
                            document.tenant_id
                        ),
                        project_id=(
                            document.project_id
                        ),
                        content=(
                            document.content
                        ),
                        vector_score=0.0,
                        keyword_score=(
                            normalized_keyword
                        ),
                        combined_score=(
                            weighted_keyword
                        ),
                        metadata=(
                            document.metadata
                        ),
                        tags=[],
                        created_at=(
                            document.created_at
                        ),
                    )
                )

        return merged

    """
    =====================================================
    Indexing
    =====================================================
    """

    async def index_document(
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
    ) -> None:
        """
        Index document into hybrid engines.
        """

        await self._vector_search.index(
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
            metadata=(
                metadata
                or {}
            ),
            tags=(
                tags
                or []
            ),
        )

        self._bm25.add_document(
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
            metadata=(
                metadata
                or {}
            ),
        )

        logger.info(
            "Hybrid document indexed",
            extra={
                "document_id": (
                    document_id
                )
            },
        )

    """
    =====================================================
    Deletion
    =====================================================
    """

    async def delete_document(
        self,
        document_id: str,
    ) -> bool:
        """
        Delete indexed hybrid document.
        """

        vector_deleted = (
            await self._vector_search.delete(
                document_id
            )
        )

        keyword_deleted = (
            self._bm25.remove_document(
                document_id
            )
        )

        deleted = (
            vector_deleted
            or keyword_deleted
        )

        if deleted:
            logger.info(
                "Hybrid document deleted",
                extra={
                    "document_id": (
                        document_id
                    )
                },
            )

        return deleted

    """
    =====================================================
    Utilities
    =====================================================
    """

    def weights(
        self,
    ) -> dict[str, float]:
        """
        Retrieve retrieval weights.
        """

        return {
            "vector": (
                self._vector_weight
            ),
            "keyword": (
                self._keyword_weight
            ),
        }

    def update_weights(
        self,
        *,
        vector_weight: float,
        keyword_weight: float,
    ) -> None:
        """
        Update retrieval weights.
        """

        total = (
            vector_weight
            + keyword_weight
        )

        if total <= 0:
            raise ValueError(
                (
                    "Hybrid weights "
                    "must be positive"
                )
            )

        self._vector_weight = (
            vector_weight
            / total
        )

        self._keyword_weight = (
            keyword_weight
            / total
        )

        logger.info(
            "Hybrid weights updated",
            extra={
                "vector": (
                    self._vector_weight
                ),
                "keyword": (
                    self._keyword_weight
                ),
            },
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: (
            HybridSearchResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize hybrid search result.
        """

        return {
            "document_id": (
                result.document_id
            ),
            "tenant_id": (
                result.tenant_id
            ),
            "project_id": (
                result.project_id
            ),
            "content": (
                result.content
            ),
            "vector_score": (
                result.vector_score
            ),
            "keyword_score": (
                result.keyword_score
            ),
            "combined_score": (
                result.combined_score
            ),
            "metadata": (
                result.metadata
            ),
            "tags": (
                result.tags
            ),
            "created_at": (
                result.created_at.isoformat()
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
        Build hybrid retrieval diagnostics.
        """

        vector_snapshot = (
            await self._vector_search.snapshot()
        )

        keyword_snapshot = (
            self._bm25.snapshot()
        )

        return {
            "weights": (
                self.weights()
            ),
            "vector_search": (
                vector_snapshot
            ),
            "keyword_search": (
                keyword_snapshot
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_hybrid_search_engine(
    *,
    vector_search: (
        VectorSearchEngine
    ),
    bm25: BM25Retriever,
    vector_weight: float = 0.7,
    keyword_weight: float = 0.3,
) -> (
    HybridSearchEngine
):
    """
    Build hybrid retrieval engine.
    """

    return (
        HybridSearchEngine(
            vector_search=(
                vector_search
            ),
            bm25=bm25,
            vector_weight=(
                vector_weight
            ),
            keyword_weight=(
                keyword_weight
            ),
        )
    )