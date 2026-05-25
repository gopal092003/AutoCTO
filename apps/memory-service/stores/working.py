"""
=========================================================
Working Memory Store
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

import redis.asyncio as redis


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Working Memory Scope
=========================================================
"""


class WorkingMemoryScope(
    str,
    Enum,
):
    """
    Runtime working memory scope.
    """

    EXECUTION = "EXECUTION"

    AGENT = "AGENT"

    SESSION = "SESSION"

    REQUEST = "REQUEST"


"""
=========================================================
Working Memory Entry
=========================================================
"""


@dataclass(slots=True)
class WorkingMemoryEntry:
    """
    In-memory runtime state entry.
    """

    key: str

    scope: (
        WorkingMemoryScope
    )

    value: Any

    created_at: datetime

    updated_at: datetime

    ttl_seconds: int

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Working Memory Result
=========================================================
"""


@dataclass(slots=True)
class WorkingMemoryResult:
    """
    Working memory operation result.
    """

    success: bool

    key: str

    updated_at: datetime

    error: (
        str | None
    ) = None


"""
=========================================================
Working Memory Store
=========================================================
"""


class WorkingMemoryStore:
    """
    Redis-backed runtime working memory.
    """

    PREFIX = (
        "autocto:working"
    )

    DEFAULT_TTL = 3600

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
    Key Utilities
    =====================================================
    """

    def build_key(
        self,
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
        key: str,
    ) -> str:
        """
        Build redis working memory key.
        """

        return (
            f"{self.PREFIX}:"
            f"{scope.value.lower()}:"
            f"{identifier}:"
            f"{key}"
        )

    """
    =====================================================
    Persistence
    =====================================================
    """

    async def set(
        self,
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
        key: str,
        value: Any,
        ttl_seconds: int = (
            DEFAULT_TTL
        ),
        metadata: (
            dict[str, Any]
            | None
        ) = None,
    ) -> (
        WorkingMemoryResult
    ):
        """
        Persist working memory entry.
        """

        now = datetime.now(
            UTC
        )

        redis_key = (
            self.build_key(
                scope=scope,
                identifier=(
                    identifier
                ),
                key=key,
            )
        )

        entry = (
            WorkingMemoryEntry(
                key=redis_key,
                scope=scope,
                value=value,
                created_at=now,
                updated_at=now,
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
            await self._client.set(
                redis_key,
                self.serialize(
                    entry
                ),
                ex=ttl_seconds,
            )

            logger.debug(
                "Working memory stored",
                extra={
                    "key": (
                        redis_key
                    ),
                    "scope": (
                        scope.value
                    ),
                },
            )

            return (
                WorkingMemoryResult(
                    success=True,
                    key=redis_key,
                    updated_at=(
                        now
                    ),
                )
            )

        except Exception as error:
            logger.exception(
                "Working memory set failed",
                exc_info=error,
                extra={
                    "key": (
                        redis_key
                    )
                },
            )

            return (
                WorkingMemoryResult(
                    success=False,
                    key=redis_key,
                    updated_at=(
                        now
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
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
        key: str,
    ) -> (
        WorkingMemoryEntry
        | None
    ):
        """
        Retrieve working memory entry.
        """

        redis_key = (
            self.build_key(
                scope=scope,
                identifier=(
                    identifier
                ),
                key=key,
            )
        )

        payload = (
            await self._client.get(
                redis_key
            )
        )

        if not payload:
            return None

        return self.deserialize(
            payload
        )

    async def exists(
        self,
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
        key: str,
    ) -> bool:
        """
        Check working memory existence.
        """

        redis_key = (
            self.build_key(
                scope=scope,
                identifier=(
                    identifier
                ),
                key=key,
            )
        )

        result = (
            await self._client.exists(
                redis_key
            )
        )

        return bool(
            result
        )

    async def keys(
        self,
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
    ) -> list[
        str
    ]:
        """
        Retrieve scoped working memory keys.
        """

        pattern = (
            f"{self.PREFIX}:"
            f"{scope.value.lower()}:"
            f"{identifier}:*"
        )

        keys = (
            await self._client.keys(
                pattern
            )
        )

        return [
            (
                key.decode()
                if isinstance(
                    key,
                    bytes,
                )
                else str(
                    key
                )
            )
            for key in keys
        ]

    """
    =====================================================
    Mutation
    =====================================================
    """

    async def delete(
        self,
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
        key: str,
    ) -> bool:
        """
        Delete working memory entry.
        """

        redis_key = (
            self.build_key(
                scope=scope,
                identifier=(
                    identifier
                ),
                key=key,
            )
        )

        deleted = (
            await self._client.delete(
                redis_key
            )
        )

        if deleted:
            logger.debug(
                "Working memory deleted",
                extra={
                    "key": (
                        redis_key
                    )
                },
            )

        return bool(
            deleted
        )

    async def clear_scope(
        self,
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
    ) -> int:
        """
        Clear all scoped memory.
        """

        pattern = (
            f"{self.PREFIX}:"
            f"{scope.value.lower()}:"
            f"{identifier}:*"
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
            "Working memory scope cleared",
            extra={
                "scope": (
                    scope.value
                ),
                "identifier": (
                    identifier
                ),
                "deleted": (
                    deleted
                ),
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

    async def expire(
        self,
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
        key: str,
        ttl_seconds: int,
    ) -> bool:
        """
        Update working memory expiration.
        """

        redis_key = (
            self.build_key(
                scope=scope,
                identifier=(
                    identifier
                ),
                key=key,
            )
        )

        result = (
            await self._client.expire(
                redis_key,
                ttl_seconds,
            )
        )

        return bool(
            result
        )

    async def ttl(
        self,
        *,
        scope: (
            WorkingMemoryScope
        ),
        identifier: str,
        key: str,
    ) -> int:
        """
        Retrieve remaining ttl.
        """

        redis_key = (
            self.build_key(
                scope=scope,
                identifier=(
                    identifier
                ),
                key=key,
            )
        )

        return int(
            await self._client.ttl(
                redis_key
            )
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize(
        self,
        entry: (
            WorkingMemoryEntry
        ),
    ) -> str:
        """
        Serialize working memory entry.
        """

        payload = {
            "key": (
                entry.key
            ),
            "scope": (
                entry.scope.value
            ),
            "value": (
                entry.value
            ),
            "created_at": (
                entry.created_at.isoformat()
            ),
            "updated_at": (
                entry.updated_at.isoformat()
            ),
            "ttl_seconds": (
                entry.ttl_seconds
            ),
            "metadata": (
                entry.metadata
            ),
        }

        import json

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
        WorkingMemoryEntry
    ):
        """
        Deserialize working memory entry.
        """

        import json

        if isinstance(
            payload,
            bytes,
        ):
            payload = (
                payload.decode()
            )

        document = json.loads(
            payload
        )

        return (
            WorkingMemoryEntry(
                key=(
                    document[
                        "key"
                    ]
                ),
                scope=(
                    WorkingMemoryScope(
                        document[
                            "scope"
                        ]
                    )
                ),
                value=(
                    document[
                        "value"
                    ]
                ),
                created_at=(
                    datetime.fromisoformat(
                        document[
                            "created_at"
                        ]
                    )
                ),
                updated_at=(
                    datetime.fromisoformat(
                        document[
                            "updated_at"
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
        Build runtime diagnostics.
        """

        total_keys = 0

        for scope in (
            WorkingMemoryScope
        ):
            pattern = (
                f"{self.PREFIX}:"
                f"{scope.value.lower()}:*"
            )

            keys = (
                await self._client.keys(
                    pattern
                )
            )

            total_keys += len(
                keys
            )

        return {
            "prefix": (
                self.PREFIX
            ),
            "default_ttl": (
                self.DEFAULT_TTL
            ),
            "memory_keys": (
                total_keys
            ),
            "scopes": [
                scope.value
                for scope in (
                    WorkingMemoryScope
                )
            ],
        }


"""
=========================================================
Factory
=========================================================
"""


def create_working_store(
    *,
    client: redis.Redis,
) -> (
    WorkingMemoryStore
):
    """
    Build working memory store.
    """

    return (
        WorkingMemoryStore(
            client=client
        )
    )