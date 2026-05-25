"""
=========================================================
CORS Middleware Configuration
=========================================================
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from fastapi import FastAPI
from starlette.middleware.cors import (
    CORSMiddleware,
)


@dataclass(slots=True)
class CORSConfig:
    """
    =====================================================
    CORS Configuration
    =====================================================
    """

    allow_origins: list[str]

    allow_methods: list[str]

    allow_headers: list[str]

    expose_headers: list[str]

    allow_credentials: bool = True

    max_age: int = 600


class CORSConfigurator:
    """
    =====================================================
    CORS Middleware Configurator
    =====================================================
    """

    DEFAULT_METHODS = [
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ]

    DEFAULT_HEADERS = [
        "Authorization",
        "Content-Type",
        "Accept",
        "Origin",
        "X-Requested-With",
        "X-Correlation-ID",
        "X-Request-ID",
    ]

    DEFAULT_EXPOSE_HEADERS = [
        "X-Correlation-ID",
        "X-Request-ID",
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
        "X-RateLimit-Reset",
    ]

    def __init__(
        self,
        app: FastAPI,
    ) -> None:
        self._app = app

    """
    =====================================================
    Public API
    =====================================================
    """

    def configure(
        self,
        *,
        allow_origins: (
            Sequence[str]
            | None
        ) = None,
        allow_methods: (
            Sequence[str]
            | None
        ) = None,
        allow_headers: (
            Sequence[str]
            | None
        ) = None,
        expose_headers: (
            Sequence[str]
            | None
        ) = None,
        allow_credentials: bool = True,
        max_age: int = 600,
    ) -> None:
        """
        Configure CORS middleware.
        """

        config = CORSConfig(
            allow_origins=list(
                allow_origins
                or ["*"]
            ),
            allow_methods=list(
                allow_methods
                or self.DEFAULT_METHODS
            ),
            allow_headers=list(
                allow_headers
                or self.DEFAULT_HEADERS
            ),
            expose_headers=list(
                expose_headers
                or self.DEFAULT_EXPOSE_HEADERS
            ),
            allow_credentials=(
                allow_credentials
            ),
            max_age=max_age,
        )

        self._validate(config)

        self._app.add_middleware(
            CORSMiddleware,
            allow_origins=(
                config.allow_origins
            ),
            allow_methods=(
                config.allow_methods
            ),
            allow_headers=(
                config.allow_headers
            ),
            expose_headers=(
                config.expose_headers
            ),
            allow_credentials=(
                config.allow_credentials
            ),
            max_age=config.max_age,
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    def _validate(
        self,
        config: CORSConfig,
    ) -> None:
        """
        Validate CORS configuration.
        """

        if not (
            config.allow_origins
        ):
            raise ValueError(
                "At least one allowed origin is required"
            )

        wildcard_origin = (
            "*" in config.allow_origins
        )

        if (
            wildcard_origin
            and config.allow_credentials
        ):
            raise ValueError(
                "Wildcard origins cannot be used "
                "with allow_credentials=True"
            )

        if not (
            config.allow_methods
        ):
            raise ValueError(
                "At least one HTTP method is required"
            )

        if not (
            config.allow_headers
        ):
            raise ValueError(
                "At least one allowed header is required"
            )

        if config.max_age < 0:
            raise ValueError(
                "max_age must be non-negative"
            )


def setup_cors(
    app: FastAPI,
    *,
    environment: str = (
        "development"
    ),
    frontend_url: str | None = None,
    additional_origins: (
        Sequence[str]
        | None
    ) = None,
) -> None:
    """
    =====================================================
    Setup Default CORS Configuration
    =====================================================
    """

    origins: list[str] = []

    if environment.lower() == (
        "development"
    ):
        origins.extend(
            [
                "http://localhost:3000",
                "http://localhost:5173",
                "http://127.0.0.1:3000",
                "http://127.0.0.1:5173",
            ]
        )

    if frontend_url:
        origins.append(
            frontend_url.rstrip(
                "/"
            )
        )

    if additional_origins:
        origins.extend(
            origin.rstrip("/")
            for origin in (
                additional_origins
            )
        )

    normalized_origins = list(
        dict.fromkeys(origins)
    )

    configurator = (
        CORSConfigurator(app)
    )

    configurator.configure(
        allow_origins=(
            normalized_origins
            or ["http://localhost:3000"]
        ),
        allow_credentials=True,
    )


def build_cors_config_from_env(
    env: dict[str, Any],
) -> CORSConfig:
    """
    =====================================================
    Build CORS Config From Environment
    =====================================================
    """

    origins = (
        env.get(
            "CORS_ALLOW_ORIGINS",
            "",
        )
        .strip()
    )

    methods = (
        env.get(
            "CORS_ALLOW_METHODS",
            "",
        )
        .strip()
    )

    headers = (
        env.get(
            "CORS_ALLOW_HEADERS",
            "",
        )
        .strip()
    )

    expose_headers = (
        env.get(
            "CORS_EXPOSE_HEADERS",
            "",
        )
        .strip()
    )

    return CORSConfig(
        allow_origins=(
            [
                item.strip()
                for item in origins.split(
                    ","
                )
                if item.strip()
            ]
            or [
                "http://localhost:3000"
            ]
        ),
        allow_methods=(
            [
                item.strip().upper()
                for item in methods.split(
                    ","
                )
                if item.strip()
            ]
            or CORSConfigurator.DEFAULT_METHODS
        ),
        allow_headers=(
            [
                item.strip()
                for item in headers.split(
                    ","
                )
                if item.strip()
            ]
            or CORSConfigurator.DEFAULT_HEADERS
        ),
        expose_headers=(
            [
                item.strip()
                for item in expose_headers.split(
                    ","
                )
                if item.strip()
            ]
            or CORSConfigurator.DEFAULT_EXPOSE_HEADERS
        ),
        allow_credentials=(
            str(
                env.get(
                    "CORS_ALLOW_CREDENTIALS",
                    "true",
                )
            ).lower()
            == "true"
        ),
        max_age=int(
            env.get(
                "CORS_MAX_AGE",
                600,
            )
        ),
    )