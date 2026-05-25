"""
=========================================================
Authentication Dependencies
=========================================================
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from fastapi import Depends
from fastapi import HTTPException
from fastapi import Request
from fastapi import status
from jose import JWTError
from jose import jwt

from autocto_api_gateway.config import (
    Settings,
)
from autocto_api_gateway.src.interfaces.middleware.auth import (
    AuthenticatedUser,
)
from autocto_api_gateway.src.interfaces.middleware.auth import (
    get_authenticated_user,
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
JWT Helpers
=========================================================
"""


def decode_access_token(
    token: str,
) -> dict[str, Any]:
    """
    Decode JWT access token.
    """

    settings = (
        get_settings()
    )

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[
                settings.JWT_ALGORITHM
            ],
            audience=getattr(
                settings,
                "JWT_AUDIENCE",
                None,
            ),
            issuer=getattr(
                settings,
                "JWT_ISSUER",
                None,
            ),
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_aud": bool(
                    getattr(
                        settings,
                        "JWT_AUDIENCE",
                        None,
                    )
                ),
                "verify_iss": bool(
                    getattr(
                        settings,
                        "JWT_ISSUER",
                        None,
                    )
                ),
            },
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

    return payload


"""
=========================================================
Current User
=========================================================
"""


async def get_current_user(
    request: Request,
) -> AuthenticatedUser:
    """
    Resolve authenticated user.
    """

    return get_authenticated_user(
        request
    )


async def get_current_user_id(
    user: AuthenticatedUser = Depends(
        get_current_user
    ),
) -> str:
    """
    Resolve authenticated user ID.
    """

    return user.id


"""
=========================================================
Permission Guards
=========================================================
"""


def require_roles(
    *roles: str,
):
    """
    Require one of the provided roles.
    """

    async def dependency(
        user: AuthenticatedUser = Depends(
            get_current_user
        ),
    ) -> AuthenticatedUser:
        has_role = any(
            role in user.roles
            for role in roles
        )

        if not has_role:
            raise HTTPException(
                status_code=(
                    status.HTTP_403_FORBIDDEN
                ),
                detail=(
                    "Required role missing"
                ),
            )

        return user

    return dependency


def require_permissions(
    *permissions: str,
):
    """
    Require all permissions.
    """

    async def dependency(
        user: AuthenticatedUser = Depends(
            get_current_user
        ),
    ) -> AuthenticatedUser:
        missing = [
            permission
            for permission in (
                permissions
            )
            if (
                permission
                not in user.permissions
            )
        ]

        if missing:
            raise HTTPException(
                status_code=(
                    status.HTTP_403_FORBIDDEN
                ),
                detail=(
                    "Missing permissions: "
                    + ", ".join(
                        missing
                    )
                ),
            )

        return user

    return dependency


"""
=========================================================
Organization Guards
=========================================================
"""


async def require_same_organization(
    organization_id: str,
    user: AuthenticatedUser = Depends(
        get_current_user
    ),
) -> AuthenticatedUser:
    """
    Ensure organization access.
    """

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


"""
=========================================================
Internal API Key
=========================================================
"""


async def verify_internal_api_key(
    request: Request,
) -> bool:
    """
    Verify internal API key.
    """

    settings = (
        get_settings()
    )

    provided = request.headers.get(
        "X-Internal-API-Key"
    )

    expected = getattr(
        settings,
        "INTERNAL_API_KEY",
        None,
    )

    if (
        not expected
        or provided != expected
    ):
        raise HTTPException(
            status_code=(
                status.HTTP_401_UNAUTHORIZED
            ),
            detail=(
                "Invalid internal API key"
            ),
        )

    return True


"""
=========================================================
Service Accounts
=========================================================
"""


async def require_service_account(
    user: AuthenticatedUser = Depends(
        get_current_user
    ),
) -> AuthenticatedUser:
    """
    Ensure authenticated identity is a service account.
    """

    is_service_account = (
        "service"
        in user.roles
        or user.metadata.get(
            "service_account",
            False,
        )
    )

    if not is_service_account:
        raise HTTPException(
            status_code=(
                status.HTTP_403_FORBIDDEN
            ),
            detail=(
                "Service account required"
            ),
        )

    return user


"""
=========================================================
Optional Authentication
=========================================================
"""


async def get_optional_user(
    request: Request,
) -> (
    AuthenticatedUser
    | None
):
    """
    Resolve optional authenticated user.
    """

    return getattr(
        request.state,
        "user",
        None,
    )