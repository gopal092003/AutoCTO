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
# VERCEL DEPLOYMENT REQUEST
=====================================================


@dataclass(slots=True)
class VercelDeploymentRequest:
    deployment: Deployment

    project_name: str

    access_token: str

    team_id: str | None = None

    environment_variables: (
        dict[str, str]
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
            "project_name": (
                self.project_name
            ),
            "environment": (
                self.deployment.environment
            ),
        }


=====================================================
# VERCEL DEPLOYMENT RESPONSE
=====================================================


@dataclass(slots=True)
class VercelDeploymentResponse:
    deployment_id: str

    vercel_deployment_id: str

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
            "vercel_deployment_id": (
                self.vercel_deployment_id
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
# VERCEL ADAPTER
=====================================================


@dataclass(slots=True)
class VercelAdapter:
    api_base_url: str = (
        "https://api.vercel.com"
    )

    timeout_seconds: int = 60

    async def deploy(
        self,
        request: (
            VercelDeploymentRequest
        ),
    ) -> (
        VercelDeploymentResponse
    ):
        logger.info(
            "vercel_deployment_started",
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
                payload = (
                    self._build_payload(
                        request=request,
                    )
                )

                response = (
                    await client.post(
                        (
                            f"{self.api_base_url}"
                            "/v13/deployments"
                        ),
                        headers=(
                            self._build_headers(
                                request.access_token,
                            )
                        ),
                        json=payload,
                    )
                )

                response.raise_for_status()

                response_payload = (
                    response.json()
                )

                vercel_deployment_id = (
                    response_payload[
                        "id"
                    ]
                )

                deployment_url = (
                    response_payload.get(
                        "url",
                        "",
                    )
                )

                await self._wait_for_ready_state(
                    client=client,
                    access_token=(
                        request.access_token
                    ),
                    deployment_id=(
                        vercel_deployment_id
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
                "vercel_deployment_failed",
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

            vercel_deployment_id = (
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
                        "VERCEL_DEPLOYMENT_FAILED"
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
                    "vercel_deployment_duration_seconds"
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
                    f"vercel-{deployment.deployment_id}"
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
                target="vercel",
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
                        "vercel"
                    ),
                    "project_name": (
                        request.project_name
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
            "vercel_deployment_completed",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "vercel_deployment_id": (
                    vercel_deployment_id
                ),
                "execution_status": (
                    result.execution_status.value
                ),
            },
        )

        return (
            VercelDeploymentResponse(
                deployment_id=(
                    deployment.deployment_id
                ),
                vercel_deployment_id=(
                    vercel_deployment_id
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
            VercelDeploymentRequest
        ),
    ) -> dict[str, Any]:
        payload = {
            "name": (
                request.project_name
            ),
            "project": (
                request.project_name
            ),
            "target": (
                request.deployment.environment
            ),
            "meta": {
                "deployment_id": (
                    request.deployment.deployment_id
                ),
                "project_id": (
                    request.deployment.project_id
                ),
                "tenant_id": (
                    request.deployment.tenant_id
                ),
            },
            "env": (
                request.environment_variables
                or {}
            ),
        }

        if request.team_id:
            payload["teamId"] = (
                request.team_id
            )

        return payload

    async def _wait_for_ready_state(
        self,
        client: httpx.AsyncClient,
        access_token: str,
        deployment_id: str,
    ) -> None:
        max_attempts = 30

        for _ in range(
            max_attempts,
        ):
            response = (
                await client.get(
                    (
                        f"{self.api_base_url}"
                        f"/v13/deployments/{deployment_id}"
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

            state = payload.get(
                "readyState",
            )

            if state == "READY":
                return

            if state == "ERROR":
                raise RuntimeError(
                    "vercel_deployment_entered_error_state"
                )

            await asyncio.sleep(
                2,
            )

        raise TimeoutError(
            "vercel_deployment_timeout"
        )


=====================================================
# FACTORY
=====================================================


def create_vercel_adapter(
) -> VercelAdapter:
    return VercelAdapter()