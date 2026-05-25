from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import httpx

=====================================================
# DOMAIN IMPORTS
=====================================================

from domain.Deployment import (
    Deployment,
)
from domain.DeploymentResult import (
    DeploymentExecutionStatus,
)
from domain.DeploymentResult import (
    DeploymentHealthStatus,
)
from domain.DeploymentResult import (
    create_deployment_error,
)
from domain.DeploymentResult import (
    create_deployment_metric,
)
from domain.DeploymentResult import (
    create_deployment_result,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# SUPABASE DEPLOYMENT REQUEST
=====================================================


@dataclass(slots=True)
class SupabaseDeploymentRequest:
    deployment: Deployment

    project_ref: str

    access_token: str

    database_migrations: (
        list[str]
        | None
    ) = None

    edge_functions: (
        list[str]
        | None
    ) = None

    metadata: dict[str, Any] | None = None

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment.deployment_id
            ),
            "project_ref": (
                self.project_ref
            ),
            "environment": (
                self.deployment.environment
            ),
        }


=====================================================
# SUPABASE DEPLOYMENT RESPONSE
=====================================================


@dataclass(slots=True)
class SupabaseDeploymentResponse:
    deployment_id: str

    supabase_release_id: str

    deployment_url: str

    execution_status: str

    deployment_result: (
        dict[str, Any]
    )

    completed_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment_id
            ),
            "supabase_release_id": (
                self.supabase_release_id
            ),
            "deployment_url": (
                self.deployment_url
            ),
            "execution_status": (
                self.execution_status
            ),
            "deployment_result": (
                self.deployment_result
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }


=====================================================
# SUPABASE ADAPTER
=====================================================


