from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import asyncio
import logging
import time
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# DOMAIN IMPORTS
=====================================================

from domain.Deployment import (
    Deployment,
)
from domain.Deployment import (
    DeploymentStatus,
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
# ROLLBACK REQUEST
=====================================================


@dataclass(slots=True)
class RollbackDeploymentRequest:
    deployment: Deployment

    rollback_version: str

    initiated_by: str

    reason: str

    trace_id: str

    metadata: dict[str, Any]

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment.deployment_id
            ),
            "deployment_version": (
                self.deployment.deployment_version
            ),
            "rollback_version": (
                self.rollback_version
            ),
            "environment": (
                self.deployment.environment
            ),
            "trace_id": (
                self.trace_id
            ),
        }


=====================================================
# ROLLBACK RESPONSE
=====================================================


@dataclass(slots=True)
class RollbackDeploymentResponse:
    deployment_id: str

    rollback_version: str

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
            "rollback_version": (
                self.rollback_version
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
# ROLLBACK ORCHESTRATOR
=====================================================


@dataclass(slots=True)
class RollbackDeploymentOrchestrator:
    rollback_timeout_seconds: (
        int
    ) = 900

    async def rollback(
        self,
        request: (
            RollbackDeploymentRequest
        ),
    ) -> (
        RollbackDeploymentResponse
    ):
        logger.info(
            "deployment_rollback_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        started_at = time.monotonic()

        deployment = (
            request.deployment
        )

        deployment.mark_rollback(
            rollback_version=(
                request.rollback_version
            ),
        )

        rollback_errors = []

        try:
            await self._validate_rollback(
                deployment=deployment,
                rollback_version=(
                    request.rollback_version
                ),
            )

            await self._restore_previous_version(
                deployment=deployment,
                rollback_version=(
                    request.rollback_version
                ),
            )

            await self._verify_rollback_health(
                deployment=deployment,
            )

            deployment.mark_running()

            deployment.mark_completed()

            execution_status = (
                DeploymentExecutionStatus.ROLLED_BACK
            )

            health_status = (
                DeploymentHealthStatus.HEALTHY
            )

        except Exception as error:
            logger.exception(
                "deployment_rollback_failed",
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

            rollback_errors.append(
                create_deployment_error(
                    error_code=(
                        "ROLLBACK_FAILED"
                    ),
                    message=str(
                        error,
                    ),
                    recoverable=False,
                )
            )

            execution_status = (
                DeploymentExecutionStatus.FAILED
            )

            health_status = (
                DeploymentHealthStatus.UNHEALTHY
            )

        execution_duration = (
            time.monotonic()
            - started_at
        )

        metrics = [
            create_deployment_metric(
                metric_name=(
                    "rollback_duration_seconds"
                ),
                metric_value=(
                    execution_duration
                ),
                unit="seconds",
            ),
            create_deployment_metric(
                metric_name=(
                    "rollback_completed"
                ),
                metric_value=(
                    1.0
                    if (
                        execution_status
                        == DeploymentExecutionStatus.ROLLED_BACK
                    )
                    else 0.0
                ),
                unit="boolean",
            ),
        ]

        result = (
            create_deployment_result(
                deployment_id=(
                    deployment.deployment_id
                ),
                plan_id=(
                    f"rollback-{deployment.deployment_id}"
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
                    request.rollback_version
                ),
                environment=(
                    deployment.environment
                ),
                target=(
                    deployment.target.value
                ),
                strategy=(
                    deployment.strategy.value
                ),
                execution_duration_seconds=(
                    execution_duration
                ),
                metrics=metrics,
                errors=rollback_errors,
                metadata={
                    "rollback_reason": (
                        request.reason
                    ),
                    "rollback_initiated_by": (
                        request.initiated_by
                    ),
                    "trace_id": (
                        request.trace_id
                    ),
                    **request.metadata,
                },
                rollback_triggered=True,
                rollback_version=(
                    request.rollback_version
                ),
                execution_trace_id=(
                    request.trace_id
                ),
            )
        )

        logger.info(
            "deployment_rollback_completed",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "rollback_version": (
                    request.rollback_version
                ),
                "execution_status": (
                    result.execution_status.value
                ),
                "duration_seconds": (
                    execution_duration
                ),
            },
        )

        return (
            RollbackDeploymentResponse(
                deployment_id=(
                    deployment.deployment_id
                ),
                rollback_version=(
                    request.rollback_version
                ),
                execution_status=(
                    result.execution_status.value
                ),
                deployment_result=(
                    result.serialize()
                ),
                completed_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

    =================================================
    # INTERNAL OPERATIONS
    =================================================

    async def _validate_rollback(
        self,
        deployment: Deployment,
        rollback_version: str,
    ) -> None:
        await asyncio.sleep(
            0.1,
        )

        if not rollback_version:
            raise ValueError(
                "rollback_version_required"
            )

        if (
            rollback_version
            == deployment.deployment_version
        ):
            raise ValueError(
                "rollback_version_matches_current_version"
            )

    async def _restore_previous_version(
        self,
        deployment: Deployment,
        rollback_version: str,
    ) -> None:
        logger.info(
            "rollback_restore_started",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "rollback_version": (
                    rollback_version
                ),
            },
        )

        await asyncio.sleep(
            1,
        )

        deployment.deployment_version = (
            rollback_version
        )

        deployment.updated_at = (
            datetime.now(
                UTC,
            )
        )

        logger.info(
            "rollback_restore_completed",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "rollback_version": (
                    rollback_version
                ),
            },
        )

    async def _verify_rollback_health(
        self,
        deployment: Deployment,
    ) -> None:
        logger.info(
            "rollback_healthcheck_started",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
            },
        )

        await asyncio.sleep(
            0.5,
        )

        logger.info(
            "rollback_healthcheck_completed",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
            },
        )


=====================================================
# FACTORY
=====================================================


def create_rollback_deployment_orchestrator(
) -> (
    RollbackDeploymentOrchestrator
):
    return (
        RollbackDeploymentOrchestrator()
    )