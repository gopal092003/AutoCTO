"""
=========================================================
Embedding Cache
=========================================================
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

import redis.asyncio as redis


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Embedding Cache Entry
=========================================================
"""


@dataclass(slots=True)
class EmbeddingCacheEntry:
    """
    Cached embedding payload.
    """

    cache_key: str

    text_hash: str

    model: str

    embedding: list[
        float
    ]

    dimensions: int

    created_at: datetime

    ttl_seconds: int

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Cache Result
=========================================================
"""


@dataclass(slots=True)
class CacheResult:
    """
    Cache persistence result.
    """

    success: bool

    cache_key: str

    created_at: datetime

    error: (
        str | None
    ) = None


"""
=========================================================
Embedding Cache
=========================================================
"""


class EmbeddingCache:
    """
    Redis-backed embedding cache.
    """

    PREFIX = (
        "autocto:embeddings"
    )

    DEFAULT_TTL = (
        60 * 60 * 24
    )

    def __init__(
        self,
        *,
        client: redis.Redis,
    ) -> None:
        self._client = client

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Hashing
    =====================================================
    """

    def text_hash(
        self,
        text: str,
    ) -> str:
        """
        Build deterministic text hash.
        """

        return hashlib.sha256(
            text.encode(
                "utf-8"
            )
        ).hexdigest()

    def cache_key(
        self,
        *,
        model: str,
        text: str,
    ) -> str:
        """
        Build embedding cache key.
        """

        text_hash = (
            self.text_hash(
                text
            )
        )

        model_hash = hashlib.md5(
            model.encode(
                "utf-8"
            )
        ).hexdigest()

        return (
            f"{self.PREFIX}:"
            f"{model_hash}:"
            f"{text_hash}"
        )

    """
    =====================================================
    Cache Writes
    =====================================================
    """

    async def set(
        self,
        *,
        model: str,
        text: str,
        embedding: list[
            float
        ],
        dimensions: int,
        ttl_seconds: int = (
            DEFAULT_TTL
        ),
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> CacheResult:
        """
        Persist embedding cache entry.
        """

        created_at = (
            datetime.now(
                UTC
            )
        )

        cache_key = (
            self.cache_key(
                model=model,
                text=text,
            )
        )

        entry = (
            EmbeddingCacheEntry(
                cache_key=(
                    cache_key
                ),
                text_hash=(
                    self.text_hash(
                        text
                    )
                ),
                model=model,
                embedding=(
                    embedding
                ),
                dimensions=(
                    dimensions
                ),
                created_at=(
                    created_at
                ),
                ttl_seconds=(
                    ttl_seconds
                ),
                metadata=(
                    metadata
                    or {}
                ),
            )
        )

        try:
            async with self._lock:
                await self._client.set(
                    cache_key,
                    self.serialize(
                        entry
                    ),
                    ex=ttl_seconds,
                )

            logger.debug(
                "Embedding cached",
                extra={
                    "cache_key": (
                        cache_key
                    ),
                    "model": model,
                },
            )

            return CacheResult(
                success=True,
                cache_key=(
                    cache_key
                ),
                created_at=(
                    created_at
                ),
            )

        except Exception as error:
            logger.exception(
                "Embedding cache set failed",
                exc_info=error,
            )

            return CacheResult(
                success=False,
                cache_key=(
                    cache_key
                ),
                created_at=(
                    created_at
                ),
                error=str(
                    error
                ),
            )

    """
    =====================================================
    Cache Reads
    =====================================================
    """

    async def get(
        self,
        *,
        model: str,
        text: str,
    ) -> (
        EmbeddingCacheEntry
        | None
    ):
        """
        Retrieve cached embedding.
        """

        cache_key = (
            self.cache_key(
                model=model,
                text=text,
            )
        )

        payload = (
            await self._client.get(
                cache_key
            )
        )

        if not payload:
            return None

        logger.debug(
            "Embedding cache hit",
            extra={
                "cache_key": (
                    cache_key
                )
            },
        )

        return self.deserialize(
            payload
        )

    async def exists(
        self,
        *,
        model: str,
        text: str,
    ) -> bool:
        """
        Check cache existence.
        """

        cache_key = (
            self.cache_key(
                model=model,
                text=text,
            )
        )

        result = (
            await self._client.exists(
                cache_key
            )
        )

        return bool(
            result
        )

    """
    =====================================================
    Cache Mutation
    =====================================================
    """

    async def delete(
        self,
        *,
        model: str,
        text: str,
    ) -> bool:
        """
        Delete cached embedding.
        """

        cache_key = (
            self.cache_key(
                model=model,
                text=text,
            )
        )

        deleted = (
            await self._client.delete(
                cache_key
            )
        )

        if deleted:
            logger.info(
                "Embedding cache deleted",
                extra={
                    "cache_key": (
                        cache_key
                    )
                },
            )

        return bool(
            deleted
        )

    async def clear(
        self,
    ) -> int:
        """
        Clear all cached embeddings.
        """

        pattern = (
            f"{self.PREFIX}:*"
        )

        keys = (
            await self._client.keys(
                pattern
            )
        )

        if not keys:
            return 0

        deleted = (
            await self._client.delete(
                *keys
            )
        )

        logger.warning(
            "Embedding cache cleared",
            extra={
                "deleted": (
                    deleted
                )
            },
        )

        return int(
            deleted
        )

    """
    =====================================================
    TTL Management
    =====================================================
    """

    async def ttl(
        self,
        *,
        model: str,
        text: str,
    ) -> int:
        """
        Retrieve remaining ttl.
        """

        cache_key = (
            self.cache_key(
                model=model,
                text=text,
            )
        )

        return int(
            await self._client.ttl(
                cache_key
            )
        )

    async def expire(
        self,
        *,
        model: str,
        text: str,
        ttl_seconds: int,
    ) -> bool:
        """
        Update cache expiration.
        """

        cache_key = (
            self.cache_key(
                model=model,
                text=text,
            )
        )

        result = (
            await self._client.expire(
                cache_key,
                ttl_seconds,
            )
        )

        return bool(
            result
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
        entry: (
            EmbeddingCacheEntry
        ),
    ) -> str:
        """
        Serialize cache entry.
        """

        payload = {
            "cache_key": (
                entry.cache_key
            ),
            "text_hash": (
                entry.text_hash
            ),
            "model": (
                entry.model
            ),
            "embedding": (
                entry.embedding
            ),
            "dimensions": (
                entry.dimensions
            ),
            "created_at": (
                entry.created_at.isoformat()
            ),
            "ttl_seconds": (
                entry.ttl_seconds
            ),
            "metadata": (
                entry.metadata
            ),
        }

        return json.dumps(
            payload
        )

    def deserialize(
        self,
        payload: (
            bytes
            | str
        ),
    ) -> (
        EmbeddingCacheEntry
    ):
        """
        Deserialize cache entry.
        """

        if isinstance(
            payload,
            bytes,
        ):
            payload = (
                payload.decode(
                    "utf-8"
                )
            )

        document = json.loads(
            payload
        )

        return (
            EmbeddingCacheEntry(
                cache_key=(
                    document[
                        "cache_key"
                    ]
                ),
                text_hash=(
                    document[
                        "text_hash"
                    ]
                ),
                model=(
                    document[
                        "model"
                    ]
                ),
                embedding=list(
                    document[
                        "embedding"
                    ]
                ),
                dimensions=(
                    document[
                        "dimensions"
                    ]
                ),
                created_at=(
                    datetime.fromisoformat(
                        document[
                            "created_at"
                        ]
                    )
                ),
                ttl_seconds=(
                    document[
                        "ttl_seconds"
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

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build cache diagnostics.
        """

        pattern = (
            f"{self.PREFIX}:*"
        )

        keys = (
            await self._client.keys(
                pattern
            )
        )

        return {
            "prefix": (
                self.PREFIX
            ),
            "default_ttl": (
                self.DEFAULT_TTL
            ),
            "cached_embeddings": (
                len(
                    keys
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_embedding_cache(
    *,
    client: redis.Redis,
) -> (
    EmbeddingCache
):
    """
    Build embedding cache.
    """

    return (
        EmbeddingCache(
            client=client
        )
    )