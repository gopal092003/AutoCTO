from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

=====================================================
# LOCAL IMPORTS
=====================================================

from scanners.code_scanner import CodeScanner
from scanners.code_scanner import create_code_scanner
from scanners.dependency_auditor import (
    DependencyAuditor,
)
from scanners.dependency_auditor import (
    create_dependency_auditor,
)
from scanners.sbom_generator import (
    SBOMGenerator,
)
from scanners.sbom_generator import (
    create_sbom_generator,
)
from scanners.secret_detector import (
    SecretDetector,
)
from scanners.secret_detector import (
    create_secret_detector,
)
from validators.command_validator import (
    CommandValidator,
)
from validators.command_validator import (
    create_command_validator,
)
from validators.deployment_validator import (
    DeploymentValidator,
)
from validators.deployment_validator import (
    create_deployment_validator,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
)

=====================================================
# SETTINGS
=====================================================


@dataclass(slots=True)
class SecurityServiceSettings:
    host: str = "0.0.0.0"

    port: int = 8094

    service_name: str = (
        "security-service"
    )

    command_blocklist_file: str = (
        "blocklist/commands.yaml"
    )

    pattern_blocklist_file: str = (
        "blocklist/patterns.yaml"
    )

    diagnostics_enabled: bool = True

    def serialize_settings(
        self,
    ) -> dict[str, Any]:
        return {
            "host": self.host,
            "port": self.port,
            "service_name": (
                self.service_name
            ),
            "command_blocklist_file": (
                self.command_blocklist_file
            ),
            "pattern_blocklist_file": (
                self.pattern_blocklist_file
            ),
            "diagnostics_enabled": (
                self.diagnostics_enabled
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return (
            self.serialize_settings()
        )


=====================================================
# RUNTIME
=====================================================


@dataclass(slots=True)
class SecurityRuntime:
    settings: (
        SecurityServiceSettings
    )

    code_scanner: CodeScanner

    secret_detector: SecretDetector

    dependency_auditor: (
        DependencyAuditor
    )

    sbom_generator: SBOMGenerator

    command_validator: (
        CommandValidator
    )

    deployment_validator: (
        DeploymentValidator
    )

    started_at: datetime

    async def startup(
        self,
    ) -> None:
        logger.info(
            "security_runtime_startup",
            extra={
                "settings": (
                    self.settings.snapshot()
                ),
            },
        )

        await self.command_validator.load_rules_from_yaml(
            file_path=(
                self.settings.command_blocklist_file
            ),
        )

        logger.info(
            "security_runtime_started",
        )

    async def shutdown(
        self,
    ) -> None:
        logger.info(
            "security_runtime_shutdown",
        )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                self.settings.service_name
            ),
            "started_at": (
                self.started_at.isoformat()
            ),
            "code_scanner": (
                await self.code_scanner.snapshot()
            ),
            "secret_detector": (
                await self.secret_detector.snapshot()
            ),
            "dependency_auditor": (
                await self.dependency_auditor.snapshot()
            ),
            "sbom_generator": (
                await self.sbom_generator.snapshot()
            ),
            "command_validator": (
                await self.command_validator.snapshot()
            ),
            "deployment_validator": (
                await self.deployment_validator.snapshot()
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# GLOBAL RUNTIME
=====================================================

runtime: SecurityRuntime | None = None

=====================================================
# FACTORIES
=====================================================


def create_settings(
) -> SecurityServiceSettings:
    return (
        SecurityServiceSettings()
    )


def create_runtime(
    settings: (
        SecurityServiceSettings
    ),
) -> SecurityRuntime:
    code_scanner = (
        create_code_scanner()
    )

    secret_detector = (
        create_secret_detector()
    )

    dependency_auditor = (
        create_dependency_auditor()
    )

    sbom_generator = (
        create_sbom_generator()
    )

    command_validator = (
        create_command_validator()
    )

    deployment_validator = (
        create_deployment_validator()
    )

    return SecurityRuntime(
        settings=settings,
        code_scanner=(
            code_scanner
        ),
        secret_detector=(
            secret_detector
        ),
        dependency_auditor=(
            dependency_auditor
        ),
        sbom_generator=(
            sbom_generator
        ),
        command_validator=(
            command_validator
        ),
        deployment_validator=(
            deployment_validator
        ),
        started_at=datetime.now(
            UTC,
        ),
    )


=====================================================
# FASTAPI LIFESPAN
=====================================================


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    global runtime

    settings = create_settings()

    runtime = create_runtime(
        settings=settings,
    )

    await runtime.startup()

    yield

    if runtime is not None:
        await runtime.shutdown()


=====================================================
# FASTAPI APPLICATION
=====================================================

app = FastAPI(
    title=(
        "AutoCTO Security Service"
    ),
    version="0.1.0",
    lifespan=lifespan,
    default_response_class=(
        ORJSONResponse
    ),
)

=====================================================
# ROOT ENDPOINT
=====================================================


@app.get(
    "/",
)
async def root(
) -> dict[str, Any]:
    return {
        "service": (
            "autocto-security-service"
        ),
        "status": "running",
        "version": "0.1.0",
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# HEALTH ENDPOINT
=====================================================


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, Any]:
    global runtime

    runtime_available = (
        runtime is not None
    )

    return {
        "service": (
            "security-service"
        ),
        "status": (
            "healthy"
            if runtime_available
            else "unavailable"
        ),
        "runtime_available": (
            runtime_available
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# DIAGNOSTICS ENDPOINT
=====================================================


@app.get(
    "/v1/diagnostics",
)
async def diagnostics(
) -> dict[str, Any]:
    global runtime

    if runtime is None:
        return {
            "status": (
                "runtime_unavailable"
            ),
        }

    return await runtime.snapshot()


=====================================================
# POLICY ENDPOINTS
=====================================================


@app.get(
    "/v1/policies",
)
async def list_policies(
) -> dict[str, Any]:
    policy_directory = Path(
        "policies",
    )

    policy_files = []

    if policy_directory.exists():
        policy_files = [
            file_path.name
            for file_path in (
                policy_directory.glob(
                    "*.rego",
                )
            )
        ]

    return {
        "policy_count": len(
            policy_files,
        ),
        "policies": policy_files,
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# BLOCKLIST ENDPOINTS
=====================================================


@app.get(
    "/v1/blocklists",
)
async def list_blocklists(
) -> dict[str, Any]:
    blocklist_directory = Path(
        "blocklist",
    )

    blocklist_files = []

    if blocklist_directory.exists():
        blocklist_files = [
            file_path.name
            for file_path in (
                blocklist_directory.glob(
                    "*.yaml",
                )
            )
        ]

    return {
        "blocklist_count": len(
            blocklist_files,
        ),
        "blocklists": (
            blocklist_files
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# MAIN ENTRYPOINT
=====================================================


def main(
) -> None:
    import uvicorn

    settings = create_settings()

    logger.info(
        "starting_security_service",
        extra={
            "settings": (
                settings.snapshot()
            ),
        },
    )

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


if __name__ == "__main__":
    main()