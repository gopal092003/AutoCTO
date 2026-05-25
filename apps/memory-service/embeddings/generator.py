"""
=========================================================
Embedding Generator
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

import numpy as np
from sentence_transformers import (
    SentenceTransformer,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Embedding Model
=========================================================
"""


class EmbeddingModel(
    str,
    Enum,
):
    """
    Supported embedding models.
    """

    MINI_LM = (
        "sentence-transformers/"
        "all-MiniLM-L6-v2"
    )

    MPNET = (
        "sentence-transformers/"
        "all-mpnet-base-v2"
    )

    MULTILINGUAL = (
        "sentence-transformers/"
        "paraphrase-multilingual-MiniLM-L12-v2"
    )


"""
=========================================================
Embedding Result
=========================================================
"""


@dataclass(slots=True)
class EmbeddingResult:
    """
    Generated embedding response.
    """

    model: str

    dimensions: int

    embedding: list[
        float
    ]

    generated_at: datetime

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Batch Embedding Result
=========================================================
"""


@dataclass(slots=True)
class BatchEmbeddingResult:
    """
    Batch embedding generation result.
    """

    model: str

    count: int

    dimensions: int

    embeddings: list[
        list[float]
    ]

    generated_at: datetime


"""
=========================================================
Embedding Generator
=========================================================
"""


class EmbeddingGenerator:
    """
    SentenceTransformer embedding generator.
    """

    def __init__(
        self,
        *,
        model: EmbeddingModel = (
            EmbeddingModel.MINI_LM
        ),
    ) -> None:
        self._model_name = (
            model.value
        )

        self._model = (
            SentenceTransformer(
                self._model_name
            )
        )

        self._dimensions = (
            self._model.get_sentence_embedding_dimension()
        )

        self._lock = (
            asyncio.Lock()
        )

        logger.info(
            "Embedding generator initialized",
            extra={
                "model": (
                    self._model_name
                ),
                "dimensions": (
                    self._dimensions
                ),
            },
        )

    """
    =====================================================
    Generation
    =====================================================
    """

    async def generate(
        self,
        text: str,
        *,
        normalize: bool = True,
    ) -> EmbeddingResult:
        """
        Generate text embedding.
        """

        logger.debug(
            "Generating embedding",
            extra={
                "model": (
                    self._model_name
                ),
                "length": len(
                    text
                ),
            },
        )

        async with self._lock:
            vector = (
                self._model.encode(
                    text,
                    normalize_embeddings=(
                        normalize
                    ),
                )
            )

        embedding = (
            vector.tolist()
        )

        return EmbeddingResult(
            model=(
                self._model_name
            ),
            dimensions=(
                self._dimensions
            ),
            embedding=embedding,
            generated_at=(
                datetime.now(
                    UTC
                )
            ),
            metadata={
                "normalized": (
                    normalize
                ),
                "characters": len(
                    text
                ),
            },
        )

    async def generate_batch(
        self,
        texts: list[str],
        *,
        normalize: bool = True,
        batch_size: int = 32,
    ) -> (
        BatchEmbeddingResult
    ):
        """
        Generate embeddings in batch.
        """

        logger.info(
            "Generating batch embeddings",
            extra={
                "count": (
                    len(texts)
                ),
                "model": (
                    self._model_name
                ),
            },
        )

        async with self._lock:
            vectors = (
                self._model.encode(
                    texts,
                    batch_size=batch_size,
                    normalize_embeddings=(
                        normalize
                    ),
                )
            )

        embeddings = [
            vector.tolist()
            for vector in vectors
        ]

        return (
            BatchEmbeddingResult(
                model=(
                    self._model_name
                ),
                count=len(
                    embeddings
                ),
                dimensions=(
                    self._dimensions
                ),
                embeddings=(
                    embeddings
                ),
                generated_at=(
                    datetime.now(
                        UTC
                    )
                ),
            )
        )

    """
    =====================================================
    Similarity
    =====================================================
    """

    def cosine_similarity(
        self,
        embedding_a: list[
            float
        ],
        embedding_b: list[
            float
        ],
    ) -> float:
        """
        Compute cosine similarity.
        """

        vector_a = np.array(
            embedding_a
        )

        vector_b = np.array(
            embedding_b
        )

        denominator = (
            np.linalg.norm(
                vector_a
            )
            * np.linalg.norm(
                vector_b
            )
        )

        if denominator == 0:
            return 0.0

        similarity = (
            np.dot(
                vector_a,
                vector_b,
            )
            / denominator
        )

        return float(
            similarity
        )

    def pairwise_similarity(
        self,
        embeddings: list[
            list[float]
        ],
    ) -> list[
        list[float]
    ]:
        """
        Compute pairwise similarity matrix.
        """

        matrix: list[
            list[float]
        ] = []

        for embedding_a in (
            embeddings
        ):
            row = []

            for embedding_b in (
                embeddings
            ):
                row.append(
                    self.cosine_similarity(
                        embedding_a,
                        embedding_b,
                    )
                )

            matrix.append(
                row
            )

        return matrix

    """
    =====================================================
    Compression
    =====================================================
    """

    def compress(
        self,
        embedding: list[
            float
        ],
        *,
        precision: int = 6,
    ) -> list[
        float
    ]:
        """
        Compress embedding precision.
        """

        return [
            round(
                value,
                precision,
            )
            for value in embedding
        ]

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate(
        self,
        embedding: list[
            float
        ],
    ) -> bool:
        """
        Validate embedding dimensions.
        """

        return (
            len(
                embedding
            )
            == self._dimensions
        )

    """
    =====================================================
    Utilities
    =====================================================
    """

    def dimensions(
        self,
    ) -> int:
        """
        Retrieve embedding dimensions.
        """

        return (
            self._dimensions
        )

    def model_name(
        self,
    ) -> str:
        """
        Retrieve active model name.
        """

        return (
            self._model_name
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: (
            EmbeddingResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize embedding result.
        """

        return {
            "model": (
                result.model
            ),
            "dimensions": (
                result.dimensions
            ),
            "embedding": (
                result.embedding
            ),
            "generated_at": (
                result.generated_at.isoformat()
            ),
            "metadata": (
                result.metadata
            ),
        }

    def serialize_batch(
        self,
        result: (
            BatchEmbeddingResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize batch embedding result.
        """

        return {
            "model": (
                result.model
            ),
            "count": (
                result.count
            ),
            "dimensions": (
                result.dimensions
            ),
            "embeddings": (
                result.embeddings
            ),
            "generated_at": (
                result.generated_at.isoformat()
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
        Build embedding diagnostics.
        """

        return {
            "model": (
                self._model_name
            ),
            "dimensions": (
                self._dimensions
            ),
            "framework": (
                "sentence-transformers"
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_embedding_generator(
    *,
    model: EmbeddingModel = (
        EmbeddingModel.MINI_LM
    ),
) -> (
    EmbeddingGenerator
):
    """
    Build embedding generator.
    """

    return (
        EmbeddingGenerator(
            model=model
        )
    )