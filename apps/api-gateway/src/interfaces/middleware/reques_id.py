"""
=========================================================
Request ID Middleware
=========================================================
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import (
    BaseHTTPMiddleware,
)
from starlette.responses import Response


logger = logging.getLogger(
    __name__
)


@dataclass(slots=True)
class RequestContext:
    """
    =====================================================
    Request Context
    =====================================================
    """

    request_id: str

    correlation_id: str

    trace_id: str | None = None

    parent_request_id: (
        str | None
    ) = None

    metadata: dict[str, Any] | None = None


class RequestIDMiddleware(
    BaseHTTPMiddleware
):
    """
    =====================================================
    Request / Correlation ID Middleware
    =====================================================
    """

    DEFAULT_REQUEST_HEADER = (
        "X-Request-ID"
    )

    DEFAULT_CORRELATION_HEADER = (
        "X-Correlation-ID"
    )

    DEFAULT_TRACE_HEADER = (
        "X-Trace-ID"
    )

    def __init__(
        self,
        app: Any,
        *,
        request_header: str = (
            DEFAULT_REQUEST_HEADER
        ),
        correlation_header: str = (
            DEFAULT_CORRELATION_HEADER
        ),
        trace_header: str = (
            DEFAULT_TRACE_HEADER
        ),
        expose_headers: bool = True,
        generate_correlation_id: bool = True,
    ) -> None:
        super().__init__(app)

        self._request_header = (
            request_header
        )

        self._correlation_header = (
            correlation_header
        )

        self._trace_header = (
            trace_header
        )

        self._expose_headers = (
            expose_headers
        )

        self._generate_correlation_id = (
            generate_correlation_id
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
        Attach request identifiers.
        """

        context = (
            self._build_context(
                request
            )
        )

        request.state.request_context = (
            context
        )

        request.state.request_id = (
            context.request_id
        )

        request.state.correlation_id = (
            context.correlation_id
        )

        logger.debug(
            "Request context initialized",
            extra={
                "request_id": (
                    context.request_id
                ),
                "correlation_id": (
                    context.correlation_id
                ),
                "path": (
                    request.url.path
                ),
                "method": (
                    request.method
                ),
            },
        )

        response = (
            await call_next(
                request
            )
        )

        if self._expose_headers:
            self._attach_headers(
                response,
                context,
            )

        return response

    """
    =====================================================
    Context Building
    =====================================================
    """

    def _build_context(
        self,
        request: Request,
    ) -> RequestContext:
        """
        Build request context.
        """

        request_id = (
            request.headers.get(
                self._request_header
            )
            or self._generate_id()
        )

        correlation_id = (
            request.headers.get(
                self._correlation_header
            )
        )

        if (
            not correlation_id
            and self._generate_correlation_id
        ):
            correlation_id = (
                request_id
            )

        trace_id = (
            request.headers.get(
                self._trace_header
            )
        )

        parent_request_id = (
            request.headers.get(
                "X-Parent-Request-ID"
            )
        )

        metadata = {
            "client_host": (
                request.client.host
                if request.client
                else None
            ),
            "path": (
                request.url.path
            ),
            "method": (
                request.method
            ),
        }

        return RequestContext(
            request_id=request_id,
            correlation_id=(
                correlation_id
                or request_id
            ),
            trace_id=trace_id,
            parent_request_id=(
                parent_request_id
            ),
            metadata=metadata,
        )

    """
    =====================================================
    Headers
    =====================================================
    """

    def _attach_headers(
        self,
        response: Response,
        context: RequestContext,
    ) -> None:
        """
        Attach identifiers to response.
        """

        response.headers[
            self._request_header
        ] = context.request_id

        response.headers[
            self._correlation_header
        ] = (
            context.correlation_id
        )

        if context.trace_id:
            response.headers[
                self._trace_header
            ] = context.trace_id

        if (
            context.parent_request_id
        ):
            response.headers[
                "X-Parent-Request-ID"
            ] = (
                context.parent_request_id
            )

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _generate_id(
        self,
    ) -> str:
        """
        Generate unique request ID.
        """

        return str(uuid4())


def get_request_context(
    request: Request,
) -> RequestContext:
    """
    =====================================================
    Retrieve Request Context
    =====================================================
    """

    context = getattr(
        request.state,
        "request_context",
        None,
    )

    if not context:
        request_id = str(
            uuid4()
        )

        return RequestContext(
            request_id=request_id,
            correlation_id=request_id,
        )

    return context


def get_request_id(
    request: Request,
) -> str:
    """
    =====================================================
    Retrieve Request ID
    =====================================================
    """

    context = (
        get_request_context(
            request
        )
    )

    return context.request_id


def get_correlation_id(
    request: Request,
) -> str:
    """
    =====================================================
    Retrieve Correlation ID
    =====================================================
    """

    context = (
        get_request_context(
            request
        )
    )

    return (
        context.correlation_id
    )


def inject_request_metadata(
    payload: dict[str, Any],
    context: RequestContext,
) -> dict[str, Any]:
    """
    =====================================================
    Inject Request Metadata
    =====================================================
    """

    enriched = dict(payload)

    enriched["request_id"] = (
        context.request_id
    )

    enriched["correlation_id"] = (
        context.correlation_id
    )

    if context.trace_id:
        enriched["trace_id"] = (
            context.trace_id
        )

    if (
        context.parent_request_id
    ):
        enriched[
            "parent_request_id"
        ] = (
            context.parent_request_id
        )

    return enriched