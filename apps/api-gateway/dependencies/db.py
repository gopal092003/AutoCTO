"""
=========================================================
Database Dependencies
=========================================================
"""

from __future__ import annotations

from functools import lru_cache

from supabase import AsyncClient
from supabase import create_async_client

from autocto_api_gateway.config import (
    Settings,
)
from autocto_api_gateway.src.infrastructure.cache.redis_adapter import (
    RedisAdapter,
)
from autocto_api_gateway.src.infrastructure.messaging.kafka_publisher import (
    KafkaPublisher,
)
from autocto_api_gateway.src.infrastructure.persistence.supabase_agent_repo import (
    SupabaseAgentRepository,
)
from autocto_api_gateway.src.infrastructure.persistence.supabase_project_repo import (
    SupabaseProjectRepository,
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
Supabase
=========================================================
"""


_supabase_client: (
    AsyncClient | None
) = None


async def get_supabase_client(
) -> AsyncClient:
    """
    Resolve shared Supabase client.
    """

    global _supabase_client

    if _supabase_client:
        return _supabase_client

    settings = (
        get_settings()
    )

    _supabase_client = (
        await create_async_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_KEY,
        )
    )

    return _supabase_client


async def close_supabase_client(
) -> None:
    """
    Dispose Supabase client.
    """

    global _supabase_client

    if not _supabase_client:
        return

    try:
        await _supabase_client.auth.sign_out()

    finally:
        _supabase_client = None


"""
=========================================================
Repositories
=========================================================
"""


async def get_project_repository(
) -> SupabaseProjectRepository:
    """
    Resolve project repository.
    """

    client = (
        await get_supabase_client()
    )

    return (
        SupabaseProjectRepository(
            client
        )
    )


async def get_agent_repository(
) -> SupabaseAgentRepository:
    """
    Resolve agent repository.
    """

    client = (
        await get_supabase_client()
    )

    return (
        SupabaseAgentRepository(
            client
        )
    )


"""
=========================================================
Redis
=========================================================
"""


_redis_adapter: (
    RedisAdapter | None
) = None


async def get_redis_adapter(
) -> RedisAdapter:
    """
    Resolve shared Redis adapter.
    """

    global _redis_adapter

    if _redis_adapter:
        return _redis_adapter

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

    _redis_adapter = adapter

    return adapter


async def close_redis_adapter(
) -> None:
    """
    Dispose Redis adapter.
    """

    global _redis_adapter

    if not _redis_adapter:
        return

    try:
        await _redis_adapter.disconnect()

    finally:
        _redis_adapter = None


"""
=========================================================
Kafka
=========================================================
"""


_kafka_publisher: (
    KafkaPublisher | None
) = None


async def get_kafka_publisher(
) -> KafkaPublisher:
    """
    Resolve shared Kafka publisher.
    """

    global _kafka_publisher

    if _kafka_publisher:
        return _kafka_publisher

    settings = (
        get_settings()
    )

    publisher = KafkaPublisher(
        bootstrap_servers=(
            settings.KAFKA_BOOTSTRAP_SERVERS
        ),
        client_id=(
            settings.KAFKA_CLIENT_ID
        ),
    )

    await publisher.start()

    _kafka_publisher = (
        publisher
    )

    return _kafka_publisher


async def close_kafka_publisher(
) -> None:
    """
    Dispose Kafka publisher.
    """

    global _kafka_publisher

    if not _kafka_publisher:
        return

    try:
        await _kafka_publisher.stop()

    finally:
        _kafka_publisher = None


"""
=========================================================
Application Lifecycle
=========================================================
"""


async def initialize_dependencies(
) -> None:
    """
    Warm shared infrastructure dependencies.
    """

    await get_supabase_client()

    await get_redis_adapter()

    await get_kafka_publisher()


async def shutdown_dependencies(
) -> None:
    """
    Gracefully shutdown infrastructure dependencies.
    """

    await close_kafka_publisher()

    await close_redis_adapter()

    await close_supabase_client()