from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import uuid4

import structlog


logger = structlog.get_logger(__name__)


class TokenUsageStatus(str, Enum):

    PENDING = "pending"

    PROCESSING = "processing"

    COMPLETED = "completed"

    FAILED = "failed"

    REJECTED = "rejected"


class ModelProvider(str, Enum):

    OPENAI = "openai"

    ANTHROPIC = "anthropic"

    GOOGLE = "google"

    MISTRAL = "mistral"

    COHERE = "cohere"

    CUSTOM = "custom"


class UsageType(str, Enum):

    PROMPT = "prompt"

    COMPLETION = "completion"

    EMBEDDING = "embedding"

    REASONING = "reasoning"

    TOOL_CALL = "tool_call"


@dataclass(slots=True)
class TokenUsageMetrics:

    total_tokens: int

    estimated_cost: Decimal

    prompt_percentage: float

    completion_percentage: float

    cached_tokens: int

    def snapshot(self) -> dict[str, Any]:

        return {
            "total_tokens": self.total_tokens,
            "estimated_cost": str(self.estimated_cost),
            "prompt_percentage": self.prompt_percentage,
            "completion_percentage": self.completion_percentage,
            "cached_tokens": self.cached_tokens,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class TokenUsage:

    usage_id: str

    organization_id: str

    project_id: str

    tenant_id: str

    workflow_id: str

    execution_id: str

    agent_id: str

    provider: ModelProvider

    model_name: str

    usage_type: UsageType

    status: TokenUsageStatus

    prompt_tokens: int

    completion_tokens: int

    cached_tokens: int

    total_tokens: int

    input_cost: Decimal

    output_cost: Decimal

    total_cost: Decimal

    currency: str

    request_latency_ms: int

    region: str

    metadata: dict[str, str]

    tags: dict[str, str]

    created_at: datetime

    updated_at: datetime

    completed_at: datetime | None = None

    failed_reason: str | None = None

    def start_processing(self) -> None:

        previous_status = self.status

        self.status = TokenUsageStatus.PROCESSING

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Token usage processing started",
            extra={
                "usage_id": self.usage_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "provider": self.provider.value,
                "model_name": self.model_name,
            },
        )

    def complete(self) -> None:

        previous_status = self.status

        self.status = TokenUsageStatus.COMPLETED

        self.completed_at = datetime.now(tz=UTC)

        self.updated_at = self.completed_at

        logger.info(
            "Token usage completed",
            extra={
                "usage_id": self.usage_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "total_tokens": self.total_tokens,
                "total_cost": str(self.total_cost),
            },
        )

    def fail(
        self,
        reason: str,
    ) -> None:

        previous_status = self.status

        self.status = TokenUsageStatus.FAILED

        self.failed_reason = reason

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Token usage failed",
            extra={
                "usage_id": self.usage_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "failure_reason": reason,
            },
        )

    def reject(
        self,
        reason: str,
    ) -> None:

        previous_status = self.status

        self.status = TokenUsageStatus.REJECTED

        self.failed_reason = reason

        self.updated_at = datetime.now(tz=UTC)

        logger.info(
            "Token usage rejected",
            extra={
                "usage_id": self.usage_id,
                "previous_status": previous_status.value,
                "current_status": self.status.value,
                "rejection_reason": reason,
            },
        )

    def metrics(self) -> TokenUsageMetrics:

        prompt_percentage = 0.0

        completion_percentage = 0.0

        if self.total_tokens > 0:

            prompt_percentage = (
                self.prompt_tokens
                / self.total_tokens
            ) * 100

            completion_percentage = (
                self.completion_tokens
                / self.total_tokens
            ) * 100

        return TokenUsageMetrics(
            total_tokens=self.total_tokens,
            estimated_cost=self.total_cost,
            prompt_percentage=prompt_percentage,
            completion_percentage=completion_percentage,
            cached_tokens=self.cached_tokens,
        )

    def snapshot(self) -> dict[str, Any]:

        return {
            "usage_id": self.usage_id,
            "organization_id": self.organization_id,
            "project_id": self.project_id,
            "tenant_id": self.tenant_id,
            "workflow_id": self.workflow_id,
            "execution_id": self.execution_id,
            "agent_id": self.agent_id,
            "provider": self.provider.value,
            "model_name": self.model_name,
            "usage_type": self.usage_type.value,
            "status": self.status.value,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "cached_tokens": self.cached_tokens,
            "total_tokens": self.total_tokens,
            "input_cost": str(self.input_cost),
            "output_cost": str(self.output_cost),
            "total_cost": str(self.total_cost),
            "currency": self.currency,
            "request_latency_ms": self.request_latency_ms,
            "region": self.region,
            "metadata": self.metadata,
            "tags": self.tags,
            "metrics": self.metrics().snapshot(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "completed_at": (
                self.completed_at.isoformat()
                if self.completed_at is not None
                else None
            ),
            "failed_reason": self.failed_reason,
        }

    def serialize(self) -> dict[str, Any]:

        return self.snapshot()


def create_token_usage(
    organization_id: str,
    project_id: str,
    tenant_id: str,
    workflow_id: str,
    execution_id: str,
    agent_id: str,
    provider: ModelProvider,
    model_name: str,
    usage_type: UsageType,
    prompt_tokens: int,
    completion_tokens: int,
    cached_tokens: int,
    input_cost: Decimal,
    output_cost: Decimal,
    currency: str,
    request_latency_ms: int,
    region: str,
    metadata: dict[str, str] | None = None,
    tags: dict[str, str] | None = None,
) -> TokenUsage:

    current_timestamp = datetime.now(tz=UTC)

    total_tokens = (
        prompt_tokens
        + completion_tokens
    )

    total_cost = (
        input_cost
        + output_cost
    )

    token_usage = TokenUsage(
        usage_id=str(uuid4()),
        organization_id=organization_id,
        project_id=project_id,
        tenant_id=tenant_id,
        workflow_id=workflow_id,
        execution_id=execution_id,
        agent_id=agent_id,
        provider=provider,
        model_name=model_name,
        usage_type=usage_type,
        status=TokenUsageStatus.PENDING,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        cached_tokens=cached_tokens,
        total_tokens=total_tokens,
        input_cost=input_cost,
        output_cost=output_cost,
        total_cost=total_cost,
        currency=currency,
        request_latency_ms=request_latency_ms,
        region=region,
        metadata=metadata or {},
        tags=tags or {},
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Token usage created",
        extra={
            "usage_id": token_usage.usage_id,
            "organization_id": organization_id,
            "project_id": project_id,
            "tenant_id": tenant_id,
            "provider": provider.value,
            "model_name": model_name,
            "total_tokens": total_tokens,
            "total_cost": str(total_cost),
        },
    )

    return token_usage