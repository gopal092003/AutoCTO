from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import uuid4

import structlog

from billing.stripe_adapter import StripeCustomer
from billing.stripe_adapter import StripeInvoice
from src.domain.Budget import Budget
from src.domain.CostAlert import CostAlert
from src.domain.TokenUsage import TokenUsage


logger = structlog.get_logger(__name__)


class InvoiceGenerationStatus(str, Enum):

    PENDING = "pending"

    GENERATING = "generating"

    GENERATED = "generated"

    FAILED = "failed"

    ARCHIVED = "archived"


class InvoiceLineItemType(str, Enum):

    TOKEN_USAGE = "token_usage"

    MODEL_USAGE = "model_usage"

    OVERAGE = "overage"

    TAX = "tax"

    CREDIT = "credit"

    ADJUSTMENT = "adjustment"


@dataclass(slots=True)
class InvoiceLineItem:

    line_item_id: str

    item_type: InvoiceLineItemType

    description: str

    quantity: int

    unit_cost: Decimal

    total_cost: Decimal

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "line_item_id": self.line_item_id,
            "item_type": self.item_type.value,
            "description": self.description,
            "quantity": self.quantity,
            "unit_cost": str(
                self.unit_cost
            ),
            "total_cost": str(
                self.total_cost
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class GeneratedInvoice:

    generated_invoice_id: str

    stripe_invoice_id: str | None

    organization_id: str

    customer_id: str

    status: InvoiceGenerationStatus

    currency: str

    subtotal: Decimal

    tax_amount: Decimal

    total_amount: Decimal

    total_tokens: int

    line_items: list[InvoiceLineItem]

    alerts: list[dict[str, Any]]

    generated_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "generated_invoice_id": (
                self.generated_invoice_id
            ),
            "stripe_invoice_id": (
                self.stripe_invoice_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "customer_id": self.customer_id,
            "status": self.status.value,
            "currency": self.currency,
            "subtotal": str(
                self.subtotal
            ),
            "tax_amount": str(
                self.tax_amount
            ),
            "total_amount": str(
                self.total_amount
            ),
            "total_tokens": (
                self.total_tokens
            ),
            "line_items": [
                line_item.snapshot()
                for line_item in (
                    self.line_items
                )
            ],
            "alerts": self.alerts,
            "generated_at": (
                self.generated_at.isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class InvoiceGeneratorMetrics:

    generated_invoice_count: int

    failed_invoice_count: int

    archived_invoice_count: int

    total_generated_revenue: Decimal

    total_generated_tokens: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "generated_invoice_count": (
                self.generated_invoice_count
            ),
            "failed_invoice_count": (
                self.failed_invoice_count
            ),
            "archived_invoice_count": (
                self.archived_invoice_count
            ),
            "total_generated_revenue": str(
                self.total_generated_revenue
            ),
            "total_generated_tokens": (
                self.total_generated_tokens
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class InvoiceGenerator:

    invoices: dict[
        str,
        GeneratedInvoice
    ]

    generator_lock: asyncio.Lock

    generated_invoice_count: int = 0

    failed_invoice_count: int = 0

    archived_invoice_count: int = 0

    total_generated_revenue: Decimal = (
        Decimal("0")
    )

    total_generated_tokens: int = 0

    async def generate_invoice(
        self,
        customer: StripeCustomer,
        token_usages: list[
            TokenUsage
        ],
        budget: Budget,
        alerts: list[
            CostAlert
        ] | None = None,
        stripe_invoice: (
            StripeInvoice
            | None
        ) = None,
        tax_rate: Decimal = Decimal(
            "0"
        ),
    ) -> GeneratedInvoice:

        async with self.generator_lock:

            logger.info(
                "Generating invoice",
                extra={
                    "organization_id": (
                        customer
                        .organization_id
                    ),
                    "customer_id": (
                        customer.customer_id
                    ),
                    "usage_record_count": len(
                        token_usages
                    ),
                },
            )

            try:

                subtotal = Decimal("0")

                total_tokens = 0

                line_items: list[
                    InvoiceLineItem
                ] = []

                for token_usage in token_usages:

                    subtotal += (
                        token_usage.total_cost
                    )

                    total_tokens += (
                        token_usage.total_tokens
                    )

                    line_item = (
                        InvoiceLineItem(
                            line_item_id=str(
                                uuid4()
                            ),
                            item_type=(
                                InvoiceLineItemType
                                .TOKEN_USAGE
                            ),
                            description=(
                                f"{token_usage.provider.value}:{token_usage.model_name}"
                            ),
                            quantity=(
                                token_usage
                                .total_tokens
                            ),
                            unit_cost=(
                                token_usage
                                .total_cost
                            ),
                            total_cost=(
                                token_usage
                                .total_cost
                            ),
                            metadata={
                                "usage_id": (
                                    token_usage
                                    .usage_id
                                ),
                                "workflow_id": (
                                    token_usage
                                    .workflow_id
                                ),
                            },
                        )
                    )

                    line_items.append(
                        line_item
                    )

                tax_amount = (
                    subtotal * tax_rate
                )

                total_amount = (
                    subtotal + tax_amount
                )

                if tax_amount > Decimal("0"):

                    tax_line_item = (
                        InvoiceLineItem(
                            line_item_id=str(
                                uuid4()
                            ),
                            item_type=(
                                InvoiceLineItemType
                                .TAX
                            ),
                            description=(
                                "Regional tax calculation"
                            ),
                            quantity=1,
                            unit_cost=(
                                tax_amount
                            ),
                            total_cost=(
                                tax_amount
                            ),
                            metadata={
                                "tax_rate": str(
                                    tax_rate
                                ),
                            },
                        )
                    )

                    line_items.append(
                        tax_line_item
                    )

                serialized_alerts = []

                for alert in alerts or []:

                    serialized_alerts.append(
                        alert.snapshot()
                    )

                generated_invoice = (
                    GeneratedInvoice(
                        generated_invoice_id=str(
                            uuid4()
                        ),
                        stripe_invoice_id=(
                            stripe_invoice
                            .invoice_id
                            if (
                                stripe_invoice
                                is not None
                            )
                            else None
                        ),
                        organization_id=(
                            customer
                            .organization_id
                        ),
                        customer_id=(
                            customer
                            .customer_id
                        ),
                        status=(
                            InvoiceGenerationStatus
                            .GENERATED
                        ),
                        currency=(
                            customer.currency
                        ),
                        subtotal=subtotal,
                        tax_amount=(
                            tax_amount
                        ),
                        total_amount=(
                            total_amount
                        ),
                        total_tokens=(
                            total_tokens
                        ),
                        line_items=line_items,
                        alerts=(
                            serialized_alerts
                        ),
                        generated_at=datetime.now(
                            tz=UTC,
                        ),
                        metadata={
                            "budget_id": (
                                budget
                                .budget_id
                            ),
                            "budget_status": (
                                budget
                                .status
                                .value
                            ),
                            "billing_plan": (
                                customer
                                .billing_plan
                            ),
                        },
                    )
                )

                self.invoices[
                    generated_invoice
                    .generated_invoice_id
                ] = generated_invoice

                self.generated_invoice_count += 1

                self.total_generated_revenue += (
                    total_amount
                )

                self.total_generated_tokens += (
                    total_tokens
                )

                logger.info(
                    "Invoice generated",
                    extra={
                        "generated_invoice_id": (
                            generated_invoice
                            .generated_invoice_id
                        ),
                        "organization_id": (
                            customer
                            .organization_id
                        ),
                        "total_amount": str(
                            total_amount
                        ),
                        "total_tokens": (
                            total_tokens
                        ),
                    },
                )

                return generated_invoice

            except Exception as error:

                self.failed_invoice_count += 1

                logger.info(
                    "Invoice generation failed",
                    extra={
                        "organization_id": (
                            customer
                            .organization_id
                        ),
                        "error": str(error),
                        "failed_invoice_count": (
                            self.failed_invoice_count
                        ),
                    },
                )

                raise

    async def archive_invoice(
        self,
        generated_invoice_id: str,
    ) -> bool:

        async with self.generator_lock:

            generated_invoice = (
                self.invoices.get(
                    generated_invoice_id,
                )
            )

            if generated_invoice is None:

                logger.info(
                    "Invoice archive skipped",
                    extra={
                        "generated_invoice_id": (
                            generated_invoice_id
                        ),
                        "reason": (
                            "invoice_not_found"
                        ),
                    },
                )

                return False

            generated_invoice.status = (
                InvoiceGenerationStatus
                .ARCHIVED
            )

            self.archived_invoice_count += 1

            logger.info(
                "Invoice archived",
                extra={
                    "generated_invoice_id": (
                        generated_invoice_id
                    ),
                    "organization_id": (
                        generated_invoice
                        .organization_id
                    ),
                },
            )

            return True

    async def get_invoice(
        self,
        generated_invoice_id: str,
    ) -> GeneratedInvoice | None:

        async with self.generator_lock:

            invoice = self.invoices.get(
                generated_invoice_id,
            )

            logger.info(
                "Invoice retrieved",
                extra={
                    "generated_invoice_id": (
                        generated_invoice_id
                    ),
                    "invoice_found": (
                        invoice is not None
                    ),
                },
            )

            return invoice

    def metrics(
        self,
    ) -> InvoiceGeneratorMetrics:

        return InvoiceGeneratorMetrics(
            generated_invoice_count=(
                self.generated_invoice_count
            ),
            failed_invoice_count=(
                self.failed_invoice_count
            ),
            archived_invoice_count=(
                self.archived_invoice_count
            ),
            total_generated_revenue=(
                self.total_generated_revenue
            ),
            total_generated_tokens=(
                self.total_generated_tokens
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "invoices": {
                invoice_id: (
                    invoice.snapshot()
                )
                for (
                    invoice_id,
                    invoice
                ) in self.invoices.items()
            },
            "metrics": (
                self.metrics().snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_invoice_generator(
) -> InvoiceGenerator:

    invoice_generator = (
        InvoiceGenerator(
            invoices={},
            generator_lock=asyncio.Lock(),
        )
    )

    logger.info(
        "Invoice generator created",
        extra={},
    )

    return invoice_generator