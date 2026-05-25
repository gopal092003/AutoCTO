"""
=========================================================
Authentication Middleware
=========================================================
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

from fastapi import HTTPException
from fastapi import Request
from fastapi import status
from jose import JWTError
from jose import jwt
from starlette.middleware.base import (
    BaseHTTPMiddleware,
)
from starlette.responses import Response


logger = logging.getLogger(
    __name__
)


@dataclass(slots=True)
class AuthenticatedUser:
    """
    =====================================================
    Authenticated User Context
    =====================================================
    """

    id: str

    email: str

    organization_id: str | None

    roles: list[str]

    permissions: list[str]

    metadata: dict[str, Any]

    authenticated_at: datetime


class JWTAuthMiddleware(
    BaseHTTPMiddleware
):
    """
    =====================================================
    JWT Authentication Middleware
    =====================================================
    """

    PUBLIC_PATHS = {
        "/health",
        "/metrics",
        "/docs",
        "/openapi.json",
        "/redoc",
    }

    def __init__(
        self,
        app: Any,
        *,
        secret_key: str,
        algorithm: str = (
            "HS256"
        ),
        issuer: str | None = None,
        audience: str | None = None,
        header_name: str = (
            "Authorization"
        ),
        token_prefix: str = (
            "Bearer"
        ),
    ) -> None:
        super().__init__(app)

        self._secret_key = (
            secret_key
        )

        self._algorithm = (
            algorithm
        )

        self._issuer = issuer

        self._audience = audience

        self._header_name = (
            header_name
        )

        self._token_prefix = (
            token_prefix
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
        Authenticate request.
        """

        if self._is_public_path(
            request.url.path
        ):
            return await call_next(
                request
            )

        try:
            token = (
                self._extract_token(
                    request
                )
            )

            payload = (
                self._decode_token(
                    token
                )
            )

            user = (
                self._build_user(
                    payload
                )
            )

            request.state.user = (
                user
            )

            request.state.token_payload = (
                payload
            )

            logger.debug(
                "Request authenticated",
                extra={
                    "user_id": (
                        user.id
                    ),
                    "path": (
                        request.url.path
                    ),
                },
            )

            return await call_next(
                request
            )

        except HTTPException:
            raise

        except Exception as error:
            logger.exception(
                "Authentication middleware failure",
                exc_info=error,
            )

            raise HTTPException(
                status_code=(
                    status.HTTP_401_UNAUTHORIZED
                ),
                detail=(
                    "Authentication failed"
                ),
            ) from error

    """
    =====================================================
    Token Extraction
    =====================================================
    """

    def _extract_token(
        self,
        request: Request,
    ) -> str:
        """
        Extract bearer token.
        """

        authorization = (
            request.headers.get(
                self._header_name
            )
        )

        if not authorization:
            raise HTTPException(
                status_code=(
                    status.HTTP_401_UNAUTHORIZED
                ),
                detail=(
                    "Missing authorization header"
                ),
            )

        prefix = (
            f"{self._token_prefix} "
        )

        if not authorization.startswith(
            prefix
        ):
            raise HTTPException(
                status_code=(
                    status.HTTP_401_UNAUTHORIZED
                ),
                detail=(
                    "Invalid authorization scheme"
                ),
            )

        token = authorization[
            len(prefix) :
        ].strip()

        if not token:
            raise HTTPException(
                status_code=(
                    status.HTTP_401_UNAUTHORIZED
                ),
                detail=(
                    "Missing bearer token"
                ),
            )

        return token

    """
    =====================================================
    JWT Decoding
    =====================================================
    """

    def _decode_token(
        self,
        token: str,
    ) -> dict[str, Any]:
        """
        Decode JWT token.
        """

        options = {
            "verify_signature": True,
            "verify_exp": True,
            "verify_aud": bool(
                self._audience
            ),
            "verify_iss": bool(
                self._issuer
            ),
        }

        try:
            payload = jwt.decode(
                token,
                self._secret_key,
                algorithms=[
                    self._algorithm
                ],
                audience=(
                    self._audience
                ),
                issuer=(
                    self._issuer
                ),
                options=options,
            )

        except JWTError as error:
            raise HTTPException(
                status_code=(
                    status.HTTP_401_UNAUTHORIZED
                ),
                detail=(
                    "Invalid authentication token"
                ),
            ) from error

        subject = payload.get(
            "sub"
        )

        if not subject:
            raise HTTPException(
                status_code=(
                    status.HTTP_401_UNAUTHORIZED
                ),
                detail=(
                    "Token subject missing"
                ),
            )

        return payload

    """
    =====================================================
    User Mapping
    =====================================================
    """

    def _build_user(
        self,
        payload: dict[str, Any],
    ) -> AuthenticatedUser:
        """
        Build authenticated user.
        """

        return AuthenticatedUser(
            id=payload["sub"],
            email=payload.get(
                "email",
                "",
            ),
            organization_id=payload.get(
                "organization_id"
            ),
            roles=list(
                payload.get(
                    "roles",
                    [],
                )
            ),
            permissions=list(
                payload.get(
                    "permissions",
                    [],
                )
            ),
            metadata=dict(
                payload.get(
                    "metadata",
                    {},
                )
            ),
            authenticated_at=datetime.now(
                UTC
            ),
        )

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _is_public_path(
        self,
        path: str,
    ) -> bool:
        """
        Check public endpoint.
        """

        if path in self.PUBLIC_PATHS:
            return True

        return any(
            path.startswith(
                public_path
            )
            for public_path in (
                self.PUBLIC_PATHS
            )
        )


