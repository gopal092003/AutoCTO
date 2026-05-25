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


class AdrGenerationStatus(str, Enum):

    PENDING = "pending"

    GENERATING = "generating"

    COMPLETED = "completed"

    FAILED = "failed"


@dataclass(slots=True)
class AdrArtifact:

    artifact_id: str

    adr_number: str

    adr_title: str

    service_name: str

    output_filename: str

    generation_status: (
        AdrGenerationStatus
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
            AdrGenerationStatus
            .COMPLETED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(
        self,
    ) -> None:

        self.generation_status = (
            AdrGenerationStatus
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
            "adr_number": (
                self.adr_number
            ),
            "adr_title": (
                self.adr_title
            ),
            "service_name": (
                self.service_name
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
class AdrGeneratorMetrics:

    total_generations: int

    successful_generations: int

    failed_generations: int

    generated_adrs: int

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
            "generated_adrs": (
                self.generated_adrs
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
class AdrGenerator:

    markdown_renderer: (
        MarkdownRenderer
    )

    generated_artifacts: dict[
        str,
        AdrArtifact,
    ]

    generator_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    total_generations: int = 0

    successful_generations: int = 0

    failed_generations: int = 0

    async def generate_adr(
        self,
        adr_number: str,
        adr_title: str,
        adr_status: str,
        adr_authors: str,
        service_name: str,
        architecture_layer: str,
        context: str,
        problem_statement: str,
        decision_drivers: list[
            str
        ],
        considered_options: list[
            dict[str, Any]
        ],
        selected_option: str,
        rationale: str,
        domain_impact: str,
        application_impact: str,
        infrastructure_impact: str,
        runtime_impact: str,
        security_considerations: (
            list[str]
        ),
        compliance_considerations: (
            list[str]
        ),
        performance_benefits: (
            list[str]
        ),
        performance_metrics: list[
            dict[str, str]
        ],
        deployment_impact: str,
        rollback_strategy: str,
        monitoring_strategy: (
            list[str]
        ),
        failure_scenarios: list[
            dict[str, str]
        ],
        dependencies: list[str],
        tradeoffs: list[str],
        rejected_alternatives: (
            list[dict[str, str]]
        ),
        migration_plan: list[
            dict[str, Any]
        ],
        unit_testing: str,
        integration_testing: str,
        load_testing: str,
        failure_testing: str,
        logging_event: str,
        component_name: str,
        strategy_name: str,
        observability_metrics: (
            list[str]
        ),
        runtime_configuration: str,
        related_adrs: list[str],
        references: list[str],
        final_notes: str,
        output_filename: str,
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> AdrArtifact:

        async with self.generator_lock:

            logger.info(
                "Generating ADR document",
                extra={
                    "adr_number": (
                        adr_number
                    ),
                    "adr_title": (
                        adr_title
                    ),
                    "service_name": (
                        service_name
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

            artifact = AdrArtifact(
                artifact_id=(
                    artifact_id
                ),
                adr_number=adr_number,
                adr_title=adr_title,
                service_name=(
                    service_name
                ),
                output_filename=(
                    output_filename
                ),
                generation_status=(
                    AdrGenerationStatus
                    .GENERATING
                ),
                markdown_document_id="",
                generated_path=(
                    generated_path
                ),
                metadata=metadata or {},
                created_at=(
                    current_timestamp
                ),
                updated_at=(
                    current_timestamp
                ),
            )

            try:

                template_context = {
                    "adr_number": (
                        adr_number
                    ),
                    "adr_title": (
                        adr_title
                    ),
                    "adr_status": (
                        adr_status
                    ),
                    "adr_date": (
                        current_timestamp
                        .date()
                        .isoformat()
                    ),
                    "adr_authors": (
                        adr_authors
                    ),
                    "service_name": (
                        service_name
                    ),
                    "architecture_layer": (
                        architecture_layer
                    ),
                    "context": context,
                    "problem_statement": (
                        problem_statement
                    ),
                    "decision_drivers": (
                        decision_drivers
                    ),
                    "considered_options": (
                        considered_options
                    ),
                    "selected_option": (
                        selected_option
                    ),
                    "rationale": rationale,
                    "domain_impact": (
                        domain_impact
                    ),
                    "application_impact": (
                        application_impact
                    ),
                    "infrastructure_impact": (
                        infrastructure_impact
                    ),
                    "runtime_impact": (
                        runtime_impact
                    ),
                    "security_considerations": (
                        security_considerations
                    ),
                    "compliance_considerations": (
                        compliance_considerations
                    ),
                    "performance_benefits": (
                        performance_benefits
                    ),
                    "performance_metrics": (
                        performance_metrics
                    ),
                    "deployment_impact": (
                        deployment_impact
                    ),
                    "rollback_strategy": (
                        rollback_strategy
                    ),
                    "monitoring_strategy": (
                        monitoring_strategy
                    ),
                    "failure_scenarios": (
                        failure_scenarios
                    ),
                    "dependencies": (
                        dependencies
                    ),
                    "tradeoffs": (
                        tradeoffs
                    ),
                    "rejected_alternatives": (
                        rejected_alternatives
                    ),
                    "migration_plan": (
                        migration_plan
                    ),
                    "unit_testing": (
                        unit_testing
                    ),
                    "integration_testing": (
                        integration_testing
                    ),
                    "load_testing": (
                        load_testing
                    ),
                    "failure_testing": (
                        failure_testing
                    ),
                    "logging_event": (
                        logging_event
                    ),
                    "component_name": (
                        component_name
                    ),
                    "strategy_name": (
                        strategy_name
                    ),
                    "observability_metrics": (
                        observability_metrics
                    ),
                    "runtime_configuration": (
                        runtime_configuration
                    ),
                    "related_adrs": (
                        related_adrs
                    ),
                    "references": (
                        references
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
                            "adr.md.j2"
                        ),
                        template_type=(
                            MarkdownTemplateType
                            .ADR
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
                    "ADR generated",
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
                    "ADR generation failed",
                    extra={
                        "adr_number": (
                            adr_number
                        ),
                        "error": str(error),
                    },
                )

                raise

    async def get_artifact(
        self,
        artifact_id: str,
    ) -> (
        AdrArtifact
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
                "ADR artifact retrieved",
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
                    "ADR document lookup failed",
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
    ) -> list[AdrArtifact]:

        async with self.generator_lock:

            artifacts = list(
                self.generated_artifacts
                .values()
            )

            logger.info(
                "ADR artifacts listed",
                extra={
                    "artifact_count": (
                        len(artifacts)
                    ),
                },
            )

            return artifacts

    def metrics(
        self,
    ) -> AdrGeneratorMetrics:

        return (
            AdrGeneratorMetrics(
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
                generated_adrs=len(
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


def create_adr_generator(
    markdown_renderer: (
        MarkdownRenderer
    ),
) -> AdrGenerator:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    generator = AdrGenerator(
        markdown_renderer=(
            markdown_renderer
        ),
        generated_artifacts={},
        generator_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "ADR generator created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return generator