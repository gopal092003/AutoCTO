"""
=========================================================
AutoCTO Memory Service
=========================================================
"""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from typing import Any

import redis.asyncio as redis
import uvicorn
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi import status
from motor.motor_asyncio import (
    AsyncIOMotorClient,
)
from pymongo.asynchronous.database import (
    AsyncDatabase,
)
from qdrant_client import (
    AsyncQdrantClient,
)

from autocto_memory_service.embeddings.cache import (
    create_embedding_cache,
)
from autocto_memory_service.embeddings.generator import (
    EmbeddingModel,
)
from autocto_memory_service.embeddings.generator import (
    create_embedding_generator,
)
from autocto_memory_service.retrieval.bm25 import (
    create_bm25_retriever,
)
from autocto_memory_service.retrieval.hybrid_search import (
    create_hybrid_search_engine,
)
from autocto_memory_service.retrieval.vector_search import (
    create_vector_search_engine,
)
from autocto_memory_service.stores.episodic import (
    EpisodicMemoryType,
)
from autocto_memory_service.stores.episodic import (
    create_episodic_store,
)
from autocto_memory_service.stores.semantic import (
    SemanticMemoryType,
)
from autocto_memory_service.stores.semantic import (
    create_semantic_store,
)
from autocto_memory_service.stores.working import (
    WorkingMemoryScope,
)
from autocto_memory_service.stores.working import (
    create_working_store,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s "
        "%(levelname)s "
        "%(name)s "
        "%(message)s"
    ),
)

logger = logging.getLogger(
    __name__
)


"""
=========================================================
Configuration
=========================================================
"""


MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017",
)

MONGO_DATABASE = os.getenv(
    "MONGO_DATABASE",
    "autocto_memory",
)

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0",
)

QDRANT_HOST = os.getenv(
    "QDRANT_HOST",
    "localhost",
)

QDRANT_PORT = int(
    os.getenv(
        "QDRANT_PORT",
        "6333",
    )
)

PORT = int(
    os.getenv(
        "PORT",
        "8091",
    )
)


"""
=========================================================
Runtime State
=========================================================
"""


class MemoryRuntime:
    """
    Shared memory service runtime.
    """

    def __init__(
        self,
    ) -> None:
        self.mongo: (
            AsyncIOMotorClient
            | None
        ) = None

        self.database: (
            AsyncDatabase
            | None
        ) = None

        self.redis: (
            redis.Redis
            | None
        ) = None

        self.qdrant: (
            AsyncQdrantClient
            | None
        ) = None

        self.episodic = None

        self.semantic = None

        self.working = None

        self.embeddings = None

        self.embedding_cache = None

        self.vector_search = None

        self.bm25 = None

        self.hybrid_search = None


runtime = MemoryRuntime()


"""
=========================================================
Lifecycle
=========================================================
"""


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    """
    FastAPI lifespan.
    """

    logger.info(
        "Starting memory service"
    )

    runtime.mongo = (
        AsyncIOMotorClient(
            MONGO_URI
        )
    )

    runtime.database = (
        runtime.mongo[
            MONGO_DATABASE
        ]
    )

    runtime.redis = (
        redis.from_url(
            REDIS_URL,
            decode_responses=False,
        )
    )

    runtime.qdrant = (
        AsyncQdrantClient(
            host=QDRANT_HOST,
            port=QDRANT_PORT,
        )
    )

    runtime.embeddings = (
        create_embedding_generator(
            model=(
                EmbeddingModel.MINI_LM
            )
        )
    )

    runtime.embedding_cache = (
        create_embedding_cache(
            client=runtime.redis
        )
    )

    runtime.episodic = (
        create_episodic_store(
            database=(
                runtime.database
            )
        )
    )

    runtime.semantic = (
        create_semantic_store(
            client=runtime.qdrant
        )
    )

    runtime.working = (
        create_working_store(
            client=runtime.redis
        )
    )

    runtime.vector_search = (
        create_vector_search_engine(
            client=runtime.qdrant,
            embeddings=(
                runtime.embeddings
            ),
        )
    )

    runtime.bm25 = (
        create_bm25_retriever()
    )

    runtime.hybrid_search = (
        create_hybrid_search_engine(
            vector_search=(
                runtime.vector_search
            ),
            bm25=runtime.bm25,
        )
    )

    await runtime.episodic.initialize()

    await runtime.semantic.initialize()

    await runtime.vector_search.initialize()

    app.state.runtime = runtime

    yield

    logger.warning(
        "Stopping memory service"
    )

    if runtime.mongo:
        runtime.mongo.close()

    if runtime.redis:
        await runtime.redis.close()

    if runtime.qdrant:
        await runtime.qdrant.close()


"""
=========================================================
Application
=========================================================
"""


