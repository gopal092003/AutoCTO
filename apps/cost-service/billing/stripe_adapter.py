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

from src.domain.CostAlert import CostAlert
from src.domain.TokenUsage import TokenUsage


logger = structlog.get_logger(__name__)


class StripeInvoiceStatus(str, Enum):

    DRAFT = "draft"

    OPEN = "open"

    PAID = "paid"

    VOID = "void"

    FAILED = "failed"


class StripePaymentStatus(str, Enum):

    PENDING = "pending"

    PROCESSING = "processing"

    SUCCEEDED = "succeeded"

    FAILED = "failed"

    REFUNDED = "refunded"


@dataclass(slots=True)
class StripeCustomer:

    customer_id: str

    organization_id: str

    email: str

    billing_plan: str

    currency: str

    active: bool

    created_at: datetime

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "customer_id": self.customer_id,
            "organization_id": (
                self.organization_id
            ),
            "email": self.email,
            "billing_plan": (
                self.billing_plan
            ),
            "currency": self.currency,
            "active": self.active,
            "created_at": (
                self.created_at.isoformat()
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class StripeInvoice:

    invoice_id: str

    customer_id: str

    organization_id: str

    status: StripeInvoiceStatus

    currency: str

    subtotal: Decimal

    tax_amount: Decimal

    total_amount: Decimal

    token_count: int

    usage_record_count: int

    generated_at: datetime

    due_at: datetime | None

    alerts: list[dict[str, Any]]

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "invoice_id": self.invoice_id,
            "customer_id": self.customer_id,
            "organization_id": (
                self.organization_id
            ),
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
            "token_count": self.token_count,
            "usage_record_count": (
                self.usage_record_count
            ),
            "generated_at": (
                self.generated_at.isoformat()
            ),
            "due_at": (
                self.due_at.isoformat()
                if self.due_at is not None
                else None
            ),
            "alerts": self.alerts,
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class StripePayment:

    payment_id: str

    invoice_id: str

    organization_id: str

    status: StripePaymentStatus

    amount: Decimal

    currency: str

    processed_at: datetime

    transaction_reference: str

    metadata: dict[str, str]

    def snapshot(self) -> dict[str, Any]:

        return {
            "payment_id": self.payment_id,
            "invoice_id": self.invoice_id,
            "organization_id": (
                self.organization_id
            ),
            "status": self.status.value,
            "amount": str(
                self.amount
            ),
            "currency": self.currency,
            "processed_at": (
                self.processed_at.isoformat()
            ),
            "transaction_reference": (
                self.transaction_reference
            ),
            "metadata": self.metadata,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class StripeAdapterMetrics:

    registered_customers: int

    generated_invoices: int

    processed_payments: int

    failed_payments: int

    total_revenue: Decimal

    total_billed_tokens: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "registered_customers": (
                self.registered_customers
            ),
            "generated_invoices": (
                self.generated_invoices
            ),
            "processed_payments": (
                self.processed_payments
            ),
            "failed_payments": (
                self.failed_payments
            ),
            "total_revenue": str(
                self.total_revenue
            ),
            "total_billed_tokens": (
                self.total_billed_tokens
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class StripeBillingAdapter:

    customers: dict[
        str,
        StripeCustomer
    ]

    invoices: dict[
        str,
        StripeInvoice
    ]

    payments: dict[
        str,
        StripePayment
    ]

    adapter_lock: asyncio.Lock

    registered_customers: int = 0

    generated_invoices: int = 0

    processed_payments: int = 0

    failed_payments: int = 0

    total_revenue: Decimal = Decimal(
        "0"
    )

    total_billed_tokens: int = 0

    async def register_customer(
        self,
        organization_id: str,
        email: str,
        billing_plan: str,
        currency: str = "USD",
        metadata: dict[str, str] | None = None,
    ) -> StripeCustomer:

        async with self.adapter_lock:

            logger.info(
                "Registering Stripe customer",
                extra={
                    "organization_id": (
                        organization_id
                    ),
                    "billing_plan": (
                        billing_plan
                    ),
                    "currency": currency,
                },
            )

            customer = StripeCustomer(
                customer_id=str(
                    uuid4()
                ),
                organization_id=(
                    organization_id
                ),
                email=email,
                billing_plan=(
                    billing_plan
                ),
                currency=currency,
                active=True,
                created_at=datetime.now(
                    tz=UTC,
                ),
                metadata=metadata or {},
            )

            self.customers[
                customer.customer_id
            ] = customer

            self.registered_customers += 1

            logger.info(
                "Stripe customer registered",
                extra={
                    "customer_id": (
                        customer.customer_id
                    ),
                    "organization_id": (
                        organization_id
                    ),
                },
            )

            return customer

    async def generate_invoice(
        self,
        customer: StripeCustomer,
        token_usages: list[
            TokenUsage
        ],
        alerts: list[
            CostAlert
        ] | None = None,
        tax_rate: Decimal = Decimal(
            "0"
        ),
    ) -> StripeInvoice:

        async with self.adapter_lock:

            logger.info(
                "Generating Stripe invoice",
                extra={
                    "customer_id": (
                        customer.customer_id
                    ),
                    "organization_id": (
                        customer.organization_id
                    ),
                    "usage_record_count": len(
                        token_usages
                    ),
                },
            )

            subtotal = Decimal("0")

            token_count = 0

            for token_usage in token_usages:

                subtotal += (
                    token_usage.total_cost
                )

                token_count += (
                    token_usage.total_tokens
                )

            tax_amount = (
                subtotal * tax_rate
            )

            total_amount = (
                subtotal + tax_amount
            )

            serialized_alerts = []

            for alert in alerts or []:

                serialized_alerts.append(
                    alert.snapshot()
                )

            invoice = StripeInvoice(
                invoice_id=str(
                    uuid4()
                ),
                customer_id=(
                    customer.customer_id
                ),
                organization_id=(
                    customer.organization_id
                ),
                status=(
                    StripeInvoiceStatus.OPEN
                ),
                currency=customer.currency,
                subtotal=subtotal,
                tax_amount=tax_amount,
                total_amount=(
                    total_amount
                ),
                token_count=(
                    token_count
                ),
                usage_record_count=len(
                    token_usages
                ),
                generated_at=datetime.now(
                    tz=UTC,
                ),
                due_at=None,
                alerts=serialized_alerts,
                metadata={
                    "billing_plan": (
                        customer
                        .billing_plan
                    ),
                },
            )

            self.invoices[
                invoice.invoice_id
            ] = invoice

            self.generated_invoices += 1

            self.total_billed_tokens += (
                token_count
            )

            logger.info(
                "Stripe invoice generated",
                extra={
                    "invoice_id": (
                        invoice.invoice_id
                    ),
                    "organization_id": (
                        customer
                        .organization_id
                    ),
                    "total_amount": str(
                        total_amount
                    ),
                    "token_count": (
                        token_count
                    ),
                },
            )

            return invoice

    async def process_payment(
        self,
        invoice: StripeInvoice,
        transaction_reference: str,
    ) -> StripePayment:

        async with self.adapter_lock:

            logger.info(
                "Processing Stripe payment",
                extra={
                    "invoice_id": (
                        invoice.invoice_id
                    ),
                    "organization_id": (
                        invoice.organization_id
                    ),
                    "total_amount": str(
                        invoice.total_amount
                    ),
                },
            )

            try:

                payment = StripePayment(
                    payment_id=str(
                        uuid4()
                    ),
                    invoice_id=(
                        invoice.invoice_id
                    ),
                    organization_id=(
                        invoice.organization_id
                    ),
                    status=(
                        StripePaymentStatus
                        .SUCCEEDED
                    ),
                    amount=(
                        invoice.total_amount
                    ),
                    currency=(
                        invoice.currency
                    ),
                    processed_at=datetime.now(
                        tz=UTC,
                    ),
                    transaction_reference=(
                        transaction_reference
                    ),
                    metadata={
                        "invoice_status": (
                            invoice.status
                            .value
                        ),
                    },
                )

                invoice.status = (
                    StripeInvoiceStatus
                    .PAID
                )

                self.payments[
                    payment.payment_id
                ] = payment

                self.processed_payments += 1

                self.total_revenue += (
                    payment.amount
                )

                logger.info(
                    "Stripe payment processed",
                    extra={
                        "payment_id": (
                            payment.payment_id
                        ),
                        "invoice_id": (
                            invoice.invoice_id
                        ),
                        "amount": str(
                            payment.amount
                        ),
                    },
                )

                return payment

            except Exception as error:

                self.failed_payments += 1

                logger.info(
                    "Stripe payment failed",
                    extra={
                        "invoice_id": (
                            invoice.invoice_id
                        ),
                        "error": str(error),
                        "failed_payments": (
                            self.failed_payments
                        ),
                    },
                )

                raise

    async def deactivate_customer(
        self,
        customer_id: str,
    ) -> bool:

        async with self.adapter_lock:

            customer = self.customers.get(
                customer_id,
            )

            if customer is None:

                logger.info(
                    "Stripe customer deactivation skipped",
                    extra={
                        "customer_id": (
                            customer_id
                        ),
                        "reason": (
                            "customer_not_found"
                        ),
                    },
                )

                return False

            customer.active = False

            logger.info(
                "Stripe customer deactivated",
                extra={
                    "customer_id": (
                        customer.customer_id
                    ),
                    "organization_id": (
                        customer
                        .organization_id
                    ),
                },
            )

            return True

    def metrics(
        self,
    ) -> StripeAdapterMetrics:

        return StripeAdapterMetrics(
            registered_customers=(
                self.registered_customers
            ),
            generated_invoices=(
                self.generated_invoices
            ),
            processed_payments=(
                self.processed_payments
            ),
            failed_payments=(
                self.failed_payments
            ),
            total_revenue=(
                self.total_revenue
            ),
            total_billed_tokens=(
                self.total_billed_tokens
            ),
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "customers": {
                customer_id: (
                    customer.snapshot()
                )
                for (
                    customer_id,
                    customer
                ) in self.customers.items()
            },
            "invoices": {
                invoice_id: (
                    invoice.snapshot()
                )
                for (
                    invoice_id,
                    invoice
                ) in self.invoices.items()
            },
            "payments": {
                payment_id: (
                    payment.snapshot()
                )
                for (
                    payment_id,
                    payment
                ) in self.payments.items()
            },
            "metrics": (
                self.metrics().snapshot()
            ),
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_stripe_billing_adapter(
) -> StripeBillingAdapter:

    adapter = StripeBillingAdapter(
        customers={},
        invoices={},
        payments={},
        adapter_lock=asyncio.Lock(),
    )

    logger.info(
        "Stripe billing adapter created",
        extra={},
    )

    return adapter