def get_authenticated_user(
    request: Request,
) -> AuthenticatedUser:
    """
    =====================================================
    Retrieve Authenticated User
    =====================================================
    """

    user = getattr(
        request.state,
        "user",
        None,
    )

    if not user:
        raise HTTPException(
            status_code=(
                status.HTTP_401_UNAUTHORIZED
            ),
            detail=(
                "Unauthenticated request"
            ),
        )

    return user


def require_role(
    *required_roles: str,
) -> Callable[..., Any]:
    """
    =====================================================
    Role Authorization Dependency
    =====================================================
    """

    async def dependency(
        request: Request,
    ) -> AuthenticatedUser:
        user = (
            get_authenticated_user(
                request
            )
        )

        has_role = any(
            role in user.roles
            for role in required_roles
        )

        if not has_role:
            raise HTTPException(
                status_code=(
                    status.HTTP_403_FORBIDDEN
                ),
                detail=(
                    "Insufficient role permissions"
                ),
            )

        return user

    return dependency


def require_permission(
    *required_permissions: str,
) -> Callable[..., Any]:
    """
    =====================================================
    Permission Authorization Dependency
    =====================================================
    """

    async def dependency(
        request: Request,
    ) -> AuthenticatedUser:
        user = (
            get_authenticated_user(
                request
            )
        )

        missing_permissions = [
            permission
            for permission in (
                required_permissions
            )
            if (
                permission
                not in user.permissions
            )
        ]

        if missing_permissions:
            raise HTTPException(
                status_code=(
                    status.HTTP_403_FORBIDDEN
                ),
                detail=(
                    "Missing permissions: "
                    + ", ".join(
                        missing_permissions
                    )
                ),
            )

        return user

    return dependency


def require_organization_access(
    organization_id: str,
) -> Callable[..., Any]:
    """
    =====================================================
    Organization Access Dependency
    =====================================================
    """

    async def dependency(
        request: Request,
    ) -> AuthenticatedUser:
        user = (
            get_authenticated_user(
                request
            )
        )

        if (
            user.organization_id
            != organization_id
        ):
            raise HTTPException(
                status_code=(
                    status.HTTP_403_FORBIDDEN
                ),
                detail=(
                    "Organization access denied"
                ),
            )

        return user

    return dependency