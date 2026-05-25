"""
=========================================================
AutoCTO API Gateway Configuration
=========================================================
"""

from functools import lru_cache
from typing import Literal

from pydantic import AnyHttpUrl
from pydantic import Field
from pydantic_settings import BaseSettings
from pydantic_settings import SettingsConfigDict


class Settings(BaseSettings):
    """
    =====================================================
    Application
    =====================================================
    """

    app_name: str = "autocto-api-gateway"

    environment: Literal[
        "development",
        "staging",
        "production",
        "test",
    ] = "development"

    debug: bool = True

    version: str = "0.1.0"

    api_prefix: str = "/api/v1"

    host: str = "0.0.0.0"

    port: int = 8000

    log_level: str = "INFO"

    secret_key: str = Field(
        default="change-me",
        min_length=16,
    )

    """
    =====================================================
    CORS
    =====================================================
    """

    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://localhost:5173",
        ]
    )

    cors_allow_credentials: bool = True

    cors_allow_methods: list[str] = Field(
        default_factory=lambda: [
            "*",
        ]
    )

    cors_allow_headers: list[str] = Field(
        default_factory=lambda: [
            "*",
        ]
    )

    """
    =====================================================
    Database
    =====================================================
    """

    database_url: str = (
        "postgresql+asyncpg://postgres:postgres@localhost:5432/autocto"
    )

    database_echo: bool = False

    database_pool_size: int = 20

    database_max_overflow: int = 40

    database_pool_timeout: int = 30

    database_pool_recycle: int = 1800

    """
    =====================================================
    Redis
    =====================================================
    """

    redis_url: str = (
        "redis://localhost:6379/0"
    )

    redis_max_connections: int = 50

    redis_socket_timeout: int = 5

    """
    =====================================================
    RabbitMQ
    =====================================================
    """

    rabbitmq_url: str = (
        "amqp://guest:guest@localhost:5672/"
    )

    """
    =====================================================
    JWT
    =====================================================
    """

    jwt_algorithm: str = "HS256"

    jwt_access_token_expire_minutes: int = 60

    jwt_refresh_token_expire_days: int = 30

    """
    =====================================================
    OpenAI
    =====================================================
    """

    openai_api_key: str | None = None

    openai_base_url: str | None = None

    openai_default_model: str = "gpt-4o"

    """
    =====================================================
    Anthropic
    =====================================================
    """

    anthropic_api_key: str | None = None

    anthropic_default_model: str = (
        "claude-3-7-sonnet"
    )

    """
    =====================================================
    Google AI
    =====================================================
    """

    google_api_key: str | None = None

    google_default_model: str = (
        "gemini-2.5-pro"
    )

    """
    =====================================================
    Observability
    =====================================================
    """

    sentry_dsn: str | None = None

    otlp_endpoint: str | None = None

    metrics_enabled: bool = True

    tracing_enabled: bool = True

    telemetry_service_name: str = (
        "autocto-api-gateway"
    )

    """
    =====================================================
    Rate Limiting
    =====================================================
    """

    rate_limit_enabled: bool = True

    rate_limit_requests_per_minute: int = 1000

    """
    =====================================================
    WebSockets
    =====================================================
    """

    websocket_enabled: bool = True

    websocket_ping_interval: int = 20

    websocket_ping_timeout: int = 20

    """
    =====================================================
    File Uploads
    =====================================================
    """

    upload_max_size_mb: int = 100

    upload_allowed_extensions: list[str] = Field(
        default_factory=lambda: [
            ".json",
            ".yaml",
            ".yml",
            ".txt",
            ".csv",
            ".pdf",
            ".png",
            ".jpg",
            ".jpeg",
        ]
    )

    """
    =====================================================
    Workflow Runtime
    =====================================================
    """

    workflow_max_execution_time_seconds: int = (
        60 * 60
    )

    workflow_default_retry_attempts: int = 3

    workflow_default_retry_delay_ms: int = 1000

    """
    =====================================================
    Agent Runtime
    =====================================================
    """

    agent_max_iterations: int = 20

    agent_max_tokens: int = 32768

    agent_timeout_seconds: int = 300

    """
    =====================================================
    Security
    =====================================================
    """

    enforce_https: bool = False

    trusted_hosts: list[str] = Field(
        default_factory=lambda: [
            "*",
        ]
    )

    enable_security_headers: bool = True

    """
    =====================================================
    Internal Services
    =====================================================
    """

    workflow_service_url: AnyHttpUrl | None = None

    agent_service_url: AnyHttpUrl | None = None

    deployment_service_url: AnyHttpUrl | None = None

    auth_service_url: AnyHttpUrl | None = None

    """
    =====================================================
    Feature Flags
    =====================================================
    """

    enable_agent_memory_v2: bool = False

    enable_realtime_collaboration: bool = False

    enable_cost_tracking: bool = True

    enable_audit_logs: bool = True

    """
    =====================================================
    Pydantic Settings
    =====================================================
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    """
    =====================================================
    Computed Helpers
    =====================================================
    """

    @property
    def is_production(self) -> bool:
        return (
            self.environment
            == "production"
        )

    @property
    def is_development(self) -> bool:
        return (
            self.environment
            == "development"
        )

    @property
    def is_staging(self) -> bool:
        return (
            self.environment
            == "staging"
        )

    @property
    def docs_enabled(self) -> bool:
        return not self.is_production

    @property
    def redoc_enabled(self) -> bool:
        return not self.is_production

    @property
    def database_url_sync(self) -> str:
        return self.database_url.replace(
            "+asyncpg",
            "",
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate_environment(self) -> None:
        if (
            self.is_production
            and self.secret_key
            == "change-me"
        ):
            raise ValueError(
                "SECRET_KEY must be changed in production"
            )

        if (
            self.is_production
            and not self.sentry_dsn
        ):
            raise ValueError(
                "SENTRY_DSN is required in production"
            )

        if (
            self.is_production
            and self.debug
        ):
            raise ValueError(
                "DEBUG must be disabled in production"
            )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def safe_dict(self) -> dict:
        data = self.model_dump()

        sensitive_fields = {
            "secret_key",
            "openai_api_key",
            "anthropic_api_key",
            "google_api_key",
            "sentry_dsn",
            "database_url",
            "rabbitmq_url",
            "redis_url",
        }

        for field in sensitive_fields:
            if field in data and data[field]:
                data[field] = "***"

        return data


@lru_cache
def get_settings() -> Settings:
    """
    Cached settings instance.
    """

    settings = Settings()

    settings.validate_environment()

    return settings


settings = get_settings()