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


class ReadmeGenerationStatus(str, Enum):

    PENDING = "pending"

    GENERATING = "generating"

    COMPLETED = "completed"

    FAILED = "failed"


@dataclass(slots=True)
class ReadmeArtifact:

    artifact_id: str

    service_name: str

    project_name: str

    output_filename: str

    generation_status: (
        ReadmeGenerationStatus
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
            ReadmeGenerationStatus
            .COMPLETED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(
        self,
    ) -> None:

        self.generation_status = (
            ReadmeGenerationStatus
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
            "project_name": (
                self.project_name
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
class ReadmeGeneratorMetrics:

    total_generations: int

    successful_generations: int

    failed_generations: int

    generated_readmes: int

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
            "generated_readmes": (
                self.generated_readmes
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
class ReadmeGenerator:

    markdown_renderer: (
        MarkdownRenderer
    )

    generated_artifacts: dict[
        str,
        ReadmeArtifact,
    ]

    generator_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    total_generations: int = 0

    successful_generations: int = 0

    failed_generations: int = 0

    async def generate_readme(
        self,
        service_name: str,
        project_name: str,
        project_description: str,
        overview: str,
        project_structure: str,
        modules: list[dict[str, Any]],
        domains: list[dict[str, Any]],
        api_endpoints: list[
            dict[str, Any]
        ],
        environment_variables: list[
            dict[str, str]
        ],
        security_controls: list[
            str
        ],
        compliance_standards: list[
            str
        ],
        future_extensions: list[
            str
        ],
        docker_image: str,
        service_port: int,
        output_filename: str = (
            "README.md"
        ),
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> ReadmeArtifact:

        async with self.generator_lock:

            logger.info(
                "Generating README",
                extra={
                    "service_name": (
                        service_name
                    ),
                    "project_name": (
                        project_name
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
                ReadmeArtifact(
                    artifact_id=(
                        artifact_id
                    ),
                    service_name=(
                        service_name
                    ),
                    project_name=(
                        project_name
                    ),
                    output_filename=(
                        output_filename
                    ),
                    generation_status=(
                        ReadmeGenerationStatus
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
                    "project_name": (
                        project_name
                    ),
                    "project_description": (
                        project_description
                    ),
                    "overview": overview,
                    "environment": (
                        "production"
                    ),
                    "project_structure": (
                        project_structure
                    ),
                    "modules": modules,
                    "domains": domains,
                    "api_endpoints": (
                        api_endpoints
                    ),
                    "environment_variables": (
                        environment_variables
                    ),
                    "security_controls": (
                        security_controls
                    ),
                    "compliance_standards": (
                        compliance_standards
                    ),
                    "future_extensions": (
                        future_extensions
                    ),
                    "docker_image": (
                        docker_image
                    ),
                    "service_port": (
                        service_port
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
                            "readme.md.j2"
                        ),
                        template_type=(
                            MarkdownTemplateType
                            .README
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
                    "README generated",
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
                    "README generation failed",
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
        ReadmeArtifact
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
                "README artifact retrieved",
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
                    "README document lookup failed",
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
    ) -> list[ReadmeArtifact]:

        async with self.generator_lock:

            artifacts = list(
                self.generated_artifacts
                .values()
            )

            logger.info(
                "README artifacts listed",
                extra={
                    "artifact_count": (
                        len(artifacts)
                    ),
                },
            )

            return artifacts

    def metrics(
        self,
    ) -> ReadmeGeneratorMetrics:

        return (
            ReadmeGeneratorMetrics(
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
                generated_readmes=len(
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


def create_readme_generator(
    markdown_renderer: (
        MarkdownRenderer
    ),
) -> ReadmeGenerator:

    current_timestamp = datetime.now(
        tz=UTC,
    )

    generator = ReadmeGenerator(
        markdown_renderer=(
            markdown_renderer
        ),
        generated_artifacts={},
        generator_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "README generator created",
        extra={
            "created_at": (
                current_timestamp
                .isoformat()
            ),
        },
    )

    return generator