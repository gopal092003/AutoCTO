"""
=========================================================
Generic Query Handler Infrastructure
=========================================================
"""

from __future__ import annotations

import asyncio
import inspect
import time
from abc import ABC
from abc import abstractmethod
from collections.abc import Awaitable
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any
from typing import Generic
from typing import TypeVar

QueryT = TypeVar(
    "QueryT"
)

ResultT = TypeVar(
    "ResultT"
)


@dataclass(slots=True)
class QueryContext:
    """
    =====================================================
    Query Execution Context
    =====================================================
    """

    correlation_id: str

    requested_by_id: str | None = None

    organization_id: str | None = None

    request_id: str | None = None

    ip_address: str | None = None

    user_agent: str | None = None

    metadata: dict[str, Any] | None = None

    created_at: datetime = (
        datetime.now(UTC)
    )


@dataclass(slots=True)
class QueryResult(Generic[ResultT]):
    """
    =====================================================
    Standardized Query Result
    =====================================================
    """

    success: bool

    data: ResultT | None = None

    error: str | None = None

    execution_time_ms: float = 0.0

    cache_hit: bool = False

    metadata: dict[str, Any] | None = None

    executed_at: datetime = (
        datetime.now(UTC)
    )


class QueryValidationError(
    ValueError
):
    """
    =====================================================
    Query Validation Error
    =====================================================
    """


class QueryExecutionError(
    RuntimeError
):
    """
    =====================================================
    Query Execution Error
    =====================================================
    """


class BaseQueryHandler(
    ABC,
    Generic[
        QueryT,
        ResultT,
    ],
):
    """
    =====================================================
    Base Query Handler
    =====================================================
    """

    def __init__(self) -> None:
        self._middlewares: list[
            Callable[
                [
                    QueryT,
                    QueryContext,
                ],
                Awaitable[None],
            ]
        ] = []

    """
    =====================================================
    Public Execute
    =====================================================
    """

    async def handle(
        self,
        query: QueryT,
        *,
        context: (
            QueryContext
            | None
        ) = None,
    ) -> QueryResult[
        ResultT
    ]:
        """
        Execute query with lifecycle hooks.
        """

        started_at = (
            time.perf_counter()
        )

        execution_context = (
            context
            or QueryContext(
                correlation_id=(
                    "system"
                )
            )
        )

        try:
            await self.validate(
                query
            )

            await self._run_middlewares(
                query,
                execution_context,
            )

            cache_result = (
                await self.get_cached_result(
                    query
                )
            )

            if (
                cache_result
                is not None
            ):
                return QueryResult[
                    ResultT
                ](
                    success=True,
                    data=cache_result,
                    cache_hit=True,
                    execution_time_ms=(
                        (
                            time.perf_counter()
                            - started_at
                        )
                        * 1000
                    ),
                    metadata={
                        "handler": (
                            self.__class__.__name__
                        ),
                        "correlation_id": (
                            execution_context.correlation_id
                        ),
                    },
                    executed_at=datetime.now(
                        UTC
                    ),
                )

            result = (
                await self.execute(
                    query
                )
            )

            await self.store_cached_result(
                query,
                result,
            )

            execution_time_ms = (
                time.perf_counter()
                - started_at
            ) * 1000

            return QueryResult[
                ResultT
            ](
                success=True,
                data=result,
                execution_time_ms=(
                    execution_time_ms
                ),
                metadata={
                    "handler": (
                        self.__class__.__name__
                    ),
                    "correlation_id": (
                        execution_context.correlation_id
                    ),
                },
                executed_at=datetime.now(
                    UTC
                ),
            )

        except (
            QueryValidationError
        ) as error:
            return QueryResult[
                ResultT
            ](
                success=False,
                error=str(error),
                execution_time_ms=(
                    (
                        time.perf_counter()
                        - started_at
                    )
                    * 1000
                ),
                metadata={
                    "type": (
                        "validation_error"
                    ),
                    "correlation_id": (
                        execution_context.correlation_id
                    ),
                },
                executed_at=datetime.now(
                    UTC
                ),
            )

        except Exception as error:
            return QueryResult[
                ResultT
            ](
                success=False,
                error=str(error),
                execution_time_ms=(
                    (
                        time.perf_counter()
                        - started_at
                    )
                    * 1000
                ),
                metadata={
                    "type": (
                        "execution_error"
                    ),
                    "handler": (
                        self.__class__.__name__
                    ),
                    "correlation_id": (
                        execution_context.correlation_id
                    ),
                },
                executed_at=datetime.now(
                    UTC
                ),
            )

    """
    =====================================================
    Abstract API
    =====================================================
    """

    @abstractmethod
    async def execute(
        self,
        query: QueryT,
    ) -> ResultT:
        """
        Execute query implementation.
        """

    """
    =====================================================
    Validation
    =====================================================
    """

    async def validate(
        self,
        query: QueryT,
    ) -> None:
        """
        Optional query validation hook.
        """

    """
    =====================================================
    Cache Hooks
    =====================================================
    """

    async def get_cached_result(
        self,
        query: QueryT,
    ) -> ResultT | None:
        """
        Override for cache lookup.
        """

        return None

    async def store_cached_result(
        self,
        query: QueryT,
        result: ResultT,
    ) -> None:
        """
        Override for cache persistence.
        """

    """
    =====================================================
    Middleware
    =====================================================
    """

    def add_middleware(
        self,
        middleware: Callable[
            [
                QueryT,
                QueryContext,
            ],
            Awaitable[None],
        ],
    ) -> None:
        """
        Register middleware.
        """

        self._middlewares.append(
            middleware
        )

    async def _run_middlewares(
        self,
        query: QueryT,
        context: QueryContext,
    ) -> None:
        """
        Execute middlewares sequentially.
        """

        for middleware in (
            self._middlewares
        ):
            await middleware(
                query,
                context,
            )


