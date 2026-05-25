"""
=========================================================
Rate Limiting Middleware
=========================================================
"""

from __future__ import annotations

import hashlib
import logging
import math
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from fastapi import HTTPException
from fastapi import Request
from fastapi import status
from starlette.middleware.base import (
    BaseHTTPMiddleware,
)
from starlette.responses import Response

from autocto_api_gateway.src.infrastructure.cache.redis_adapter import (
    RedisAdapter,
)


logger = logging.getLogger(
    __name__
)


@dataclass(slots=True)
class RateLimitRule:
    """
    =====================================================
    Rate Limit Rule
    =====================================================
    """

    requests: int

    window_seconds: int

    scope: str = "global"


@dataclass(slots=True)
class RateLimitState:
    """
    =====================================================
    Rate Limit State
    =====================================================
    """

    limit: int

    remaining: int

    reset_at: int

    retry_after: int | None = None


class RateLimiterMiddleware(
    BaseHTTPMiddleware
):
    """
    =====================================================
    Redis Backed Rate Limiter
    =====================================================
    """

    DEFAULT_RULE = (
        RateLimitRule(
            requests=100,
            window_seconds=60,
        )
    )

    AUTHENTICATED_RULE = (
        RateLimitRule(
            requests=1000,
            window_seconds=60,
            scope="authenticated",
        )
    )

    WRITE_RULE = (
        RateLimitRule(
            requests=100,
            window_seconds=60,
            scope="write",
        )
    )

    AUTH_PATHS = {
        "/auth/login": (
            RateLimitRule(
                requests=10,
                window_seconds=60,
                scope="auth",
            )
        ),
        "/auth/register": (
            RateLimitRule(
                requests=5,
                window_seconds=300,
                scope="auth",
            )
        ),
    }

    WRITE_METHODS = {
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
    }

    def __init__(
        self,
        app: Any,
        *,
        redis: RedisAdapter,
        enabled: bool = True,
        namespace: str = (
            "rate_limit"
        ),
    ) -> None:
        super().__init__(app)

        self._redis = redis

        self._enabled = enabled

        self._namespace = (
            namespace
        )

    """
    =====================================================
    Middleware Entry
    =====================================================
    """

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[
            [Request],
            Any,
        ],
    ) -> Response:
        """
        Apply request rate limiting.
        """

        if not self._enabled:
            return await call_next(
                request
            )

        rule = self._resolve_rule(
            request
        )

        identifier = (
            self._build_identifier(
                request,
                rule.scope,
            )
        )

        state = (
            await self._consume(
                identifier,
                rule,
            )
        )

        if state.remaining < 0:
            logger.warning(
                "Rate limit exceeded",
                extra={
                    "identifier": (
                        identifier
                    ),
                    "path": (
                        request.url.path
                    ),
                    "method": (
                        request.method
                    ),
                },
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_429_TOO_MANY_REQUESTS
                ),
                detail=(
                    "Rate limit exceeded"
                ),
                headers={
                    "Retry-After": str(
                        state.retry_after
                        or 0
                    ),
                    "X-RateLimit-Limit": str(
                        state.limit
                    ),
                    "X-RateLimit-Remaining": (
                        "0"
                    ),
                    "X-RateLimit-Reset": str(
                        state.reset_at
                    ),
                },
            )

        response = (
            await call_next(
                request
            )
        )

        self._attach_headers(
            response,
            state,
        )

        return response

    """
    =====================================================
    Rule Resolution
    =====================================================
    """

    def _resolve_rule(
        self,
        request: Request,
    ) -> RateLimitRule:
        """
        Resolve applicable rule.
        """

        path = request.url.path

        if path in self.AUTH_PATHS:
            return self.AUTH_PATHS[
                path
            ]

        user = getattr(
            request.state,
            "user",
            None,
        )

        if (
            request.method
            in self.WRITE_METHODS
        ):
            return self.WRITE_RULE

        if user:
            return (
                self.AUTHENTICATED_RULE
            )

        return self.DEFAULT_RULE

    """
    =====================================================
    Token Consumption
    =====================================================
    """

    async def _consume(
        self,
        identifier: str,
        rule: RateLimitRule,
    ) -> RateLimitState:
        """
        Consume request token.
        """

        current_time = int(
            time.time()
        )

        window = (
            math.floor(
                current_time
                / rule.window_seconds
            )
        )

        reset_at = (
            (
                window + 1
            )
            * rule.window_seconds
        )

        cache_key = (
            f"{self._namespace}:"
            f"{rule.scope}:"
            f"{identifier}:"
            f"{window}"
        )

        current_count = (
            await self._redis.increment(
                cache_key,
                1,
            )
        )

        if current_count == 1:
            await self._redis.expire(
                cache_key,
                rule.window_seconds,
            )

        remaining = (
            rule.requests
            - current_count
        )

        retry_after = max(
            reset_at
            - current_time,
            0,
        )

        return RateLimitState(
            limit=rule.requests,
            remaining=remaining,
            reset_at=reset_at,
            retry_after=retry_after,
        )

    """
    =====================================================
    Headers
    =====================================================
    """

    def _attach_headers(
        self,
        response: Response,
        state: RateLimitState,
    ) -> None:
        """
        Attach rate limit headers.
        """

        response.headers[
            "X-RateLimit-Limit"
        ] = str(state.limit)

        response.headers[
            "X-RateLimit-Remaining"
        ] = str(
            max(
                state.remaining,
                0,
            )
        )

        response.headers[
            "X-RateLimit-Reset"
        ] = str(
            state.reset_at
        )

        if state.retry_after:
            response.headers[
                "Retry-After"
            ] = str(
                state.retry_after
            )

    """
    =====================================================
    Identifier Helpers
    =====================================================
    """

    def _build_identifier(
        self,
        request: Request,
        scope: str,
    ) -> str:
        """
        Build unique request identifier.
        """

        user = getattr(
            request.state,
            "user",
            None,
        )

        if user:
            raw = (
                f"user:{user.id}:"
                f"{scope}"
            )

        else:
            ip_address = (
                self._extract_ip(
                    request
                )
            )

            raw = (
                f"ip:{ip_address}:"
                f"{scope}"
            )

        return hashlib.sha256(
            raw.encode(
                "utf-8"
            )
        ).hexdigest()

    def _extract_ip(
        self,
        request: Request,
    ) -> str:
        """
        Extract client IP.
        """

        forwarded_for = (
            request.headers.get(
                "X-Forwarded-For"
            )
        )

        if forwarded_for:
            return (
                forwarded_for.split(
                    ","
                )[0]
                .strip()
            )

        real_ip = request.headers.get(
            "X-Real-IP"
        )

        if real_ip:
            return real_ip.strip()

        client = request.client

        if client:
            return client.host

        return "unknown"

    """
    =====================================================
    Public Controls
    =====================================================
    """

    def enable(
        self,
    ) -> None:
        """
        Enable rate limiting.
        """

        self._enabled = True

    def disable(
        self,
    ) -> None:
        """
        Disable rate limiting.
        """

        self._enabled = False


