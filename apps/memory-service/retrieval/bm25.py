"""
=========================================================
BM25 Retrieval Engine
=========================================================
"""

from __future__ import annotations

import logging
import math
import re
from collections import Counter
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any


logger = logging.getLogger(
    __name__
)


"""
=========================================================
BM25 Document
=========================================================
"""


@dataclass(slots=True)
class BM25Document:
    """
    Indexed BM25 document.
    """

    document_id: str

    tenant_id: str

    project_id: str

    content: str

    tokens: list[str]

    created_at: datetime

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
BM25 Search Result
=========================================================
"""


@dataclass(slots=True)
class BM25SearchResult:
    """
    Ranked BM25 retrieval result.
    """

    document: BM25Document

    score: float


"""
=========================================================
BM25 Retriever
=========================================================
"""


class BM25Retriever:
    """
    Lightweight BM25 keyword retrieval engine.
    """

    K1 = 1.5

    B = 0.75

    def __init__(
        self,
    ) -> None:
        self._documents: dict[
            str,
            BM25Document,
        ] = {}

        self._doc_freqs: dict[
            str,
            int,
        ] = {}

        self._term_freqs: dict[
            str,
            Counter[str],
        ] = {}

        self._doc_lengths: dict[
            str,
            int,
        ] = {}

        self._average_doc_length = (
            0.0
        )

    """
    =====================================================
    Tokenization
    =====================================================
    """

    def tokenize(
        self,
        text: str,
    ) -> list[str]:
        """
        Tokenize normalized text.
        """

        normalized = text.lower()

        normalized = re.sub(
            r"[^a-zA-Z0-9\s]",
            " ",
            normalized,
        )

        tokens = [
            token.strip()
            for token in (
                normalized.split()
            )
            if token.strip()
        ]

        return tokens

    """
    =====================================================
    Indexing
    =====================================================
    """

    def add_document(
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
    ) -> BM25Document:
        """
        Index document into BM25 corpus.
        """

        tokens = self.tokenize(
            content
        )

        document = (
            BM25Document(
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
                tokens=tokens,
                created_at=(
                    datetime.now(
                        UTC
                    )
                ),
                metadata=(
                    metadata
                    or {}
                ),
            )
        )

        self._documents[
            document_id
        ] = document

        frequencies = Counter(
            tokens
        )

        self._term_freqs[
            document_id
        ] = frequencies

        self._doc_lengths[
            document_id
        ] = len(tokens)

        for term in set(
            tokens
        ):
            self._doc_freqs[
                term
            ] = (
                self._doc_freqs.get(
                    term,
                    0,
                )
                + 1
            )

        self._recalculate_average_length()

        logger.debug(
            "BM25 document indexed",
            extra={
                "document_id": (
                    document_id
                ),
                "tokens": (
                    len(tokens)
                ),
            },
        )

        return document

    def remove_document(
        self,
        document_id: str,
    ) -> bool:
        """
        Remove indexed document.
        """

        document = (
            self._documents.get(
                document_id
            )
        )

        if not document:
            return False

        for term in set(
            document.tokens
        ):
            if (
                term
                in self._doc_freqs
            ):
                self._doc_freqs[
                    term
                ] -= 1

                if (
                    self._doc_freqs[
                        term
                    ]
                    <= 0
                ):
                    del self._doc_freqs[
                        term
                    ]

        self._documents.pop(
            document_id,
            None,
        )

        self._term_freqs.pop(
            document_id,
            None,
        )

        self._doc_lengths.pop(
            document_id,
            None,
        )

        self._recalculate_average_length()

        logger.info(
            "BM25 document removed",
            extra={
                "document_id": (
                    document_id
                )
            },
        )

        return True

    """
    =====================================================
    Retrieval
    =====================================================
    """

    def search(
        self,
        *,
        tenant_id: str,
        query: str,
        limit: int = 10,
        project_id: (
            str | None
        ) = None,
    ) -> list[
        BM25SearchResult
    ]:
        """
        Execute BM25 retrieval query.
        """

        query_tokens = (
            self.tokenize(
                query
            )
        )

        if not query_tokens:
            return []

        results: list[
            BM25SearchResult
        ] = []

        for (
            document_id,
            document,
        ) in self._documents.items():
            if (
                document.tenant_id
                != tenant_id
            ):
                continue

            if (
                project_id
                and document.project_id
                != project_id
            ):
                continue

            score = (
                self._score(
                    document_id=(
                        document_id
                    ),
                    query_tokens=(
                        query_tokens
                    ),
                )
            )

            if score <= 0:
                continue

            results.append(
                BM25SearchResult(
                    document=document,
                    score=score,
                )
            )

        ranked = sorted(
            results,
            key=lambda item: (
                item.score
            ),
            reverse=True,
        )

        logger.info(
            "BM25 retrieval executed",
            extra={
                "query": query,
                "results": (
                    len(ranked)
                ),
            },
        )

        return ranked[
            :limit
        ]

    """
    =====================================================
    Scoring
    =====================================================
    """

    def _score(
        self,
        *,
        document_id: str,
        query_tokens: list[
            str
        ],
    ) -> float:
        """
        Compute BM25 score.
        """

        score = 0.0

        term_freqs = (
            self._term_freqs.get(
                document_id,
                Counter(),
            )
        )

        document_length = (
            self._doc_lengths.get(
                document_id,
                0,
            )
        )

        total_documents = len(
            self._documents
        )

        for term in (
            query_tokens
        ):
            if (
                term
                not in term_freqs
            ):
                continue

            term_frequency = (
                term_freqs[
                    term
                ]
            )

            document_frequency = (
                self._doc_freqs.get(
                    term,
                    0,
                )
            )

            inverse_document_frequency = math.log(
                (
                    (
                        total_documents
                        - document_frequency
                        + 0.5
                    )
                    / (
                        document_frequency
                        + 0.5
                    )
                )
                + 1
            )

            numerator = (
                term_frequency
                * (
                    self.K1
                    + 1
                )
            )

            denominator = (
                term_frequency
                + self.K1
                * (
                    1
                    - self.B
                    + self.B
                    * (
                        document_length
                        / max(
                            1.0,
                            self._average_doc_length,
                        )
                    )
                )
            )

            score += (
                inverse_document_frequency
                * (
                    numerator
                    / denominator
                )
            )

        return score

    """
    =====================================================
    Corpus Statistics
    =====================================================
    """

    def _recalculate_average_length(
        self,
    ) -> None:
        """
        Recompute average corpus length.
        """

        if not (
            self._doc_lengths
        ):
            self._average_doc_length = (
                0.0
            )

            return

        total = sum(
            self._doc_lengths.values()
        )

        self._average_doc_length = (
            total
            / len(
                self._doc_lengths
            )
        )

    """
    =====================================================
    Queries
    =====================================================
    """

    def document(
        self,
        document_id: str,
    ) -> (
        BM25Document
        | None
    ):
        """
        Retrieve indexed document.
        """

        return self._documents.get(
            document_id
        )

    def documents(
        self,
    ) -> list[
        BM25Document
    ]:
        """
        Retrieve indexed documents.
        """

        return list(
            self._documents.values()
        )

    def total_documents(
        self,
    ) -> int:
        """
        Retrieve indexed document count.
        """

        return len(
            self._documents
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_document(
        self,
        document: (
            BM25Document
        ),
    ) -> dict[str, Any]:
        """
        Serialize BM25 document.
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
            "tokens": (
                document.tokens
            ),
            "created_at": (
                document.created_at.isoformat()
            ),
            "metadata": (
                document.metadata
            ),
        }

    def serialize_result(
        self,
        result: (
            BM25SearchResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize BM25 result.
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

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build retrieval diagnostics.
        """

        return {
            "documents": (
                len(
                    self._documents
                )
            ),
            "terms": (
                len(
                    self._doc_freqs
                )
            ),
            "average_doc_length": (
                self._average_doc_length
            ),
            "k1": self.K1,
            "b": self.B,
        }


"""
=========================================================
Factory
=========================================================
"""


def create_bm25_retriever(
) -> BM25Retriever:
    """
    Build BM25 retriever.
    """

    return BM25Retriever()