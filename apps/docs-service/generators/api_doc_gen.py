from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any
from uuid import uuid4

import structlog

from renderers.markdown import (
    MarkdownDocument,
)
from renderers.markdown import (
    MarkdownRenderer,
)
from renderers.markdown import (
    MarkdownTemplateType,
)


logger = structlog.get_logger(__name__)


class ApiDocGenerationStatus(
    str,
    Enum,
):

    PENDING = "pending"

    GENERATING = "generating"

    COMPLETED = "completed"

    FAILED = "failed"


@dataclass(slots=True)
class ApiDocumentationArtifact:

    artifact_id: str

    service_name: str

    api_version: str

    output_filename: str

    generation_status: (
        ApiDocGenerationStatus
    )

    markdown_document_id: str

    generated_path: Path

    metadata: dict[str, str]

    created_at: datetime

    updated_at: datetime

    def complete(
        self,
    ) -> None:

        self.generation_status = (
            ApiDocGenerationStatus
            .COMPLETED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(
        self,
    ) -> None:

        self.generation_status = (
            ApiDocGenerationStatus
            .FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(
        self,
    ) -> dict[str, Any]:

        return {
            "artifact_id": (
                self.artifact_id
            ),
            "service_name": (
                self.service_name
            ),
            "api_version": (
                self.api_version
            ),
            "output_filename": (
                self.output_filename
            ),
            "generation_status": (
                self.generation_status
                .value
            ),
            "markdown_document_id": (
                self
                .markdown_document_id
            ),
            "generated_path": str(
                self.generated_path
            ),
            "metadata": self.metadata,
            "created_at": (
                self.created_at
                .isoformat()
            ),
            "updated_at": (
                self.updated_at
                .isoformat()
            ),
        }

    def serialize(
        self,
    ) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class ApiDocGeneratorMetrics:

    total_generations: int

    successful_generations: int

    failed_generations: int

    generated_documents: int

    rendered_documents: int

    def snapshot(
        self,
    ) -> dict[str, Any]:

        return {
            "total_generations": (
                self.total_generations
            ),
            "successful_generations": (
                self
                .successful_generations
            ),
            "failed_generations": (
                self.failed_generations
            ),
            "generated_documents": (
                self
                .generated_documents
            ),
            "rendered_documents": (
                self.rendered_documents
            ),
        }

    def serialize(
        self,
    ) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class ApiDocumentationGenerator:

    markdown_renderer: (
        MarkdownRenderer
    )

    generated_artifacts: dict[
        str,
        ApiDocumentationArtifact,
    ]

    generator_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    total_generations: int = 0

    successful_generations: int = 0

    failed_generations: int = 0

    async def generate_api_reference(
        self,
        service_name: str,
        api_version: str,
        environment: str,
        base_url: str,
        overview: str,
        authentication_strategy: str,
        required_headers: list[
            dict[str, str]
        ],
        bearer_token_example: str,
        tenant_id_example: str,
        request_id_example: str,
        rate_limits: list[
            dict[str, Any]
        ],
        endpoints: list[
            dict[str, Any]
        ],
        webhooks: list[
            dict[str, Any]
        ],
        pagination_strategy: str,
        filters: list[str],
        sorting_fields: list[
            str
        ],
        idempotency_description: str,
        idempotency_key_example: str,
        logging_event: str,
        error_codes: list[
            dict[str, str]
        ],
        security_controls: list[
            str
        ],
        compliance_requirements: (
            list[str]
        ),
        sdk_support: list[str],
        changelog_entries: list[
            dict[str, str]
        ],
        support_information: str,
        final_notes: str,
        output_filename: str,
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> (
        ApiDocumentationArtifact
    ):

        async with self.generator_lock:

            logger.info(
                "Generating API documentation",
                extra={
                    "service_name": (
                        service_name
                    ),
                    "api_version": (
                        api_version
                    ),
                },
            )

            self.total_generations += 1

            current_timestamp = (
                datetime.now(
                    tz=UTC,
                )
            )

            artifact_id = str(
                uuid4()
            )

            generated_path = (
                self
                .markdown_renderer
                .output_path
                / output_filename
            )

            artifact = (
                ApiDocumentationArtifact(
                    artifact_id=(
                        artifact_id
                    ),
                    service_name=(
                        service_name
                    ),
                    api_version=(
                        api_version
                    ),
                    output_filename=(
                        output_filename
                    ),
                    generation_status=(
                        ApiDocGenerationStatus
                        .GENERATING
                    ),
                    markdown_document_id="",
                    generated_path=(
                        generated_path
                    ),
                    metadata=(
                        metadata or {}
                    ),
                    created_at=(
                        current_timestamp
                    ),
                    updated_at=(
                        current_timestamp
                    ),
                )
            )

            try:

                template_context = {
                    "service_name": (
                        service_name
                    ),
                    "api_version": (
                        api_version
                    ),
                    "environment": (
                        environment
                    ),
                    "base_url": (
                        base_url
                    ),
                    "overview": overview,
                    "authentication_strategy": (
                        authentication_strategy
                    ),
                    "required_headers": (
                        required_headers
                    ),
                    "bearer_token_example": (
                        bearer_token_example
                    ),
                    "tenant_id_example": (
                        tenant_id_example
                    ),
                    "request_id_example": (
                        request_id_example
                    ),
                    "rate_limits": (
                        rate_limits
                    ),
                    "endpoints": (
                        endpoints
                    ),
                    "webhooks": (
                        webhooks
                    ),
                    "pagination_strategy": (
                        pagination_strategy
                    ),
                    "filters": filters,
                    "sorting_fields": (
                        sorting_fields
                    ),
                    "idempotency_description": (
                        idempotency_description
                    ),
                    "idempotency_key_example": (
                        idempotency_key_example
                    ),
                    "logging_event": (
                        logging_event
                    ),
                    "error_codes": (
                        error_codes
                    ),
                    "security_controls": (
                        security_controls
                    ),
                    "compliance_requirements": (
                        compliance_requirements
                    ),
                    "sdk_support": (
                        sdk_support
                    ),
                    "changelog_entries": (
                        changelog_entries
                    ),
                    "support_information": (
                        support_information
                    ),
                    "final_notes": (
                        final_notes
                    ),
                }

                markdown_document = (
                    await self
                    .markdown_renderer
                    .render_template(
                        document_id=(
                            artifact_id
                        ),
                        template_name=(
                            "api_ref.md.j2"
                        ),
                        template_type=(
                            MarkdownTemplateType
                            .API_REFERENCE
                        ),
                        output_filename=(
                            output_filename
                        ),
                        context=(
                            template_context
                        ),
                        metadata=(
                            metadata
                            or {}
                        ),
                    )
                )

                artifact.markdown_document_id = (
                    markdown_document
                    .document_id
                )

                artifact.complete()

                self.generated_artifacts[
                    artifact_id
                ] = artifact

                self.successful_generations += 1

                self.updated_at = (
                    datetime.now(
                        tz=UTC,
                    )
                )

                logger.info(
                    "API documentation generated",
                    extra={
                        "artifact_id": (
                            artifact_id
                        ),
                        "output_filename": (
                            output_filename
                        ),
                    },
                )

                return artifact

            except Exception as error:

                artifact.fail()

                self.failed_generations += 1

                logger.info(
                    "API documentation generation failed",
                    extra={
                        "service_name": (
                            service_name
                        ),
                        "error": str(error),
                    },
                )

                raise

    async def get_artifact(
        self,
        artifact_id: str,
    ) -> (
        ApiDocumentationArtifact
        | None
    ):

        async with self.generator_lock:

            artifact = (
                self.generated_artifacts
                .get(
                    artifact_id,
                )
            )

            logger.info(
                "API documentation artifact retrieved",
                extra={
                    "artifact_id": (
                        artifact_id
                    ),
                    "artifact_found": (
                        artifact
                        is not None
                    ),
                },
            )

            return artifact

    async def get_document(
        self,
        artifact_id: str,
    ) -> (
        MarkdownDocument
        | None
    ):

        async with self.generator_lock:

            artifact = (
                self.generated_artifacts
                .get(
                    artifact_id,
                )
            )

            if artifact is None:

                logger.info(
                    "API document lookup failed",
                    extra={
                        "artifact_id": (
                            artifact_id
                        ),
                        "reason": (
                            "artifact_not_found"
                        ),
                    },
                )

                return None

            return (
                await self
                .markdown_renderer
                .get_document(
                    document_id=(
                        artifact
                        .markdown_document_id
                    ),
                )
            )

    async def list_artifacts(
        self,
    ) -> list[
        ApiDocumentationArtifact
    ]:

        async with self.generator_lock:

            artifacts = list(
                self.generated_artifacts
                .values()
            )

            logger.info(
                "API documentation artifacts listed",
                extra={
                    "artifact_count": (
                        len(artifacts)
                    ),
                },
            )

            return artifacts

    def metrics(
        self,
    ) -> ApiDocGeneratorMetrics:

        return (
            ApiDocGeneratorMetrics(
                total_generations=(
                    self.total_generations
                ),
                successful_generations=(
                    self
                    .successful_generations
                ),
                failed_generations=(
                    self
                    .failed_generations
                ),
                generated_documents=len(
                    self
                    .generated_artifacts
                ),
                rendered_documents=len(
                    self
                    .markdown_renderer
                    .rendered_documents
                ),
            )
        )

    def snapshot(
        self,
    ) -> dict[str, Any]:

        return {
            "generated_artifacts": {
                artifact_id: (
                    artifact.snapshot()
                )
                for (
                    artifact_id,
                    artifact
                ) in (
                    self
                    .generated_artifacts
                    .items()
                )
            },
            "metrics": (
                self.metrics()
                .snapshot()
            ),
            "renderer_metrics": (
                self
                .markdown_renderer
                .metrics()
                .snapshot()
            ),
            "created_at": (
                self.created_at
                .isoformat()
            ),
            "updated_at": (
                self.updated_at
                .isoformat()
            ),
        }

    def serialize(
        self,
    ) -> dict[str, Any]:

        return self.snapshot()


def create_api_documentation_generator(
    markdown_renderer: (
        MarkdownRenderer
    ),
) -> (
    ApiDocumentationGenerator
):

    current_timestamp = datetime.now(
        tz=UTC,
    )

    generator = (
        ApiDocumentationGenerator(
            markdown_renderer=(
                markdown_renderer
            ),
            generated_artifacts={},
            generator_lock=(
                asyncio.Lock()
            ),
            created_at=(
                current_timestamp
            ),
            updated_at=(
                current_timestamp
            ),
        )
    )

    logger.info(
        "API documentation generator created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return generator