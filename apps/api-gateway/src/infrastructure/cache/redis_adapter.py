"""
=========================================================
Redis Cache Adapter
=========================================================
"""

from __future__ import annotations

import json
import logging
from collections.abc import AsyncIterator
from typing import Any

from redis.asyncio import Redis
from redis.asyncio.client import Pipeline


logger = logging.getLogger(
    __name__
)


class RedisAdapter:
    """
    =====================================================
    Async Redis Cache Adapter
    =====================================================
    """

    def __init__(
        self,
        *,
        url: str,
        namespace: str = (
            "autocto"
        ),
        decode_responses: bool = True,
        socket_timeout: int = 5,
        socket_connect_timeout: int = 5,
        health_check_interval: int = 30,
    ) -> None:
        self._url = url

        self._namespace = (
            namespace
        )

        self._decode_responses = (
            decode_responses
        )

        self._socket_timeout = (
            socket_timeout
        )

        self._socket_connect_timeout = (
            socket_connect_timeout
        )

        self._health_check_interval = (
            health_check_interval
        )

        self._redis: (
            Redis | None
        ) = None

    """
    =====================================================
    Lifecycle
    =====================================================
    """

    async def connect(
        self,
    ) -> None:
        """
        Initialize Redis connection.
        """

        if self._redis:
            return

        self._redis = Redis.from_url(
            self._url,
            decode_responses=(
                self._decode_responses
            ),
            socket_timeout=(
                self._socket_timeout
            ),
            socket_connect_timeout=(
                self._socket_connect_timeout
            ),
            health_check_interval=(
                self._health_check_interval
            ),
        )

        await self._redis.ping()

        logger.info(
            "Redis connection established"
        )

    async def disconnect(
        self,
    ) -> None:
        """
        Close Redis connection.
        """

        if not self._redis:
            return

        await self._redis.close()

        self._redis = None

        logger.info(
            "Redis connection closed"
        )

    """
    =====================================================
    Basic Operations
    =====================================================
    """

    async def get(
        self,
        key: str,
    ) -> Any | None:
        """
        Retrieve cache value.
        """

        redis = (
            self._ensure_client()
        )

        value = await redis.get(
            self._key(key)
        )

        if value is None:
            return None

        return self._deserialize(
            value
        )

    async def set(
        self,
        key: str,
        value: Any,
        *,
        ttl: int | None = None,
    ) -> bool:
        """
        Store cache value.
        """

        redis = (
            self._ensure_client()
        )

        serialized = (
            self._serialize(value)
        )

        result = await redis.set(
            self._key(key),
            serialized,
            ex=ttl,
        )

        return bool(result)

    async def delete(
        self,
        key: str,
    ) -> bool:
        """
        Delete cache key.
        """

        redis = (
            self._ensure_client()
        )

        deleted = await redis.delete(
            self._key(key)
        )

        return deleted > 0

    async def exists(
        self,
        key: str,
    ) -> bool:
        """
        Check key existence.
        """

        redis = (
            self._ensure_client()
        )

        count = await redis.exists(
            self._key(key)
        )

        return count > 0

    async def expire(
        self,
        key: str,
        ttl: int,
    ) -> bool:
        """
        Set key expiration.
        """

        redis = (
            self._ensure_client()
        )

        return bool(
            await redis.expire(
                self._key(key),
                ttl,
            )
        )

    async def ttl(
        self,
        key: str,
    ) -> int:
        """
        Retrieve remaining TTL.
        """

        redis = (
            self._ensure_client()
        )

        return int(
            await redis.ttl(
                self._key(key)
            )
        )

    """
    =====================================================
    Increment / Decrement
    =====================================================
    """

    async def increment(
        self,
        key: str,
        amount: int = 1,
    ) -> int:
        """
        Increment numeric value.
        """

        redis = (
            self._ensure_client()
        )

        return int(
            await redis.incrby(
                self._key(key),
                amount,
            )
        )

    async def decrement(
        self,
        key: str,
        amount: int = 1,
    ) -> int:
        """
        Decrement numeric value.
        """

        redis = (
            self._ensure_client()
        )

        return int(
            await redis.decrby(
                self._key(key),
                amount,
            )
        )

    """
    =====================================================
    Hash Operations
    =====================================================
    """

    async def hget(
        self,
        key: str,
        field: str,
    ) -> Any | None:
        """
        Retrieve hash field.
        """

        redis = (
            self._ensure_client()
        )

        value = await redis.hget(
            self._key(key),
            field,
        )

        if value is None:
            return None

        return self._deserialize(
            value
        )

    async def hset(
        self,
        key: str,
        field: str,
        value: Any,
    ) -> int:
        """
        Set hash field.
        """

        redis = (
            self._ensure_client()
        )

        serialized = (
            self._serialize(value)
        )

        return int(
            await redis.hset(
                self._key(key),
                field,
                serialized,
            )
        )

    async def hgetall(
        self,
        key: str,
    ) -> dict[str, Any]:
        """
        Retrieve all hash fields.
        """

        redis = (
            self._ensure_client()
        )

        values = await redis.hgetall(
            self._key(key)
        )

        return {
            field: self._deserialize(
                value
            )
            for (
                field,
                value,
            ) in values.items()
        }

    async def hdel(
        self,
        key: str,
        *fields: str,
    ) -> int:
        """
        Delete hash fields.
        """

        redis = (
            self._ensure_client()
        )

        return int(
            await redis.hdel(
                self._key(key),
                *fields,
            )
        )

    """
    =====================================================
    List Operations
    =====================================================
    """

    async def lpush(
        self,
        key: str,
        *values: Any,
    ) -> int:
        """
        Push values to list head.
        """

        redis = (
            self._ensure_client()
        )

        serialized = [
            self._serialize(value)
            for value in values
        ]

        return int(
            await redis.lpush(
                self._key(key),
                *serialized,
            )
        )

    async def rpush(
        self,
        key: str,
        *values: Any,
    ) -> int:
        """
        Push values to list tail.
        """

        redis = (
            self._ensure_client()
        )

        serialized = [
            self._serialize(value)
            for value in values
        ]

        return int(
            await redis.rpush(
                self._key(key),
                *serialized,
            )
        )

    async def lrange(
        self,
        key: str,
        start: int = 0,
        stop: int = -1,
    ) -> list[Any]:
        """
        Retrieve list range.
        """

        redis = (
            self._ensure_client()
        )

        values = await redis.lrange(
            self._key(key),
            start,
            stop,
        )

        return [
            self._deserialize(
                value
            )
            for value in values
        ]

    async def lpop(
        self,
        key: str,
    ) -> Any | None:
        """
        Pop value from list head.
        """

        redis = (
            self._ensure_client()
        )

        value = await redis.lpop(
            self._key(key)
        )

        if value is None:
            return None

        return self._deserialize(
            value
        )

    """
    =====================================================
    Set Operations
    =====================================================
    """

    async def sadd(
        self,
        key: str,
        *values: Any,
    ) -> int:
        """
        Add values to set.
        """

        redis = (
            self._ensure_client()
        )

        serialized = [
            self._serialize(value)
            for value in values
        ]

        return int(
            await redis.sadd(
                self._key(key),
                *serialized,
            )
        )

    async def smembers(
        self,
        key: str,
    ) -> set[Any]:
        """
        Retrieve set members.
        """

        redis = (
            self._ensure_client()
        )

        values = await redis.smembers(
            self._key(key)
        )

        return {
            self._deserialize(
                value
            )
            for value in values
        }

    async def srem(
        self,
        key: str,
        *values: Any,
    ) -> int:
        """
        Remove set values.
        """

        redis = (
            self._ensure_client()
        )

        serialized = [
            self._serialize(value)
            for value in values
        ]

        return int(
            await redis.srem(
                self._key(key),
                *serialized,
            )
        )

    """
    =====================================================
    Pattern Operations
    =====================================================
    """

    async def keys(
        self,
        pattern: str = "*",
    ) -> list[str]:
        """
        Retrieve matching keys.
        """

        redis = (
            self._ensure_client()
        )

        namespaced = self._key(
            pattern
        )

        keys = await redis.keys(
            namespaced
        )

        prefix = (
            f"{self._namespace}:"
        )

        return [
            key.removeprefix(
                prefix
            )
            for key in keys
        ]

    async def scan(
        self,
        pattern: str = "*",
        count: int = 100,
    ) -> AsyncIterator[
        list[str]
    ]:
        """
        Iterate matching keys.
        """

        redis = (
            self._ensure_client()
        )

        cursor = 0

        namespaced = self._key(
            pattern
        )

        prefix = (
            f"{self._namespace}:"
        )

        while True:
            cursor, keys = (
                await redis.scan(
                    cursor=cursor,
                    match=namespaced,
                    count=count,
                )
            )

            yield [
                key.removeprefix(
                    prefix
                )
                for key in keys
            ]

            if cursor == 0:
                break

    """
    =====================================================
    Pipelines
    =====================================================
    """

    async def pipeline(
        self,
    ) -> Pipeline:
        """
        Create Redis pipeline.
        """

        redis = (
            self._ensure_client()
        )

        return redis.pipeline()

    """
    =====================================================
    Health
    =====================================================
    """

    async def healthcheck(
        self,
    ) -> dict[str, Any]:
        """
        Redis healthcheck.
        """

        healthy = False

        latency_ms = None

        try:
            redis = (
                self._ensure_client()
            )

            import time

            started = (
                time.perf_counter()
            )

            await redis.ping()

            latency_ms = round(
                (
                    time.perf_counter()
                    - started
                )
                * 1000,
                2,
            )

            healthy = True

        except Exception as error:
            logger.exception(
                "Redis healthcheck failed",
                exc_info=error,
            )

        return {
            "healthy": healthy,
            "namespace": (
                self._namespace
            ),
            "latency_ms": (
                latency_ms
            ),
        }

    """
    =====================================================
    Serialization
    =====================================================
    """

    def _serialize(
        self,
        value: Any,
    ) -> str:
        """
        Serialize cache payload.
        """

        return json.dumps(
            value,
            default=str,
            separators=(
                ",",
                ":",
            ),
        )

    def _deserialize(
        self,
        value: str,
    ) -> Any:
        """
        Deserialize cache payload.
        """

        try:
            return json.loads(
                value
            )

        except json.JSONDecodeError:
            return value

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _key(
        self,
        key: str,
    ) -> str:
        """
        Namespace cache key.
        """

        return (
            f"{self._namespace}:{key}"
        )

    def _ensure_client(
        self,
    ) -> Redis:
        """
        Ensure Redis initialized.
        """

        if not self._redis:
            raise RuntimeError(
                "Redis client is not connected"
            )

        return self._redis

    async def flush_namespace(
        self,
    ) -> int:
        """
        Delete all namespace keys.
        """

        redis = (
            self._ensure_client()
        )

        deleted = 0

        async for keys in self.scan():
            if not keys:
                continue

            namespaced_keys = [
                self._key(key)
                for key in keys
            ]

            deleted += int(
                await redis.delete(
                    *namespaced_keys
                )
            )

        return deleted

    async def __aenter__(
        self,
    ) -> "RedisAdapter":
        await self.connect()

        return self

    async def __aexit__(
        self,
        exc_type: Any,
        exc: Any,
        traceback: Any,
    ) -> None:
        await self.disconnect()