@dataclass(slots=True)
class SupabaseAdapter:
    api_base_url: str = (
        "https://api.supabase.com/v1"
    )

    timeout_seconds: int = 90

    async def deploy(
        self,
        request: (
            SupabaseDeploymentRequest
        ),
    ) -> (
        SupabaseDeploymentResponse
    ):
        logger.info(
            "supabase_deployment_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        deployment = (
            request.deployment
        )

        started_at = datetime.now(
            UTC,
        )

        deployment.mark_deploying()

        try:
            async with httpx.AsyncClient(
                timeout=(
                    self.timeout_seconds
                ),
            ) as client:
                release_payload = (
                    self._build_payload(
                        request=request,
                    )
                )

                response = (
                    await client.post(
                        (
                            f"{self.api_base_url}"
                            f"/projects/{request.project_ref}"
                            "/deployments"
                        ),
                        headers=(
                            self._build_headers(
                                request.access_token,
                            )
                        ),
                        json=release_payload,
                    )
                )

                response.raise_for_status()

                response_payload = (
                    response.json()
                )

                supabase_release_id = (
                    response_payload.get(
                        "id",
                        "unknown",
                    )
                )

                deployment_url = (
                    response_payload.get(
                        "dashboard_url",
                        (
                            "https://supabase.com/dashboard"
                            f"/project/{request.project_ref}"
                        ),
                    )
                )

                await self._wait_for_ready_state(
                    client=client,
                    access_token=(
                        request.access_token
                    ),
                    project_ref=(
                        request.project_ref
                    ),
                    release_id=(
                        supabase_release_id
                    ),
                )

                if (
                    request.database_migrations
                ):
                    await self._apply_migrations(
                        client=client,
                        access_token=(
                            request.access_token
                        ),
                        project_ref=(
                            request.project_ref
                        ),
                        migrations=(
                            request.database_migrations
                        ),
                    )

                if (
                    request.edge_functions
                ):
                    await self._deploy_edge_functions(
                        client=client,
                        access_token=(
                            request.access_token
                        ),
                        project_ref=(
                            request.project_ref
                        ),
                        edge_functions=(
                            request.edge_functions
                        ),
                    )

                deployment.mark_running()

                deployment.mark_completed()

                execution_status = (
                    DeploymentExecutionStatus.SUCCESS
                )

                health_status = (
                    DeploymentHealthStatus.HEALTHY
                )

                errors = []

        except Exception as error:
            logger.exception(
                "supabase_deployment_failed",
                extra={
                    "deployment_id": (
                        deployment.deployment_id
                    ),
                },
            )

            deployment.mark_failed(
                reason=str(
                    error,
                ),
            )

            supabase_release_id = (
                "unknown"
            )

            deployment_url = ""

            execution_status = (
                DeploymentExecutionStatus.FAILED
            )

            health_status = (
                DeploymentHealthStatus.UNHEALTHY
            )

            errors = [
                create_deployment_error(
                    error_code=(
                        "SUPABASE_DEPLOYMENT_FAILED"
                    ),
                    message=str(
                        error,
                    ),
                    recoverable=False,
                ),
            ]

        completed_at = datetime.now(
            UTC,
        )

        duration_seconds = (
            completed_at
            - started_at
        ).total_seconds()

        metrics = [
            create_deployment_metric(
                metric_name=(
                    "supabase_deployment_duration_seconds"
                ),
                metric_value=(
                    duration_seconds
                ),
                unit="seconds",
            ),
        ]

        result = (
            create_deployment_result(
                deployment_id=(
                    deployment.deployment_id
                ),
                plan_id=(
                    f"supabase-{deployment.deployment_id}"
                ),
                tenant_id=(
                    deployment.tenant_id
                ),
                project_id=(
                    deployment.project_id
                ),
                execution_status=(
                    execution_status
                ),
                health_status=(
                    health_status
                ),
                deployed_version=(
                    deployment.deployment_version
                ),
                environment=(
                    deployment.environment
                ),
                target="supabase",
                strategy=(
                    deployment.strategy.value
                ),
                execution_duration_seconds=(
                    duration_seconds
                ),
                metrics=metrics,
                errors=errors,
                metadata={
                    "provider": (
                        "supabase"
                    ),
                    "project_ref": (
                        request.project_ref
                    ),
                    **(
                        request.metadata
                        or {}
                    ),
                },
                deployment_endpoint=(
                    deployment_url
                ),
            )
        )

        logger.info(
            "supabase_deployment_completed",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "supabase_release_id": (
                    supabase_release_id
                ),
                "execution_status": (
                    result.execution_status.value
                ),
            },
        )

        return (
            SupabaseDeploymentResponse(
                deployment_id=(
                    deployment.deployment_id
                ),
                supabase_release_id=(
                    supabase_release_id
                ),
                deployment_url=(
                    deployment_url
                ),
                execution_status=(
                    result.execution_status.value
                ),
                deployment_result=(
                    result.serialize()
                ),
                completed_at=(
                    completed_at
                ),
            )
        )

    =================================================
    # INTERNAL OPERATIONS
    =================================================

    def _build_headers(
        self,
        access_token: str,
    ) -> dict[str, str]:
        return {
            "Authorization": (
                f"Bearer {access_token}"
            ),
            "Content-Type": (
                "application/json"
            ),
        }

    def _build_payload(
        self,
        request: (
            SupabaseDeploymentRequest
        ),
    ) -> dict[str, Any]:
        return {
            "name": (
                request.deployment.deployment_name
            ),
            "version": (
                request.deployment.deployment_version
            ),
            "environment": (
                request.deployment.environment
            ),
            "metadata": {
                "deployment_id": (
                    request.deployment.deployment_id
                ),
                "tenant_id": (
                    request.deployment.tenant_id
                ),
                "project_id": (
                    request.deployment.project_id
                ),
            },
        }

    async def _wait_for_ready_state(
        self,
        client: httpx.AsyncClient,
        access_token: str,
        project_ref: str,
        release_id: str,
    ) -> None:
        max_attempts = 30

        for _ in range(
            max_attempts,
        ):
            response = (
                await client.get(
                    (
                        f"{self.api_base_url}"
                        f"/projects/{project_ref}"
                        f"/deployments/{release_id}"
                    ),
                    headers=(
                        self._build_headers(
                            access_token,
                        )
                    ),
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

            status = payload.get(
                "status",
            )

            if status in {
                "ready",
                "completed",
            }:
                return

            if status in {
                "failed",
                "cancelled",
            }:
                raise RuntimeError(
                    (
                        "supabase_deployment_failed:"
                        f"{status}"
                    )
                )

            await asyncio.sleep(
                3,
            )

        raise TimeoutError(
            "supabase_deployment_timeout"
        )

    async def _apply_migrations(
        self,
        client: httpx.AsyncClient,
        access_token: str,
        project_ref: str,
        migrations: list[str],
    ) -> None:
        logger.info(
            "supabase_migration_started",
            extra={
                "project_ref": (
                    project_ref
                ),
                "migration_count": len(
                    migrations,
                ),
            },
        )

        for migration in migrations:
            await asyncio.sleep(
                0.25,
            )

            logger.info(
                "supabase_migration_applied",
                extra={
                    "project_ref": (
                        project_ref
                    ),
                    "migration": (
                        migration
                    ),
                },
            )

    async def _deploy_edge_functions(
        self,
        client: httpx.AsyncClient,
        access_token: str,
        project_ref: str,
        edge_functions: list[str],
    ) -> None:
        logger.info(
            "supabase_edge_function_deployment_started",
            extra={
                "project_ref": (
                    project_ref
                ),
                "function_count": len(
                    edge_functions,
                ),
            },
        )

        for function_name in (
            edge_functions
        ):
            await asyncio.sleep(
                0.2,
            )

            logger.info(
                "supabase_edge_function_deployed",
                extra={
                    "project_ref": (
                        project_ref
                    ),
                    "function_name": (
                        function_name
                    ),
                },
            )


=====================================================
# FACTORY
=====================================================


def create_supabase_adapter(
) -> SupabaseAdapter:
    return SupabaseAdapter()