class InMemoryRateLimiter:
    """
    =====================================================
    Lightweight In-Memory Rate Limiter
    =====================================================
    """

    def __init__(
        self,
        *,
        requests: int = 100,
        window_seconds: int = 60,
    ) -> None:
        self._requests = (
            requests
        )

        self._window_seconds = (
            window_seconds
        )

        self._store: dict[
            str,
            list[float],
        ] = {}

    """
    =====================================================
    Check
    =====================================================
    """

    async def allow(
        self,
        identifier: str,
    ) -> bool:
        """
        Check if request allowed.
        """

        current_time = (
            time.time()
        )

        timestamps = (
            self._store.get(
                identifier,
                [],
            )
        )

        valid_timestamps = [
            timestamp
            for timestamp in timestamps
            if (
                current_time
                - timestamp
            )
            < self._window_seconds
        ]

        if (
            len(valid_timestamps)
            >= self._requests
        ):
            self._store[
                identifier
            ] = valid_timestamps

            return False

        valid_timestamps.append(
            current_time
        )

        self._store[
            identifier
        ] = valid_timestamps

        return True

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def cleanup(
        self,
    ) -> None:
        """
        Remove expired entries.
        """

        current_time = (
            time.time()
        )

        active: dict[
            str,
            list[float],
        ] = {}

        for (
            identifier,
            timestamps,
        ) in self._store.items():
            valid = [
                timestamp
                for timestamp in timestamps
                if (
                    current_time
                    - timestamp
                )
                < self._window_seconds
            ]

            if valid:
                active[
                    identifier
                ] = valid

        self._store = active