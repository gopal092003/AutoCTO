from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

import structlog
import uvicorn
from fastapi import FastAPI

from generators.adr_gen import (
    AdrGenerator,
)
from generators.adr_gen import (
    create_adr_generator,
)
from generators.api_doc_gen import (
    ApiDocumentationGenerator,
)
from generators.api_doc_gen import (
    create_api_documentation_generator,
)
from generators.readme_gen import (
    ReadmeGenerator,
)
from generators.readme_gen import (
    create_readme_generator,
)
from renderers.markdown import (
    MarkdownRenderer,
)
from renderers.markdown import (
    create_markdown_renderer,
)
from renderers.mdx import (
    MdxRenderer,
)
from renderers.mdx import (
    create_mdx_renderer,
)


logger = structlog.get_logger(__name__)


BASE_DIRECTORY = Path(
    __file__
).resolve().parent

TEMPLATES_DIRECTORY = (
    BASE_DIRECTORY
    / "templates"
)

OUTPUT_DIRECTORY = (
    BASE_DIRECTORY
    / "generated"
)

MARKDOWN_OUTPUT_DIRECTORY = (
    OUTPUT_DIRECTORY
    / "markdown"
)

MDX_OUTPUT_DIRECTORY = (
    OUTPUT_DIRECTORY
    / "mdx"
)


markdown_renderer: (
    MarkdownRenderer
    | None
) = None

mdx_renderer: (
    MdxRenderer
    | None
) = None

readme_generator: (
    ReadmeGenerator
    | None
) = None

adr_generator: (
    AdrGenerator
    | None
) = None

api_documentation_generator: (
    ApiDocumentationGenerator
    | None
) = None


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:

    global markdown_renderer
    global mdx_renderer
    global readme_generator
    global adr_generator
    global api_documentation_generator

    logger.info(
        "Starting docs service",
        extra={
            "started_at": (
                datetime.now(
                    tz=UTC,
                ).isoformat()
            ),
        },
    )

    MARKDOWN_OUTPUT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    MDX_OUTPUT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    markdown_renderer = (
        await create_markdown_renderer(
            templates_path=(
                TEMPLATES_DIRECTORY
            ),
            output_path=(
                MARKDOWN_OUTPUT_DIRECTORY
            ),
        )
    )

    mdx_renderer = (
        await create_mdx_renderer(
            templates_path=(
                TEMPLATES_DIRECTORY
            ),
            output_path=(
                MDX_OUTPUT_DIRECTORY
            ),
        )
    )

    readme_generator = (
        create_readme_generator(
            markdown_renderer=(
                markdown_renderer
            ),
        )
    )

    adr_generator = (
        create_adr_generator(
            markdown_renderer=(
                markdown_renderer
            ),
        )
    )

    api_documentation_generator = (
        create_api_documentation_generator(
            markdown_renderer=(
                markdown_renderer
            ),
        )
    )

    app.state.markdown_renderer = (
        markdown_renderer
    )

    app.state.mdx_renderer = (
        mdx_renderer
    )

    app.state.readme_generator = (
        readme_generator
    )

    app.state.adr_generator = (
        adr_generator
    )

    app.state.api_documentation_generator = (
        api_documentation_generator
    )

    logger.info(
        "Docs service started",
        extra={
            "markdown_renderer_ready": (
                markdown_renderer
                is not None
            ),
            "mdx_renderer_ready": (
                mdx_renderer
                is not None
            ),
            "readme_generator_ready": (
                readme_generator
                is not None
            ),
            "adr_generator_ready": (
                adr_generator
                is not None
            ),
            "api_documentation_generator_ready": (
                api_documentation_generator
                is not None
            ),
        },
    )

    yield

    logger.info(
        "Shutting down docs service",
        extra={
            "shutdown_at": (
                datetime.now(
                    tz=UTC,
                ).isoformat()
            ),
        },
    )


app = FastAPI(
    title="AutoCTO Docs Service",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get(
    "/health",
)
async def healthcheck(
) -> dict[str, object]:

    logger.info(
        "Docs service healthcheck requested",
        extra={},
    )

    return {
        "service": (
            "docs-service"
        ),
        "status": "healthy",
        "timestamp": (
            datetime.now(
                tz=UTC,
            ).isoformat()
        ),
        "components": {
            "markdown_renderer": (
                markdown_renderer
                is not None
            ),
            "mdx_renderer": (
                mdx_renderer
                is not None
            ),
            "readme_generator": (
                readme_generator
                is not None
            ),
            "adr_generator": (
                adr_generator
                is not None
            ),
            "api_documentation_generator": (
                api_documentation_generator
                is not None
            ),
        },
    }


@app.get(
    "/metrics",
)
async def metrics(
) -> dict[str, object]:

    logger.info(
        "Docs service metrics requested",
        extra={},
    )

    return {
        "markdown_renderer": (
            markdown_renderer
            .metrics()
            .snapshot()
            if (
                markdown_renderer
                is not None
            )
            else {}
        ),
        "mdx_renderer": (
            mdx_renderer
            .metrics()
            .snapshot()
            if (
                mdx_renderer
                is not None
            )
            else {}
        ),
        "readme_generator": (
            readme_generator
            .metrics()
            .snapshot()
            if (
                readme_generator
                is not None
            )
            else {}
        ),
        "adr_generator": (
            adr_generator
            .metrics()
            .snapshot()
            if (
                adr_generator
                is not None
            )
            else {}
        ),
        "api_documentation_generator": (
            api_documentation_generator
            .metrics()
            .snapshot()
            if (
                api_documentation_generator
                is not None
            )
            else {}
        ),
    }


@app.get(
    "/snapshot",
)
async def snapshot(
) -> dict[str, object]:

    logger.info(
        "Docs service snapshot requested",
        extra={},
    )

    return {
        "markdown_renderer": (
            markdown_renderer
            .snapshot()
            if (
                markdown_renderer
                is not None
            )
            else {}
        ),
        "mdx_renderer": (
            mdx_renderer
            .snapshot()
            if (
                mdx_renderer
                is not None
            )
            else {}
        ),
        "readme_generator": (
            readme_generator
            .snapshot()
            if (
                readme_generator
                is not None
            )
            else {}
        ),
        "adr_generator": (
            adr_generator
            .snapshot()
            if (
                adr_generator
                is not None
            )
            else {}
        ),
        "api_documentation_generator": (
            api_documentation_generator
            .snapshot()
            if (
                api_documentation_generator
                is not None
            )
            else {}
        ),
    }


@app.get(
    "/info",
)
async def service_info(
) -> dict[str, object]:

    logger.info(
        "Docs service info requested",
        extra={},
    )

    return {
        "service_name": (
            "docs-service"
        ),
        "runtime": "python-3.12",
        "framework": "fastapi",
        "architecture": (
            "ddd-clean-architecture"
        ),
        "templates_directory": str(
            TEMPLATES_DIRECTORY
        ),
        "markdown_output_directory": str(
            MARKDOWN_OUTPUT_DIRECTORY
        ),
        "mdx_output_directory": str(
            MDX_OUTPUT_DIRECTORY
        ),
        "timestamp": (
            datetime.now(
                tz=UTC,
            ).isoformat()
        ),
    }


def create_application(
) -> FastAPI:

    logger.info(
        "Creating docs service application",
        extra={},
    )

    return app


if __name__ == "__main__":

    logger.info(
        "Launching docs service",
        extra={
            "host": "0.0.0.0",
            "port": 8012,
        },
    )

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8012,
        reload=False,
    )