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
# RENDER DEPLOYMENT REQUEST
=====================================================


@dataclass(slots=True)
class RenderDeploymentRequest:
    deployment: Deployment

    service_id: str

    api_key: str

    environment_variables: (
        dict[str, str]
        | None
    ) = None

    clear_cache: bool = False

    metadata: dict[str, Any] | None = None

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment.deployment_id
            ),
            "service_id": (
                self.service_id
            ),
            "environment": (
                self.deployment.environment
            ),
        }


=====================================================
# RENDER DEPLOYMENT RESPONSE
=====================================================


@dataclass(slots=True)
class RenderDeploymentResponse:
    deployment_id: str

    render_deploy_id: str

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
            "render_deploy_id": (
                self.render_deploy_id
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
# RENDER ADAPTER
=====================================================


@dataclass(slots=True)
class RenderAdapter:
    api_base_url: str = (
        "https://api.render.com/v1"
    )

    timeout_seconds: int = 60

    async def deploy(
        self,
        request: (
            RenderDeploymentRequest
        ),
    ) -> (
        RenderDeploymentResponse
    ):
        logger.info(
            "render_deployment_started",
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
                deploy_payload = (
                    self._build_payload(
                        request=request,
                    )
                )

                response = (
                    await client.post(
                        (
                            f"{self.api_base_url}"
                            f"/services/{request.service_id}"
                            "/deploys"
                        ),
                        headers=(
                            self._build_headers(
                                request.api_key,
                            )
                        ),
                        json=deploy_payload,
                    )
                )

                response.raise_for_status()

                response_payload = (
                    response.json()
                )

                render_deploy_id = (
                    response_payload[
                        "id"
                    ]
                )

                deployment_url = (
                    response_payload.get(
                        "serviceDetails",
                        {},
                    ).get(
                        "url",
                        "",
                    )
                )

                await self._wait_for_live_state(
                    client=client,
                    api_key=(
                        request.api_key
                    ),
                    service_id=(
                        request.service_id
                    ),
                    deploy_id=(
                        render_deploy_id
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
                "render_deployment_failed",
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

            render_deploy_id = (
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
                        "RENDER_DEPLOYMENT_FAILED"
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
                    "render_deployment_duration_seconds"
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
                    f"render-{deployment.deployment_id}"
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
                target="render",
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
                        "render"
                    ),
                    "service_id": (
                        request.service_id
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
            "render_deployment_completed",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "render_deploy_id": (
                    render_deploy_id
                ),
                "execution_status": (
                    result.execution_status.value
                ),
            },
        )

        return (
            RenderDeploymentResponse(
                deployment_id=(
                    deployment.deployment_id
                ),
                render_deploy_id=(
                    render_deploy_id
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
        api_key: str,
    ) -> dict[str, str]:
        return {
            "Authorization": (
                f"Bearer {api_key}"
            ),
            "Content-Type": (
                "application/json"
            ),
        }

    def _build_payload(
        self,
        request: (
            RenderDeploymentRequest
        ),
    ) -> dict[str, Any]:
        payload = {
            "clearCache": (
                request.clear_cache
            ),
        }

        if (
            request.environment_variables
        ):
            payload["envVars"] = [
                {
                    "key": key,
                    "value": value,
                }
                for key, value in (
                    request.environment_variables.items()
                )
            ]

        return payload

    async def _wait_for_live_state(
        self,
        client: httpx.AsyncClient,
        api_key: str,
        service_id: str,
        deploy_id: str,
    ) -> None:
        max_attempts = 40

        for _ in range(
            max_attempts,
        ):
            response = (
                await client.get(
                    (
                        f"{self.api_base_url}"
                        f"/services/{service_id}"
                        f"/deploys/{deploy_id}"
                    ),
                    headers=(
                        self._build_headers(
                            api_key,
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

            if status == "live":
                return

            if status in {
                "build_failed",
                "update_failed",
                "canceled",
            }:
                raise RuntimeError(
                    (
                        "render_deployment_failed:"
                        f"{status}"
                    )
                )

            await asyncio.sleep(
                3,
            )

        raise TimeoutError(
            "render_deployment_timeout"
        )


=====================================================
# FACTORY
=====================================================


def create_render_adapter(
) -> RenderAdapter:
    return RenderAdapter()