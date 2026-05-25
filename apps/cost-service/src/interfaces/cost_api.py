from __future__ import annotations

from decimal import Decimal
from typing import Any

import structlog
from fastapi import APIRouter
from fastapi import HTTPException
from fastapi import status

from src.application.enforce_budget import (
    BudgetEnforcementResult,
)
from src.application.enforce_budget import (
    BudgetEnforcer,
)
from src.application.enforce_budget import (
    create_budget_enforcer,
)
from src.application.generate_usage_report import (
    UsageReport,
)
from src.application.generate_usage_report import (
    UsageReportGenerator,
)
from src.application.generate_usage_report import (
    create_usage_report_generator,
)
from src.application.track_token_usage import (
    TokenUsageTracker,
)
from src.application.track_token_usage import (
    TokenUsageTrackingResult,
)
from src.application.track_token_usage import (
    create_token_usage_tracker,
)
from src.domain.Budget import Budget
from src.domain.Budget import BudgetPeriod
from src.domain.Budget import BudgetScope
from src.domain.Budget import create_budget
from src.domain.TokenUsage import ModelProvider
from src.domain.TokenUsage import TokenUsage
from src.domain.TokenUsage import UsageType
from src.domain.TokenUsage import create_token_usage
from src.infrastructure.billing_adapter import (
    BillingAdapter,
)
from src.infrastructure.billing_adapter import (
    BillingProvider,
)
from src.infrastructure.billing_adapter import (
    create_billing_adapter,
)
from src.infrastructure.usage_store import (
    UsageStore,
)
from src.infrastructure.usage_store import (
    create_usage_store,
)


logger = structlog.get_logger(__name__)


router = APIRouter(
    prefix="/cost",
    tags=["cost-service"],
)


usage_store: UsageStore = create_usage_store()

token_usage_tracker: TokenUsageTracker = (
    create_token_usage_tracker()
)

budget_enforcer: BudgetEnforcer = (
    create_budget_enforcer()
)

usage_report_generator: UsageReportGenerator = (
    create_usage_report_generator()
)

billing_adapter: BillingAdapter = (
    create_billing_adapter(
        provider=BillingProvider.INTERNAL,
    )
)

budgets: dict[str, Budget] = {}


