from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

import aiofiles
import markdown
import structlog
from jinja2 import Environment
from jinja2 import FileSystemLoader
from jinja2 import StrictUndefined


logger = structlog.get_logger(__name__)


class MarkdownRenderStatus(str, Enum):

    PENDING = "pending"

    RENDERING = "rendering"

    COMPLETED = "completed"

    FAILED = "failed"


class MarkdownTemplateType(str, Enum):

    README = "readme"

    ADR = "adr"

    API_REFERENCE = "api_reference"

    RUNBOOK = "runbook"

    ARCHITECTURE = "architecture"


@dataclass(slots=True)
class MarkdownDocument:

    document_id: str

    template_name: str

    template_type: (
        MarkdownTemplateType
    )

    output_path: Path

    render_status: (
        MarkdownRenderStatus
    )

    rendered_content: str

    rendered_html: str

    context: dict[str, Any]

    metadata: dict[str, str]

    created_at: datetime

    updated_at: datetime

    def complete(
        self,
    ) -> None:

        self.render_status = (
            MarkdownRenderStatus
            .COMPLETED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(
        self,
    ) -> None:

        self.render_status = (
            MarkdownRenderStatus
            .FAILED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def snapshot(
        self,
    ) -> dict[str, Any]:

        return {
            "document_id": (
                self.document_id
            ),
            "template_name": (
                self.template_name
            ),
            "template_type": (
                self.template_type
                .value
            ),
            "output_path": str(
                self.output_path
            ),
            "render_status": (
                self.render_status
                .value
            ),
            "rendered_content_length": len(
                self.rendered_content
            ),
            "rendered_html_length": len(
                self.rendered_html
            ),
            "context_keys": list(
                self.context.keys()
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
class MarkdownRendererMetrics:

    total_renders: int

    successful_renders: int

    failed_renders: int

    rendered_documents: int

    rendered_html_documents: int

    template_count: int

    def snapshot(
        self,
    ) -> dict[str, Any]:

        return {
            "total_renders": (
                self.total_renders
            ),
            "successful_renders": (
                self
                .successful_renders
            ),
            "failed_renders": (
                self.failed_renders
            ),
            "rendered_documents": (
                self
                .rendered_documents
            ),
            "rendered_html_documents": (
                self
                .rendered_html_documents
            ),
            "template_count": (
                self.template_count
            ),
        }

    def serialize(
        self,
    ) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class MarkdownRenderer:

    templates_path: Path

    output_path: Path

    jinja_environment: Environment

    rendered_documents: dict[
        str,
        MarkdownDocument,
    ]

    renderer_lock: asyncio.Lock

    created_at: datetime

    updated_at: datetime

    total_renders: int = 0

    successful_renders: int = 0

    failed_renders: int = 0

    async def render_template(
        self,
        document_id: str,
        template_name: str,
        template_type: (
            MarkdownTemplateType
        ),
        output_filename: str,
        context: dict[str, Any],
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> MarkdownDocument:

        async with self.renderer_lock:

            logger.info(
                "Rendering markdown template",
                extra={
                    "document_id": (
                        document_id
                    ),
                    "template_name": (
                        template_name
                    ),
                    "template_type": (
                        template_type
                        .value
                    ),
                },
            )

            self.total_renders += 1

            current_timestamp = (
                datetime.now(
                    tz=UTC,
                )
            )

            output_file_path = (
                self.output_path
                / output_filename
            )

            markdown_document = (
                MarkdownDocument(
                    document_id=(
                        document_id
                    ),
                    template_name=(
                        template_name
                    ),
                    template_type=(
                        template_type
                    ),
                    output_path=(
                        output_file_path
                    ),
                    render_status=(
                        MarkdownRenderStatus
                        .RENDERING
                    ),
                    rendered_content="",
                    rendered_html="",
                    context=context,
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

                template = (
                    self
                    .jinja_environment
                    .get_template(
                        template_name,
                    )
                )

                rendered_content = (
                    template.render(
                        **context,
                    )
                )

                rendered_html = (
                    markdown.markdown(
                        rendered_content,
                        extensions=[
                            "tables",
                            "fenced_code",
                            "toc",
                        ],
                    )
                )

                async with aiofiles.open(
                    output_file_path,
                    mode="w",
                    encoding="utf-8",
                ) as output_file:

                    await output_file.write(
                        rendered_content,
                    )

                markdown_document.rendered_content = (
                    rendered_content
                )

                markdown_document.rendered_html = (
                    rendered_html
                )

                markdown_document.complete()

                self.rendered_documents[
                    document_id
                ] = markdown_document

                self.successful_renders += 1

                self.updated_at = (
                    datetime.now(
                        tz=UTC,
                    )
                )

                logger.info(
                    "Markdown template rendered",
                    extra={
                        "document_id": (
                            document_id
                        ),
                        "output_path": str(
                            output_file_path
                        ),
                    },
                )

                return markdown_document

            except Exception as error:

                markdown_document.fail()

                self.failed_renders += 1

                logger.info(
                    "Markdown template render failed",
                    extra={
                        "document_id": (
                            document_id
                        ),
                        "template_name": (
                            template_name
                        ),
                        "error": str(error),
                    },
                )

                raise

    async def get_document(
        self,
        document_id: str,
    ) -> (
        MarkdownDocument
        | None
    ):

        async with self.renderer_lock:

            document = (
                self.rendered_documents
                .get(
                    document_id,
                )
            )

            logger.info(
                "Markdown document retrieved",
                extra={
                    "document_id": (
                        document_id
                    ),
                    "document_found": (
                        document
                        is not None
                    ),
                },
            )

            return document

    async def list_documents(
        self,
    ) -> list[MarkdownDocument]:

        async with self.renderer_lock:

            documents = list(
                self.rendered_documents
                .values()
            )

            logger.info(
                "Markdown documents listed",
                extra={
                    "document_count": (
                        len(documents)
                    ),
                },
            )

            return documents

    def metrics(
        self,
    ) -> MarkdownRendererMetrics:

        rendered_html_documents = sum(
            1
            for document in (
                self.rendered_documents
                .values()
            )
            if (
                len(
                    document
                    .rendered_html
                )
                > 0
            )
        )

        return (
            MarkdownRendererMetrics(
                total_renders=(
                    self.total_renders
                ),
                successful_renders=(
                    self
                    .successful_renders
                ),
                failed_renders=(
                    self
                    .failed_renders
                ),
                rendered_documents=len(
                    self
                    .rendered_documents
                ),
                rendered_html_documents=(
                    rendered_html_documents
                ),
                template_count=len(
                    list(
                        self
                        .templates_path
                        .glob(
                            "*.j2"
                        )
                    )
                ),
            )
        )

    def snapshot(
        self,
    ) -> dict[str, Any]:

        return {
            "templates_path": str(
                self.templates_path
            ),
            "output_path": str(
                self.output_path
            ),
            "rendered_documents": {
                document_id: (
                    document.snapshot()
                )
                for (
                    document_id,
                    document
                ) in (
                    self
                    .rendered_documents
                    .items()
                )
            },
            "metrics": (
                self.metrics()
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


async def create_markdown_renderer(
    templates_path: Path,
    output_path: Path,
) -> MarkdownRenderer:

    output_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    jinja_environment = Environment(
        loader=FileSystemLoader(
            str(
                templates_path
            )
        ),
        autoescape=False,
        undefined=StrictUndefined,
        trim_blocks=False,
        lstrip_blocks=False,
    )

    current_timestamp = datetime.now(
        tz=UTC,
    )

    renderer = MarkdownRenderer(
        templates_path=templates_path,
        output_path=output_path,
        jinja_environment=(
            jinja_environment
        ),
        rendered_documents={},
        renderer_lock=asyncio.Lock(),
        created_at=current_timestamp,
        updated_at=current_timestamp,
    )

    logger.info(
        "Markdown renderer created",
        extra={
            "templates_path": str(
                templates_path
            ),
            "output_path": str(
                output_path
            ),
        },
    )

    return renderer