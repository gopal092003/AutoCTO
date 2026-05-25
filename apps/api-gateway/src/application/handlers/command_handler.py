"""
=========================================================
Generic Command Handler Infrastructure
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

CommandT = TypeVar(
    "CommandT"
)

ResultT = TypeVar(
    "ResultT"
)


@dataclass(slots=True)
class CommandContext:
    """
    =====================================================
    Command Execution Context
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
class CommandResult(Generic[ResultT]):
    """
    =====================================================
    Standardized Command Result
    =====================================================
    """

    success: bool

    data: ResultT | None = None

    error: str | None = None

    execution_time_ms: float = 0.0

    metadata: dict[str, Any] | None = None

    executed_at: datetime = (
        datetime.now(UTC)
    )


class CommandValidationError(
    ValueError
):
    """
    =====================================================
    Command Validation Error
    =====================================================
    """


class CommandExecutionError(
    RuntimeError
):
    """
    =====================================================
    Command Execution Error
    =====================================================
    """


class BaseCommandHandler(
    ABC,
    Generic[
        CommandT,
        ResultT,
    ],
):
    """
    =====================================================
    Base Command Handler
    =====================================================
    """

    def __init__(self) -> None:
        self._middlewares: list[
            Callable[
                [
                    CommandT,
                    CommandContext,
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
        command: CommandT,
        *,
        context: (
            CommandContext
            | None
        ) = None,
    ) -> CommandResult[
        ResultT
    ]:
        """
        Execute command with lifecycle hooks.
        """

        started_at = (
            time.perf_counter()
        )

        execution_context = (
            context
            or CommandContext(
                correlation_id=(
                    "system"
                )
            )
        )

        try:
            await self.validate(
                command
            )

            await self._run_middlewares(
                command,
                execution_context,
            )

            result = (
                await self.execute(
                    command
                )
            )

            execution_time_ms = (
                time.perf_counter()
                - started_at
            ) * 1000

            return CommandResult[
                ResultT
            ](
                success=True,
                data=result,
                execution_time_ms=(
                    execution_time_ms
                ),
                metadata={
                    "correlation_id": (
                        execution_context.correlation_id
                    ),
                    "handler": (
                        self.__class__.__name__
                    ),
                },
                executed_at=datetime.now(
                    UTC
                ),
            )

        except (
            CommandValidationError
        ) as error:
            return CommandResult[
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
            return CommandResult[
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
        command: CommandT,
    ) -> ResultT:
        """
        Execute command implementation.
        """

    """
    =====================================================
    Validation
    =====================================================
    """

    async def validate(
        self,
        command: CommandT,
    ) -> None:
        """
        Optional command validation hook.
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
                CommandT,
                CommandContext,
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
        command: CommandT,
        context: CommandContext,
    ) -> None:
        """
        Execute middlewares sequentially.
        """

        for middleware in (
            self._middlewares
        ):
            await middleware(
                command,
                context,
            )


class CommandBus:
    """
    =====================================================
    Command Bus
    =====================================================
    """

    def __init__(self) -> None:
        self._handlers: dict[
            type[Any],
            BaseCommandHandler[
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
        command_type: type[Any],
        handler: BaseCommandHandler[
            Any,
            Any,
        ],
    ) -> None:
        """
        Register command handler.
        """

        self._handlers[
            command_type
        ] = handler

    """
    =====================================================
    Dispatch
    =====================================================
    """

    async def dispatch(
        self,
        command: Any,
        *,
        context: (
            CommandContext
            | None
        ) = None,
    ) -> CommandResult[Any]:
        """
        Dispatch command to handler.
        """

        command_type = type(
            command
        )

        handler = (
            self._handlers.get(
                command_type
            )
        )

        if not handler:
            raise CommandExecutionError(
                f"No handler registered for "
                f"{command_type.__name__}"
            )

        return await handler.handle(
            command,
            context=context,
        )

    """
    =====================================================
    Helpers
    =====================================================
    """

    def has_handler(
        self,
        command_type: type[Any],
    ) -> bool:
        """
        Check handler registration.
        """

        return (
            command_type
            in self._handlers
        )

    def registered_commands(
        self,
    ) -> list[str]:
        """
        List registered commands.
        """

        return [
            command.__name__
            for command in (
                self._handlers.keys()
            )
        ]


class LoggingMiddleware:
    """
    =====================================================
    Logging Middleware
    =====================================================
    """

    async def __call__(
        self,
        command: Any,
        context: CommandContext,
    ) -> None:
        """
        Log command execution.
        """

        print(
            "[COMMAND]",
            {
                "command": (
                    command.__class__.__name__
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


class RateLimitMiddleware:
    """
    =====================================================
    In-Memory Rate Limiting Middleware
    =====================================================
    """

    def __init__(
        self,
        *,
        limit: int = 100,
        window_seconds: int = 60,
    ) -> None:
        self._limit = limit

        self._window_seconds = (
            window_seconds
        )

        self._requests: dict[
            str,
            list[float],
        ] = {}

    async def __call__(
        self,
        command: Any,
        context: CommandContext,
    ) -> None:
        """
        Apply rate limiting.
        """

        identifier = (
            context.requested_by_id
            or context.ip_address
            or "anonymous"
        )

        current_time = (
            time.time()
        )

        requests = (
            self._requests.get(
                identifier,
                [],
            )
        )

        valid_requests = [
            timestamp
            for timestamp in requests
            if (
                current_time
                - timestamp
            )
            < self._window_seconds
        ]

        if (
            len(valid_requests)
            >= self._limit
        ):
            raise CommandValidationError(
                "Rate limit exceeded"
            )

        valid_requests.append(
            current_time
        )

        self._requests[
            identifier
        ] = valid_requests


class AuthorizationMiddleware:
    """
    =====================================================
    Authorization Middleware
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
        command: Any,
        context: CommandContext,
    ) -> None:
        """
        Validate permissions.

        Placeholder implementation.
        """

        required_permission = (
            self._permission_resolver(
                command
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
            raise CommandValidationError(
                f"Missing permission: "
                f"{required_permission}"
            )


class AsyncEventDispatcher:
    """
    =====================================================
    Async Event Dispatcher
    =====================================================
    """

    def __init__(self) -> None:
        self._subscribers: dict[
            str,
            list[
                Callable[
                    [dict[str, Any]],
                    Awaitable[None],
                ]
            ],
        ] = {}

    """
    =====================================================
    Subscribe
    =====================================================
    """

    def subscribe(
        self,
        event_name: str,
        handler: Callable[
            [dict[str, Any]],
            Awaitable[None],
        ],
    ) -> None:
        """
        Register async event handler.
        """

        handlers = (
            self._subscribers.setdefault(
                event_name,
                [],
            )
        )

        handlers.append(handler)

    """
    =====================================================
    Publish
    =====================================================
    """

    async def publish(
        self,
        event_name: str,
        payload: dict[str, Any],
    ) -> None:
        """
        Publish event to subscribers.
        """

        handlers = (
            self._subscribers.get(
                event_name,
                [],
            )
        )

        if not handlers:
            return

        await asyncio.gather(
            *[
                handler(payload)
                for handler in handlers
            ]
        )


def command_handler(
    command_type: type[Any],
) -> Callable[
    [
        type[
            BaseCommandHandler[
                Any,
                Any,
            ]
        ]
    ],
    type[
        BaseCommandHandler[
            Any,
            Any,
        ]
    ],
]:
    """
    =====================================================
    Command Handler Decorator
    =====================================================
    """

    def decorator(
        handler_class: type[
            BaseCommandHandler[
                Any,
                Any,
            ]
        ],
    ) -> type[
        BaseCommandHandler[
            Any,
            Any,
        ]
    ]:
        setattr(
            handler_class,
            "__command_type__",
            command_type,
        )

        return handler_class

    return decorator


def auto_register_handlers(
    bus: CommandBus,
    handlers: list[Any],
) -> None:
    """
    =====================================================
    Auto Register Decorated Handlers
    =====================================================
    """

    for handler in handlers:
        command_type = getattr(
            handler.__class__,
            "__command_type__",
            None,
        )

        if command_type:
            bus.register(
                command_type,
                handler,
            )


async def invoke_handler(
    handler: Any,
    method_name: str,
    *args: Any,
    **kwargs: Any,
) -> Any:
    """
    =====================================================
    Safe Dynamic Handler Invocation
    =====================================================
    """

    method = getattr(
        handler,
        method_name,
        None,
    )

    if not method:
        raise CommandExecutionError(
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