@router.post(
    "/budgets",
    status_code=status.HTTP_201_CREATED,
)
async def create_budget_endpoint(
    payload: dict[str, Any],
) -> dict[str, Any]:

    logger.info(
        "Creating budget",
        extra={
            "scope": payload.get("scope"),
            "scope_reference_id": (
                payload.get(
                    "scope_reference_id",
                )
            ),
        },
    )

    try:

        budget = create_budget(
            scope=BudgetScope(
                payload["scope"],
            ),
            scope_reference_id=payload[
                "scope_reference_id"
            ],
            name=payload["name"],
            currency=payload[
                "currency"
            ],
            allocated_budget=Decimal(
                payload[
                    "allocated_budget"
                ]
            ),
            period=BudgetPeriod(
                payload["period"],
            ),
            warning_percentage=payload.get(
                "warning_percentage",
                75.0,
            ),
            critical_percentage=payload.get(
                "critical_percentage",
                90.0,
            ),
            suspend_on_exceed=payload.get(
                "suspend_on_exceed",
                False,
            ),
            tags=payload.get(
                "tags",
                {},
            ),
        )

        budgets[
            budget.budget_id
        ] = budget

        logger.info(
            "Budget created successfully",
            extra={
                "budget_id": (
                    budget.budget_id
                ),
                "scope": (
                    budget.scope.value
                ),
            },
        )

        return {
            "budget": budget.snapshot(),
        }

    except Exception as error:

        logger.info(
            "Budget creation failed",
            extra={
                "error": str(error),
            },
        )

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.post(
    "/usage/track",
    status_code=status.HTTP_201_CREATED,
)
async def track_usage_endpoint(
    payload: dict[str, Any],
) -> dict[str, Any]:

    logger.info(
        "Tracking token usage request received",
        extra={
            "organization_id": (
                payload.get(
                    "organization_id",
                )
            ),
            "project_id": (
                payload.get(
                    "project_id",
                )
            ),
        },
    )

    budget_id = payload.get(
        "budget_id",
    )

    budget = budgets.get(
        budget_id,
    )

    if budget is None:

        raise HTTPException(
            status_code=404,
            detail="Budget not found",
        )

    try:

        token_usage: TokenUsage = (
            create_token_usage(
                organization_id=payload[
                    "organization_id"
                ],
                project_id=payload[
                    "project_id"
                ],
                tenant_id=payload[
                    "tenant_id"
                ],
                workflow_id=payload[
                    "workflow_id"
                ],
                execution_id=payload[
                    "execution_id"
                ],
                agent_id=payload[
                    "agent_id"
                ],
                provider=ModelProvider(
                    payload["provider"]
                ),
                model_name=payload[
                    "model_name"
                ],
                usage_type=UsageType(
                    payload[
                        "usage_type"
                    ]
                ),
                prompt_tokens=payload[
                    "prompt_tokens"
                ],
                completion_tokens=payload[
                    "completion_tokens"
                ],
                cached_tokens=payload.get(
                    "cached_tokens",
                    0,
                ),
                input_cost=Decimal(
                    payload[
                        "input_cost"
                    ]
                ),
                output_cost=Decimal(
                    payload[
                        "output_cost"
                    ]
                ),
                currency=payload[
                    "currency"
                ],
                request_latency_ms=payload[
                    "request_latency_ms"
                ],
                region=payload[
                    "region"
                ],
                metadata=payload.get(
                    "metadata",
                    {},
                ),
                tags=payload.get(
                    "tags",
                    {},
                ),
            )
        )

        await usage_store.store_usage(
            token_usage=token_usage,
        )

        tracking_result: (
            TokenUsageTrackingResult
        ) = await (
            token_usage_tracker.track_usage(
                token_usage=token_usage,
                budget=budget,
            )
        )

        logger.info(
            "Token usage tracked successfully",
            extra={
                "usage_id": (
                    token_usage.usage_id
                ),
                "budget_id": budget_id,
            },
        )

        return {
            "tracking_result": (
                tracking_result.snapshot()
            ),
            "token_usage": (
                token_usage.snapshot()
            ),
        }

    except Exception as error:

        logger.info(
            "Token usage tracking failed",
            extra={
                "budget_id": budget_id,
                "error": str(error),
            },
        )

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.post(
    "/budgets/{budget_id}/enforce",
)
async def enforce_budget_endpoint(
    budget_id: str,
) -> dict[str, Any]:

    logger.info(
        "Budget enforcement requested",
        extra={
            "budget_id": budget_id,
        },
    )

    budget = budgets.get(
        budget_id,
    )

    if budget is None:

        raise HTTPException(
            status_code=404,
            detail="Budget not found",
        )

    try:

        enforcement_result: (
            BudgetEnforcementResult
        ) = await (
            budget_enforcer.enforce_budget(
                budget=budget,
            )
        )

        logger.info(
            "Budget enforcement completed",
            extra={
                "budget_id": budget_id,
                "budget_status": (
                    budget.status.value
                ),
            },
        )

        return {
            "enforcement_result": (
                enforcement_result.snapshot()
            ),
            "budget": budget.snapshot(),
        }

    except Exception as error:

        logger.info(
            "Budget enforcement failed",
            extra={
                "budget_id": budget_id,
                "error": str(error),
            },
        )

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.get(
    "/reports/{organization_id}",
)
async def generate_usage_report_endpoint(
    organization_id: str,
) -> dict[str, Any]:

    logger.info(
        "Usage report generation requested",
        extra={
            "organization_id": (
                organization_id
            ),
        },
    )

    try:

        organization_usage = (
            await usage_store
            .list_usage_by_organization(
                organization_id=(
                    organization_id
                ),
            )
        )

        matching_budget: Budget | None = (
            None
        )

        for budget in budgets.values():

            if (
                budget.scope_reference_id
                == organization_id
            ):

                matching_budget = budget

                break

        if matching_budget is None:

            raise HTTPException(
                status_code=404,
                detail=(
                    "Organization budget not found"
                ),
            )

        usage_report: UsageReport = (
            await (
                usage_report_generator
                .generate_report(
                    organization_id=(
                        organization_id
                    ),
                    token_usages=(
                        organization_usage
                    ),
                    budget=matching_budget,
                )
            )
        )

        logger.info(
            "Usage report generated successfully",
            extra={
                "organization_id": (
                    organization_id
                ),
                "report_id": (
                    usage_report.report_id
                ),
            },
        )

        return {
            "usage_report": (
                usage_report.snapshot()
            ),
        }

    except HTTPException:

        raise

    except Exception as error:

        logger.info(
            "Usage report generation failed",
            extra={
                "organization_id": (
                    organization_id
                ),
                "error": str(error),
            },
        )

        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error


@router.get(
    "/usage/{usage_id}",
)
async def get_usage_endpoint(
    usage_id: str,
) -> dict[str, Any]:

    logger.info(
        "Fetching token usage",
        extra={
            "usage_id": usage_id,
        },
    )

    token_usage = (
        await usage_store.get_usage(
            usage_id=usage_id,
        )
    )

    if token_usage is None:

        raise HTTPException(
            status_code=404,
            detail="Usage record not found",
        )

    return {
        "token_usage": (
            token_usage.snapshot()
        ),
    }


@router.get(
    "/metrics",
)
async def get_metrics_endpoint(
) -> dict[str, Any]:

    logger.info(
        "Fetching cost service metrics",
        extra={},
    )

    return {
        "usage_store": (
            usage_store.metrics()
            .snapshot()
        ),
        "token_usage_tracker": (
            token_usage_tracker.metrics()
        ),
        "budget_enforcer": (
            budget_enforcer.metrics()
        ),
        "usage_report_generator": (
            usage_report_generator.metrics()
        ),
        "billing_adapter": (
            billing_adapter.metrics()
            .snapshot()
        ),
        "budget_count": len(
            budgets,
        ),
    }


@router.get(
    "/health",
)
async def healthcheck_endpoint(
) -> dict[str, str]:

    return {
        "status": "healthy",
        "service": "cost-service",
    }