"""
=========================================================
Cache Dependencies
=========================================================
"""

from __future__ import annotations

from functools import lru_cache

from autocto_api_gateway.config import (
    Settings,
)
from autocto_api_gateway.src.infrastructure.cache.redis_adapter import (
    RedisAdapter,
)


"""
=========================================================
Settings
=========================================================
"""


@lru_cache
def get_settings() -> Settings:
    """
    Cached application settings.
    """

    return Settings()


"""
=========================================================
Redis Adapter
=========================================================
"""


_cache_adapter: (
    RedisAdapter | None
) = None


async def get_cache(
) -> RedisAdapter:
    """
    Resolve shared Redis cache adapter.
    """

    global _cache_adapter

    if _cache_adapter:
        return _cache_adapter

    settings = (
        get_settings()
    )

    adapter = RedisAdapter(
        url=settings.REDIS_URL,
        namespace=(
            settings.REDIS_NAMESPACE
        ),
    )

    await adapter.connect()

    _cache_adapter = adapter

    return adapter


async def initialize_cache(
) -> RedisAdapter:
    """
    Initialize cache infrastructure.
    """

    return await get_cache()


async def shutdown_cache(
) -> None:
    """
    Shutdown cache infrastructure.
    """

    global _cache_adapter

    if not _cache_adapter:
        return

    try:
        await _cache_adapter.disconnect()

    finally:
        _cache_adapter = None


"""
=========================================================
Feature Flags
=========================================================
"""


async def get_feature_flag(
    key: str,
    *,
    default: bool = False,
) -> bool:
    """
    Retrieve feature flag state.
    """

    cache = await get_cache()

    payload = await cache.get(
        f"feature_flag:{key}"
    )

    if not payload:
        return default

    return bool(
        payload.get(
            "enabled",
            default,
        )
    )


async def set_feature_flag(
    key: str,
    enabled: bool,
    *,
    metadata: (
        dict[str, str]
        | None
    ) = None,
) -> bool:
    """
    Persist feature flag state.
    """

    cache = await get_cache()

    return await cache.set(
        f"feature_flag:{key}",
        {
            "key": key,
            "enabled": enabled,
            "metadata": (
                metadata or {}
            ),
        },
    )


"""
=========================================================
Rate Limit Cache
=========================================================
"""


async def increment_rate_limit(
    key: str,
    *,
    ttl: int,
) -> int:
    """
    Increment rate limit counter.
    """

    cache = await get_cache()

    count = (
        await cache.increment(
            key,
            1,
        )
    )

    if count == 1:
        await cache.expire(
            key,
            ttl,
        )

    return count


async def reset_rate_limit(
    key: str,
) -> bool:
    """
    Reset rate limit counter.
    """

    cache = await get_cache()

    return await cache.delete(
        key
    )


"""
=========================================================
Distributed Locks
=========================================================
"""


async def acquire_lock(
    key: str,
    *,
    ttl: int = 30,
) -> bool:
    """
    Acquire distributed lock.
    """

    cache = await get_cache()

    lock_key = (
        f"lock:{key}"
    )

    exists = await cache.exists(
        lock_key
    )

    if exists:
        return False

    created = await cache.set(
        lock_key,
        {
            "locked": True,
        },
        ttl=ttl,
    )

    return bool(created)


async def release_lock(
    key: str,
) -> bool:
    """
    Release distributed lock.
    """

    cache = await get_cache()

    return await cache.delete(
        f"lock:{key}"
    )


"""
=========================================================
Tenant Cache Helpers
=========================================================
"""


async def cache_tenant_value(
    tenant_id: str,
    key: str,
    value: object,
    *,
    ttl: int | None = None,
) -> bool:
    """
    Store tenant-scoped cache value.
    """

    cache = await get_cache()

    return await cache.set(
        f"tenant:{tenant_id}:{key}",
        value,
        ttl=ttl,
    )


async def get_tenant_value(
    tenant_id: str,
    key: str,
) -> object | None:
    """
    Retrieve tenant-scoped cache value.
    """

    cache = await get_cache()

    return await cache.get(
        f"tenant:{tenant_id}:{key}"
    )


async def delete_tenant_value(
    tenant_id: str,
    key: str,
) -> bool:
    """
    Delete tenant-scoped cache value.
    """

    cache = await get_cache()

    return await cache.delete(
        f"tenant:{tenant_id}:{key}"
    )