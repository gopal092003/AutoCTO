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
from domain.Deployment import (
    DeploymentStrategy,
)
from domain.DeploymentPlan import (
    DeploymentPlan,
)
from domain.DeploymentPlan import (
    DeploymentPlanStatus,
)
from domain.DeploymentPlan import (
    DeploymentStep,
)
from domain.DeploymentPlan import (
    DeploymentStepStatus,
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
# DEPLOY PROJECT REQUEST
=====================================================


@dataclass(slots=True)
class DeployProjectRequest:
    deployment: Deployment

    deployment_plan: DeploymentPlan

    initiated_by: str

    trace_id: str

    metadata: dict[str, Any]

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment.deployment_id
            ),
            "deployment_name": (
                self.deployment.deployment_name
            ),
            "environment": (
                self.deployment.environment
            ),
            "strategy": (
                self.deployment.strategy.value
            ),
            "trace_id": (
                self.trace_id
            ),
        }


=====================================================
# DEPLOY PROJECT RESPONSE
=====================================================


@dataclass(slots=True)
class DeployProjectResponse:
    deployment_id: str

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
# DEPLOYMENT ORCHESTRATOR
=====================================================


@dataclass(slots=True)
class DeploymentOrchestrator:
    deployment_timeout_seconds: (
        int
    ) = 1800

    async def deploy(
        self,
        request: (
            DeployProjectRequest
        ),
    ) -> DeployProjectResponse:
        logger.info(
            "deployment_execution_started",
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

        deployment_plan = (
            request.deployment_plan
        )

        deployment.mark_validating()

        deployment_plan.mark_validating()

        validation_passed = (
            await self._validate_plan(
                deployment_plan,
            )
        )

        if not validation_passed:
            deployment.mark_failed(
                reason=(
                    "deployment_plan_validation_failed"
                ),
            )

            deployment_plan.mark_failed(
                reason=(
                    "deployment_plan_validation_failed"
                ),
            )

            result = (
                create_deployment_result(
                    deployment_id=(
                        deployment.deployment_id
                    ),
                    plan_id=(
                        deployment_plan.plan_id
                    ),
                    tenant_id=(
                        deployment.tenant_id
                    ),
                    project_id=(
                        deployment.project_id
                    ),
                    execution_status=(
                        DeploymentExecutionStatus.FAILED
                    ),
                    health_status=(
                        DeploymentHealthStatus.UNHEALTHY
                    ),
                    deployed_version=(
                        deployment.deployment_version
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
                        time.monotonic()
                        - started_at
                    ),
                    errors=[
                        create_deployment_error(
                            error_code=(
                                "PLAN_VALIDATION_FAILED"
                            ),
                            message=(
                                "Deployment plan validation failed"
                            ),
                        ),
                    ],
                    metadata={
                        "trace_id": (
                            request.trace_id
                        ),
                    },
                )
            )

            return (
                DeployProjectResponse(
                    deployment_id=(
                        deployment.deployment_id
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

        deployment.mark_approved()

        deployment_plan.mark_approved()

        deployment.mark_deploying()

        deployment_plan.mark_executing()

        execution_errors = []

        for step in sorted(
            deployment_plan.steps,
            key=lambda step: (
                step.order_index
            ),
        ):
            try:
                await self._execute_step(
                    deployment=deployment,
                    step=step,
                )

            except Exception as error:
                logger.exception(
                    "deployment_step_execution_failed",
                    extra={
                        "deployment_id": (
                            deployment.deployment_id
                        ),
                        "step_id": (
                            step.step_id
                        ),
                    },
                )

                step.mark_failed(
                    reason=str(
                        error,
                    ),
                )

                execution_errors.append(
                    create_deployment_error(
                        error_code=(
                            "STEP_EXECUTION_FAILED"
                        ),
                        message=str(
                            error,
                        ),
                        step_id=(
                            step.step_id
                        ),
                        recoverable=False,
                    )
                )

                deployment.mark_failed(
                    reason=str(
                        error,
                    ),
                )

                deployment_plan.mark_failed(
                    reason=str(
                        error,
                    ),
                )

                if (
                    deployment.strategy
                    == DeploymentStrategy.CANARY
                ):
                    deployment.mark_rollback(
                        rollback_version=(
                            deployment.rollback_version
                            or "previous"
                        ),
                    )

                break

        execution_duration = (
            time.monotonic()
            - started_at
        )

        if execution_errors:
            execution_status = (
                DeploymentExecutionStatus.FAILED
            )

            health_status = (
                DeploymentHealthStatus.UNHEALTHY
            )

        else:
            deployment.mark_running()

            deployment.mark_completed()

            deployment_plan.mark_completed()

            execution_status = (
                DeploymentExecutionStatus.SUCCESS
            )

            health_status = (
                DeploymentHealthStatus.HEALTHY
            )

        metrics = [
            create_deployment_metric(
                metric_name=(
                    "deployment_duration_seconds"
                ),
                metric_value=(
                    execution_duration
                ),
                unit="seconds",
            ),
            create_deployment_metric(
                metric_name=(
                    "deployment_steps_total"
                ),
                metric_value=float(
                    len(
                        deployment_plan.steps,
                    ),
                ),
                unit="count",
            ),
            create_deployment_metric(
                metric_name=(
                    "deployment_steps_completed"
                ),
                metric_value=float(
                    deployment_plan.completed_steps()
                ),
                unit="count",
            ),
            create_deployment_metric(
                metric_name=(
                    "deployment_progress_percentage"
                ),
                metric_value=(
                    deployment_plan.progress_percentage()
                ),
                unit="percentage",
            ),
        ]

        result = (
            create_deployment_result(
                deployment_id=(
                    deployment.deployment_id
                ),
                plan_id=(
                    deployment_plan.plan_id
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
                errors=execution_errors,
                metadata={
                    "trace_id": (
                        request.trace_id
                    ),
                    "initiated_by": (
                        request.initiated_by
                    ),
                    **request.metadata,
                },
                rollback_triggered=(
                    deployment.requires_rollback()
                ),
                rollback_version=(
                    deployment.rollback_version
                ),
                execution_trace_id=(
                    request.trace_id
                ),
            )
        )

        logger.info(
            "deployment_execution_completed",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "execution_status": (
                    result.execution_status.value
                ),
                "duration_seconds": (
                    execution_duration
                ),
            },
        )

        return DeployProjectResponse(
            deployment_id=(
                deployment.deployment_id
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

    =================================================
    # INTERNAL OPERATIONS
    =================================================

    async def _validate_plan(
        self,
        deployment_plan: (
            DeploymentPlan
        ),
    ) -> bool:
        await asyncio.sleep(
            0.05,
        )

        if not deployment_plan.steps:
            return False

        ordered_indexes = [
            step.order_index
            for step in (
                deployment_plan.steps
            )
        ]

        return ordered_indexes == sorted(
            ordered_indexes,
        )

    async def _execute_step(
        self,
        deployment: Deployment,
        step: DeploymentStep,
    ) -> None:
        logger.info(
            "deployment_step_execution_started",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "step_id": (
                    step.step_id
                ),
                "step_name": (
                    step.step_name
                ),
            },
        )

        step.mark_running()

        simulated_duration = (
            step.configuration.get(
                "duration_seconds",
                1,
            )
        )

        await asyncio.sleep(
            min(
                simulated_duration,
                5,
            ),
        )

        if step.configuration.get(
            "force_failure",
            False,
        ):
            raise RuntimeError(
                (
                    "forced_step_failure:"
                    f"{step.step_name}"
                )
            )

        if (
            deployment.strategy
            == DeploymentStrategy.CANARY
            and step.step_type.value
            == "traffic_shift"
        ):
            deployment.mark_canary()

        step.mark_succeeded()

        logger.info(
            "deployment_step_execution_completed",
            extra={
                "deployment_id": (
                    deployment.deployment_id
                ),
                "step_id": (
                    step.step_id
                ),
            },
        )


=====================================================
# FACTORY
=====================================================


def create_deployment_orchestrator(
) -> DeploymentOrchestrator:
    return DeploymentOrchestrator()