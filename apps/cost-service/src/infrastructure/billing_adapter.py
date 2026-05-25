from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any

import structlog

from src.domain.Budget import Budget
from src.domain.CostAlert import CostAlert
from src.domain.TokenUsage import TokenUsage


logger = structlog.get_logger(__name__)


class BillingProvider(str, Enum):

    STRIPE = "stripe"

    INTERNAL = "internal"

    ENTERPRISE = "enterprise"


class BillingInvoiceStatus(str, Enum):

    PENDING = "pending"

    PROCESSING = "processing"

    GENERATED = "generated"

    FAILED = "failed"

    PAID = "paid"

    VOIDED = "voided"


@dataclass(slots=True)
class BillingInvoice:

    invoice_id: str

    organization_id: str

    provider: BillingProvider

    status: BillingInvoiceStatus

    currency: str

    total_cost: Decimal

    total_token_usage: int

    usage_record_count: int

    generated_at: datetime

    metadata: dict[str, str]

    alerts: list[dict[str, Any]]

    def snapshot(self) -> dict[str, Any]:

        return {
            "invoice_id": self.invoice_id,
            "organization_id": self.organization_id,
            "provider": self.provider.value,
            "status": self.status.value,
            "currency": self.currency,
            "total_cost": str(self.total_cost),
            "total_token_usage": self.total_token_usage,
            "usage_record_count": (
                self.usage_record_count
            ),
            "generated_at": (
                self.generated_at.isoformat()
            ),
            "metadata": self.metadata,
            "alerts": self.alerts,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class BillingAdapterMetrics:

    generated_invoice_count: int

    failed_invoice_count: int

    total_billed_cost: Decimal

    total_billed_tokens: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "generated_invoice_count": (
                self.generated_invoice_count
            ),
            "failed_invoice_count": (
                self.failed_invoice_count
            ),
            "total_billed_cost": str(
                self.total_billed_cost
            ),
            "total_billed_tokens": (
                self.total_billed_tokens
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class BillingAdapter:

    provider: BillingProvider

    adapter_lock: asyncio.Lock

    generated_invoice_count: int = 0

    failed_invoice_count: int = 0

    total_billed_cost: Decimal = Decimal("0")

    total_billed_tokens: int = 0

    async def generate_invoice(
        self,
        organization_id: str,
        currency: str,
        token_usages: list[TokenUsage],
        budget: Budget,
        alerts: list[CostAlert] | None = None,
    ) -> BillingInvoice:

        async with self.adapter_lock:

            logger.info(
                "Generating billing invoice",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "provider": (
                        self.provider.value
                    ),
                    "usage_record_count": len(
                        token_usages
                    ),
                    "budget_id": (
                        budget.budget_id
                    ),
                },
            )

            try:

                total_cost = Decimal("0")

                total_token_usage = 0

                for token_usage in token_usages:

                    total_cost += (
                        token_usage.total_cost
                    )

                    total_token_usage += (
                        token_usage.total_tokens
                    )

                serialized_alerts = []

                for alert in alerts or []:

                    serialized_alerts.append(
                        alert.snapshot()
                    )

                invoice = BillingInvoice(
                    invoice_id=(
                        f"invoice-{organization_id}-{int(datetime.now(tz=UTC).timestamp())}"
                    ),
                    organization_id=(
                        organization_id
                    ),
                    provider=self.provider,
                    status=(
                        BillingInvoiceStatus.GENERATED
                    ),
                    currency=currency,
                    total_cost=total_cost,
                    total_token_usage=(
                        total_token_usage
                    ),
                    usage_record_count=len(
                        token_usages
                    ),
                    generated_at=datetime.now(
                        tz=UTC,
                    ),
                    metadata={
                        "budget_id": (
                            budget.budget_id
                        ),
                        "budget_scope": (
                            budget.scope.value
                        ),
                        "budget_status": (
                            budget.status.value
                        ),
                    },
                    alerts=serialized_alerts,
                )

                self.generated_invoice_count += 1

                self.total_billed_cost += (
                    total_cost
                )

                self.total_billed_tokens += (
                    total_token_usage
                )

                logger.info(
                    "Billing invoice generated",
                    extra={
                        "invoice_id": (
                            invoice.invoice_id
                        ),
                        "organization_id": (
                            organization_id
                        ),
                        "provider": (
                            self.provider.value
                        ),
                        "total_cost": str(
                            total_cost
                        ),
                        "total_token_usage": (
                            total_token_usage
                        ),
                    },
                )

                return invoice

            except Exception as error:

                self.failed_invoice_count += 1

                logger.info(
                    "Billing invoice generation failed",
                    extra={
                        "organization_id": (
                            organization_id
                        ),
                        "provider": (
                            self.provider.value
                        ),
                        "error": str(error),
                        "failed_invoice_count": (
                            self.failed_invoice_count
                        ),
                    },
                )

                raise

    async def mark_invoice_paid(
        self,
        invoice: BillingInvoice,
    ) -> BillingInvoice:

        async with self.adapter_lock:

            previous_status = invoice.status

            invoice.status = (
                BillingInvoiceStatus.PAID
            )

            logger.info(
                "Billing invoice marked as paid",
                extra={
                    "invoice_id": (
                        invoice.invoice_id
                    ),
                    "organization_id": (
                        invoice.organization_id
                    ),
                    "previous_status": (
                        previous_status.value
                    ),
                    "current_status": (
                        invoice.status.value
                    ),
                },
            )

            return invoice

    async def void_invoice(
        self,
        invoice: BillingInvoice,
    ) -> BillingInvoice:

        async with self.adapter_lock:

            previous_status = invoice.status

            invoice.status = (
                BillingInvoiceStatus.VOIDED
            )

            logger.info(
                "Billing invoice voided",
                extra={
                    "invoice_id": (
                        invoice.invoice_id
                    ),
                    "organization_id": (
                        invoice.organization_id
                    ),
                    "previous_status": (
                        previous_status.value
                    ),
                    "current_status": (
                        invoice.status.value
                    ),
                },
            )

            return invoice

    def metrics(self) -> BillingAdapterMetrics:

        return BillingAdapterMetrics(
            generated_invoice_count=(
                self.generated_invoice_count
            ),
            failed_invoice_count=(
                self.failed_invoice_count
            ),
            total_billed_cost=(
                self.total_billed_cost
            ),
            total_billed_tokens=(
                self.total_billed_tokens
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "provider": self.provider.value,
            "generated_invoice_count": (
                self.generated_invoice_count
            ),
            "failed_invoice_count": (
                self.failed_invoice_count
            ),
            "total_billed_cost": str(
                self.total_billed_cost
            ),
            "total_billed_tokens": (
                self.total_billed_tokens
            ),
            "metrics": (
                self.metrics().snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_billing_adapter(
    provider: BillingProvider,
) -> BillingAdapter:

    billing_adapter = BillingAdapter(
        provider=provider,
        adapter_lock=asyncio.Lock(),
    )

    logger.info(
        "Billing adapter created",
        extra={
            "provider": provider.value,
        },
    )

    return billing_adapter