class QueryBus:
    """
    =====================================================
    Query Bus
    =====================================================
    """

    def __init__(self) -> None:
        self._handlers: dict[
            type[Any],
            BaseQueryHandler[
                Any,
                Any,
            ],
        ] = {}

    """
    =====================================================
    Registration
    =====================================================
    """

    def register(
        self,
        query_type: type[Any],
        handler: BaseQueryHandler[
            Any,
            Any,
        ],
    ) -> None:
        """
        Register query handler.
        """

        self._handlers[
            query_type
        ] = handler

    """
    =====================================================
    Dispatch
    =====================================================
    """

    async def dispatch(
        self,
        query: Any,
        *,
        context: (
            QueryContext
            | None
        ) = None,
    ) -> QueryResult[Any]:
        """
        Dispatch query to handler.
        """

        query_type = type(
            query
        )

        handler = (
            self._handlers.get(
                query_type
            )
        )

        if not handler:
            raise QueryExecutionError(
                f"No handler registered for "
                f"{query_type.__name__}"
            )

        return await handler.handle(
            query,
            context=context,
        )

    """
    =====================================================
    Helpers
    =====================================================
    """

    def has_handler(
        self,
        query_type: type[Any],
    ) -> bool:
        """
        Check handler registration.
        """

        return (
            query_type
            in self._handlers
        )

    def registered_queries(
        self,
    ) -> list[str]:
        """
        List registered queries.
        """

        return [
            query.__name__
            for query in (
                self._handlers.keys()
            )
        ]


class QueryLoggingMiddleware:
    """
    =====================================================
    Query Logging Middleware
    =====================================================
    """

    async def __call__(
        self,
        query: Any,
        context: QueryContext,
    ) -> None:
        """
        Log query execution.
        """

        print(
            "[QUERY]",
            {
                "query": (
                    query.__class__.__name__
                ),
                "correlation_id": (
                    context.correlation_id
                ),
                "requested_by_id": (
                    context.requested_by_id
                ),
                "timestamp": (
                    datetime.now(
                        UTC
                    ).isoformat()
                ),
            },
        )


