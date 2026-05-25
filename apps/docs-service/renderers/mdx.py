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


class MdxRenderStatus(str, Enum):

    PENDING = "pending"

    RENDERING = "rendering"

    COMPLETED = "completed"

    FAILED = "failed"


class MdxTemplateType(str, Enum):

    DOCUMENTATION = "documentation"

    COMPONENT_REFERENCE = (
        "component_reference"
    )

    API_REFERENCE = "api_reference"

    PLAYGROUND = "playground"

    GUIDE = "guide"


@dataclass(slots=True)
class MdxDocument:

    document_id: str

    template_name: str

    template_type: MdxTemplateType

    output_path: Path

    render_status: MdxRenderStatus

    mdx_content: str

    rendered_html: str

    frontmatter: dict[str, str]

    context: dict[str, Any]

    metadata: dict[str, str]

    created_at: datetime

    updated_at: datetime

    def complete(
        self,
    ) -> None:

        self.render_status = (
            MdxRenderStatus
            .COMPLETED
        )

        self.updated_at = datetime.now(
            tz=UTC,
        )

    def fail(
        self,
    ) -> None:

        self.render_status = (
            MdxRenderStatus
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
            "frontmatter": (
                self.frontmatter
            ),
            "mdx_content_length": len(
                self.mdx_content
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
class MdxRendererMetrics:

    total_renders: int

    successful_renders: int

    failed_renders: int

    rendered_documents: int

    rendered_html_documents: int

    available_templates: int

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
            "available_templates": (
                self
                .available_templates
            ),
        }

    def serialize(
        self,
    ) -> dict[str, Any]:

        return self.snapshot()


@dataclass(slots=True)
class MdxRenderer:

    templates_path: Path

    output_path: Path

    jinja_environment: Environment

    rendered_documents: dict[
        str,
        MdxDocument,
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
            MdxTemplateType
        ),
        output_filename: str,
        context: dict[str, Any],
        frontmatter: (
            dict[str, str]
            | None
        ) = None,
        metadata: (
            dict[str, str]
            | None
        ) = None,
    ) -> MdxDocument:

        async with self.renderer_lock:

            logger.info(
                "Rendering MDX template",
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

            mdx_document = (
                MdxDocument(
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
                        MdxRenderStatus
                        .RENDERING
                    ),
                    mdx_content="",
                    rendered_html="",
                    frontmatter=(
                        frontmatter
                        or {}
                    ),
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

                rendered_body = (
                    template.render(
                        **context,
                    )
                )

                frontmatter_content = (
                    self
                    ._build_frontmatter(
                        frontmatter=(
                            frontmatter
                            or {}
                        ),
                    )
                )

                mdx_content = (
                    frontmatter_content
                    + "\n"
                    + rendered_body
                )

                rendered_html = (
                    markdown.markdown(
                        rendered_body,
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
                        mdx_content,
                    )

                mdx_document.mdx_content = (
                    mdx_content
                )

                mdx_document.rendered_html = (
                    rendered_html
                )

                mdx_document.complete()

                self.rendered_documents[
                    document_id
                ] = mdx_document

                self.successful_renders += 1

                self.updated_at = (
                    datetime.now(
                        tz=UTC,
                    )
                )

                logger.info(
                    "MDX template rendered",
                    extra={
                        "document_id": (
                            document_id
                        ),
                        "output_path": str(
                            output_file_path
                        ),
                    },
                )

                return mdx_document

            except Exception as error:

                mdx_document.fail()

                self.failed_renders += 1

                logger.info(
                    "MDX template render failed",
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

    def _build_frontmatter(
        self,
        frontmatter: dict[
            str,
            str,
        ],
    ) -> str:

        if not frontmatter:

            return ""

        frontmatter_lines = [
            "---",
        ]

        for (
            key,
            value,
        ) in frontmatter.items():

            frontmatter_lines.append(
                f"{key}: {value}"
            )

        frontmatter_lines.append(
            "---"
        )

        return "\n".join(
            frontmatter_lines,
        )

    async def get_document(
        self,
        document_id: str,
    ) -> (
        MdxDocument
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
                "MDX document retrieved",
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
    ) -> list[MdxDocument]:

        async with self.renderer_lock:

            documents = list(
                self.rendered_documents
                .values()
            )

            logger.info(
                "MDX documents listed",
                extra={
                    "document_count": (
                        len(documents)
                    ),
                },
            )

            return documents

    def metrics(
        self,
    ) -> MdxRendererMetrics:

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
            MdxRendererMetrics(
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
                available_templates=len(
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


async def create_mdx_renderer(
    templates_path: Path,
    output_path: Path,
) -> MdxRenderer:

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

    renderer = MdxRenderer(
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
        "MDX renderer created",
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