app = FastAPI(
    title=(
        "AutoCTO "
        "Memory Service"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


"""
=========================================================
Health
=========================================================
"""


@app.get(
    "/health"
)
async def health(
) -> dict[str, Any]:
    """
    Health endpoint.
    """

    return {
        "status": "healthy",
        "service": (
            "memory-service"
        ),
    }


"""
=========================================================
Diagnostics
=========================================================
"""


@app.get(
    "/v1/diagnostics"
)
async def diagnostics(
) -> dict[str, Any]:
    """
    Runtime diagnostics.
    """

    return {
        "episodic": (
            await runtime.episodic.snapshot()
        ),
        "semantic": (
            await runtime.semantic.snapshot()
        ),
        "working": (
            await runtime.working.snapshot()
        ),
        "embeddings": (
            runtime.embeddings.snapshot()
        ),
        "embedding_cache": (
            await runtime.embedding_cache.snapshot()
        ),
        "vector_search": (
            await runtime.vector_search.snapshot()
        ),
        "bm25": (
            runtime.bm25.snapshot()
        ),
        "hybrid": (
            await runtime.hybrid_search.snapshot()
        ),
    }


"""
=========================================================
Episodic Memory
=========================================================
"""


@app.post(
    "/v1/memory/episodic"
)
async def store_episodic(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Persist episodic memory.
    """

    result = (
        await runtime.episodic.store(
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
            execution_id=(
                payload[
                    "execution_id"
                ]
            ),
            memory_type=(
                EpisodicMemoryType(
                    payload[
                        "memory_type"
                    ]
                )
            ),
            content=(
                payload.get(
                    "content",
                    {},
                )
            ),
            tags=(
                payload.get(
                    "tags",
                    [],
                )
            ),
            metadata=(
                payload.get(
                    "metadata",
                    {},
                )
            ),
        )
    )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return {
        "memory_id": (
            result.memory_id
        ),
        "created_at": (
            result.created_at.isoformat()
        ),
    }


"""
=========================================================
Semantic Memory
=========================================================
"""


@app.post(
    "/v1/memory/semantic"
)
async def store_semantic(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Persist semantic memory.
    """

    result = (
        await runtime.semantic.store(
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
            metadata=(
                payload.get(
                    "metadata",
                    {},
                )
            ),
            tags=(
                payload.get(
                    "tags",
                    [],
                )
            ),
        )
    )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return {
        "memory_id": (
            result.memory_id
        ),
        "created_at": (
            result.created_at.isoformat()
        ),
    }


"""
=========================================================
Working Memory
=========================================================
"""


@app.post(
    "/v1/memory/working"
)
async def set_working_memory(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Persist working memory.
    """

    result = (
        await runtime.working.set(
            scope=(
                WorkingMemoryScope(
                    payload[
                        "scope"
                    ]
                )
            ),
            identifier=(
                payload[
                    "identifier"
                ]
            ),
            key=(
                payload[
                    "key"
                ]
            ),
            value=(
                payload[
                    "value"
                ]
            ),
            ttl_seconds=(
                payload.get(
                    "ttl_seconds",
                    3600,
                )
            ),
            metadata=(
                payload.get(
                    "metadata",
                    {},
                )
            ),
        )
    )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return {
        "key": result.key,
        "updated_at": (
            result.updated_at.isoformat()
        ),
    }


"""
=========================================================
Hybrid Search
=========================================================
"""


@app.post(
    "/v1/search"
)
async def hybrid_search(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Execute hybrid retrieval search.
    """

    results = (
        await runtime.hybrid_search.search(
            tenant_id=(
                payload[
                    "tenant_id"
                ]
            ),
            query=(
                payload[
                    "query"
                ]
            ),
            limit=(
                payload.get(
                    "limit",
                    10,
                )
            ),
            project_id=(
                payload.get(
                    "project_id"
                )
            ),
            tags=(
                payload.get(
                    "tags"
                )
            ),
        )
    )

    return {
        "results": [
            runtime.hybrid_search.serialize_result(
                result
            )
            for result in (
                results
            )
        ]
    }


"""
=========================================================
Document Indexing
=========================================================
"""


@app.post(
    "/v1/index"
)
async def index_document(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Index searchable document.
    """

    await (
        runtime.hybrid_search.index_document(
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
            metadata=(
                payload.get(
                    "metadata",
                    {},
                )
            ),
            tags=(
                payload.get(
                    "tags",
                    [],
                )
            ),
        )
    )

    return {
        "status": "indexed",
        "document_id": (
            payload[
                "document_id"
            ]
        ),
    }


"""
=========================================================
Embedding Generation
=========================================================
"""


@app.post(
    "/v1/embeddings"
)
async def generate_embedding(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Generate semantic embedding.
    """

    text = payload[
        "text"
    ]

    cached = (
        await runtime.embedding_cache.get(
            model=(
                runtime.embeddings.model_name()
            ),
            text=text,
        )
    )

    if cached:
        return {
            "cached": True,
            "embedding": (
                cached.embedding
            ),
            "dimensions": (
                cached.dimensions
            ),
        }

    result = (
        await runtime.embeddings.generate(
            text
        )
    )

    await runtime.embedding_cache.set(
        model=(
            runtime.embeddings.model_name()
        ),
        text=text,
        embedding=(
            result.embedding
        ),
        dimensions=(
            result.dimensions
        ),
    )

    return {
        "cached": False,
        "embedding": (
            result.embedding
        ),
        "dimensions": (
            result.dimensions
        ),
    }


"""
=========================================================
Main
=========================================================
"""


def run(
) -> None:
    """
    Launch memory service.
    """

    uvicorn.run(
        (
            "autocto_memory_service.main:app"
        ),
        host="0.0.0.0",
        port=PORT,
        reload=False,
    )


if __name__ == "__main__":
    run()