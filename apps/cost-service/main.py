from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

import structlog
from fastapi import FastAPI

from billing.invoice_generator import (
    InvoiceGenerator,
)
from billing.invoice_generator import (
    create_invoice_generator,
)
from billing.stripe_adapter import (
    StripeBillingAdapter,
)
from billing.stripe_adapter import (
    create_stripe_billing_adapter,
)
from budget_limits.org_budgets import (
    OrganizationBudgetManager,
)
from budget_limits.org_budgets import (
    create_organization_budget_manager,
)
from budget_limits.project_budgets import (
    ProjectBudgetManager,
)
from budget_limits.project_budgets import (
    create_project_budget_manager,
)
from quotas.quota_enforcer import (
    QuotaEnforcer,
)
from quotas.quota_enforcer import (
    create_quota_enforcer,
)
from src.interfaces.cost_api import (
    router as cost_router,
)
from token_tracking.aggregator import (
    TokenUsageAggregator,
)
from token_tracking.aggregator import (
    create_token_usage_aggregator,
)
from token_tracking.tracker import (
    TokenTracker,
)
from token_tracking.tracker import (
    create_token_tracker,
)
from usage_metering.metering_engine import (
    MeteringEngine,
)
from usage_metering.metering_engine import (
    create_metering_engine,
)
from usage_metering.metering_store import (
    MeteringStore,
)
from usage_metering.metering_store import (
    create_metering_store,
)


logger = structlog.get_logger(__name__)


BASE_PATH = Path(
    __file__,
).resolve().parent

MODEL_PRICING_PATH = (
    BASE_PATH
    / "token-tracking"
    / "model_pricing.yaml"
)

ALERT_THRESHOLDS_PATH = (
    BASE_PATH
    / "budget-limits"
    / "alert_thresholds.yaml"
)

QUOTA_DEFINITIONS_PATH = (
    BASE_PATH
    / "quotas"
    / "quota_definitions.yaml"
)


token_tracker: (
    TokenTracker
    | None
) = None

token_usage_aggregator: (
    TokenUsageAggregator
    | None
) = None

organization_budget_manager: (
    OrganizationBudgetManager
    | None
) = None

project_budget_manager: (
    ProjectBudgetManager
    | None
) = None

metering_store: (
    MeteringStore
    | None
) = None

metering_engine: (
    MeteringEngine
    | None
) = None

stripe_billing_adapter: (
    StripeBillingAdapter
    | None
) = None

invoice_generator: (
    InvoiceGenerator
    | None
) = None

quota_enforcer: (
    QuotaEnforcer
    | None
) = None


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:

    global token_tracker
    global token_usage_aggregator
    global organization_budget_manager
    global project_budget_manager
    global metering_store
    global metering_engine
    global stripe_billing_adapter
    global invoice_generator
    global quota_enforcer

    logger.info(
        "Starting cost service",
        extra={
            "service": "cost-service",
        },
    )

    token_tracker = (
        await create_token_tracker(
            pricing_config_path=(
                MODEL_PRICING_PATH
            ),
        )
    )

    token_usage_aggregator = (
        create_token_usage_aggregator()
    )

    organization_budget_manager = (
        await (
            create_organization_budget_manager(
                config_path=(
                    ALERT_THRESHOLDS_PATH
                ),
            )
        )
    )

    project_budget_manager = (
        await (
            create_project_budget_manager(
                config_path=(
                    ALERT_THRESHOLDS_PATH
                ),
            )
        )
    )

    metering_store = (
        create_metering_store()
    )

    metering_engine = (
        create_metering_engine()
    )

    stripe_billing_adapter = (
        create_stripe_billing_adapter()
    )

    invoice_generator = (
        create_invoice_generator()
    )

    quota_enforcer = (
        await create_quota_enforcer(
            config_path=(
                QUOTA_DEFINITIONS_PATH
            ),
        )
    )

    logger.info(
        "Cost service components initialized",
        extra={
            "token_tracker_loaded": (
                token_tracker
                is not None
            ),
            "aggregator_loaded": (
                token_usage_aggregator
                is not None
            ),
            "organization_budget_manager_loaded": (
                organization_budget_manager
                is not None
            ),
            "project_budget_manager_loaded": (
                project_budget_manager
                is not None
            ),
            "metering_store_loaded": (
                metering_store
                is not None
            ),
            "metering_engine_loaded": (
                metering_engine
                is not None
            ),
            "billing_adapter_loaded": (
                stripe_billing_adapter
                is not None
            ),
            "invoice_generator_loaded": (
                invoice_generator
                is not None
            ),
            "quota_enforcer_loaded": (
                quota_enforcer
                is not None
            ),
        },
    )

    yield

    logger.info(
        "Stopping cost service",
        extra={
            "service": "cost-service",
        },
    )


app = FastAPI(
    title="AutoCTO Cost Service",
    version="1.0.0",
    lifespan=lifespan,
)


app.include_router(
    cost_router,
)


@app.get(
    "/",
)
async def root() -> dict[str, str]:

    return {
        "service": "cost-service",
        "status": "running",
    }


@app.get(
    "/system/metrics",
)
async def system_metrics(
) -> dict[str, object]:

    logger.info(
        "Fetching system metrics",
        extra={},
    )

    return {
        "token_tracker": (
            token_tracker.metrics()
            if token_tracker
            else {}
        ),
        "token_usage_aggregator": (
            token_usage_aggregator
            .metrics()
            if (
                token_usage_aggregator
            )
            else {}
        ),
        "organization_budget_manager": (
            organization_budget_manager
            .metrics()
            if (
                organization_budget_manager
            )
            else {}
        ),
        "project_budget_manager": (
            project_budget_manager
            .metrics()
            if (
                project_budget_manager
            )
            else {}
        ),
        "metering_store": (
            metering_store
            .metrics()
            .snapshot()
            if metering_store
            else {}
        ),
        "metering_engine": (
            metering_engine
            .metrics()
            .snapshot()
            if metering_engine
            else {}
        ),
        "stripe_billing_adapter": (
            stripe_billing_adapter
            .metrics()
            .snapshot()
            if (
                stripe_billing_adapter
            )
            else {}
        ),
        "invoice_generator": (
            invoice_generator
            .metrics()
            .snapshot()
            if invoice_generator
            else {}
        ),
        "quota_enforcer": (
            quota_enforcer
            .metrics()
            .snapshot()
            if quota_enforcer
            else {}
        ),
    }


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, str]:

    return {
        "service": "cost-service",
        "status": "healthy",
    }