class QueryAuthorizationMiddleware:
    """
    =====================================================
    Query Authorization Middleware
    =====================================================
    """

    def __init__(
        self,
        permission_resolver: Callable[
            [Any],
            str | None,
        ],
    ) -> None:
        self._permission_resolver = (
            permission_resolver
        )

    async def __call__(
        self,
        query: Any,
        context: QueryContext,
    ) -> None:
        """
        Validate permissions.

        Placeholder implementation.
        """

        required_permission = (
            self._permission_resolver(
                query
            )
        )

        if not required_permission:
            return

        permissions = (
            context.metadata
            or {}
        ).get(
            "permissions",
            [],
        )

        if (
            required_permission
            not in permissions
        ):
            raise QueryValidationError(
                f"Missing permission: "
                f"{required_permission}"
            )


class InMemoryQueryCache:
    """
    =====================================================
    Simple In-Memory Query Cache
    =====================================================
    """

    def __init__(
        self,
        ttl_seconds: int = 60,
    ) -> None:
        self._ttl_seconds = (
            ttl_seconds
        )

        self._cache: dict[
            str,
            tuple[Any, float],
        ] = {}

    """
    =====================================================
    Cache Operations
    =====================================================
    """

    async def get(
        self,
        key: str,
    ) -> Any | None:
        """
        Retrieve cached value.
        """

        cached = (
            self._cache.get(key)
        )

        if not cached:
            return None

        value, expires_at = (
            cached
        )

        if (
            time.time()
            > expires_at
        ):
            del self._cache[key]

            return None

        return value

    async def set(
        self,
        key: str,
        value: Any,
    ) -> None:
        """
        Store cache value.
        """

        self._cache[key] = (
            value,
            time.time()
            + self._ttl_seconds,
        )

    async def invalidate(
        self,
        key: str,
    ) -> None:
        """
        Remove cache entry.
        """

        if key in self._cache:
            del self._cache[key]

    async def clear(
        self,
    ) -> None:
        """
        Clear cache.
        """

        self._cache.clear()


class AsyncQueryDispatcher:
    """
    =====================================================
    Async Query Dispatcher
    =====================================================
    """

    def __init__(
        self,
        query_bus: QueryBus,
    ) -> None:
        self._query_bus = (
            query_bus
        )

    """
    =====================================================
    Parallel Query Execution
    =====================================================
    """

    async def dispatch_many(
        self,
        queries: list[Any],
        *,
        context: (
            QueryContext
            | None
        ) = None,
    ) -> list[QueryResult[Any]]:
        """
        Execute multiple queries concurrently.
        """

        return await asyncio.gather(
            *[
                self._query_bus.dispatch(
                    query,
                    context=context,
                )
                for query in queries
            ]
        )


def query_handler(
    query_type: type[Any],
) -> Callable[
    [
        type[
            BaseQueryHandler[
                Any,
                Any,
            ]
        ]
    ],
    type[
        BaseQueryHandler[
            Any,
            Any,
        ]
    ],
]:
    """
    =====================================================
    Query Handler Decorator
    =====================================================
    """

    def decorator(
        handler_class: type[
            BaseQueryHandler[
                Any,
                Any,
            ]
        ],
    ) -> type[
        BaseQueryHandler[
            Any,
            Any,
        ]
    ]:
        setattr(
            handler_class,
            "__query_type__",
            query_type,
        )

        return handler_class

    return decorator


def auto_register_query_handlers(
    bus: QueryBus,
    handlers: list[Any],
) -> None:
    """
    =====================================================
    Auto Register Decorated Query Handlers
    =====================================================
    """

    for handler in handlers:
        query_type = getattr(
            handler.__class__,
            "__query_type__",
            None,
        )

        if query_type:
            bus.register(
                query_type,
                handler,
            )


async def invoke_query_handler(
    handler: Any,
    method_name: str,
    *args: Any,
    **kwargs: Any,
) -> Any:
    """
    =====================================================
    Safe Dynamic Query Handler Invocation
    =====================================================
    """

    method = getattr(
        handler,
        method_name,
        None,
    )

    if not method:
        raise QueryExecutionError(
            f"Method '{method_name}' not found"
        )

    if inspect.iscoroutinefunction(
        method
    ):
        return await method(
            *args,
            **kwargs,
        )

    return method(
        *args,
        **kwargs,
    )