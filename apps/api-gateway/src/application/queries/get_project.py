"""
=========================================================
Get Project Query
=========================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from autocto_api_gateway.src.domain.project.Project import (
    Project,
)
from autocto_api_gateway.src.domain.project.ProjectService import (
    ProjectService,
)


@dataclass(slots=True, frozen=True)
class GetProjectQuery:
    """
    =====================================================
    Get Project Query DTO
    =====================================================
    """

    project_id: str

    include_metadata: bool = True

    include_statistics: bool = False

    include_deployments: bool = False

    include_workflows: bool = False


@dataclass(slots=True)
class ProjectStatistics:
    """
    =====================================================
    Project Statistics
    =====================================================
    """

    workflow_count: int = 0

    deployment_count: int = 0

    successful_deployments: int = 0

    failed_deployments: int = 0

    active_agents: int = 0


@dataclass(slots=True)
class ProjectResponse:
    """
    =====================================================
    Project Response DTO
    =====================================================
    """

    id: str

    organization_id: str

    owner_id: str

    name: str

    slug: str

    description: str | None

    repository_url: str | None

    branch: str

    status: str

    metadata: dict[str, Any]

    statistics: (
        ProjectStatistics | None
    )

    workflows: list[
        dict[str, Any]
    ]

    deployments: list[
        dict[str, Any]
    ]

    created_at: str

    updated_at: str


class GetProjectQueryHandler:
    """
    =====================================================
    Get Project Query Handler
    =====================================================
    """

    def __init__(
        self,
        project_service: ProjectService,
    ) -> None:
        self._project_service = (
            project_service
        )

    """
    =====================================================
    Execute
    =====================================================
    """

    async def execute(
        self,
        query: GetProjectQuery,
    ) -> ProjectResponse:
        """
        Execute get project query.
        """

        self._validate(query)

        project = (
            await self._project_service.get_project(
                query.project_id
            )
        )

        statistics = None

        if query.include_statistics:
            statistics = (
                await self._build_statistics(
                    project
                )
            )

        workflows: list[
            dict[str, Any]
        ] = []

        if query.include_workflows:
            workflows = (
                await self._load_workflows(
                    project
                )
            )

        deployments: list[
            dict[str, Any]
        ] = []

        if query.include_deployments:
            deployments = (
                await self._load_deployments(
                    project
                )
            )

        metadata = (
            project.metadata.custom
            if query.include_metadata
            else {}
        )

        return ProjectResponse(
            id=project.id,
            organization_id=(
                project.organization_id
            ),
            owner_id=(
                project.owner_id
            ),
            name=project.name,
            slug=project.slug,
            description=(
                project.description
            ),
            repository_url=(
                project.repository_url
            ),
            branch=project.branch,
            status=(
                project.status.value
            ),
            metadata=metadata,
            statistics=statistics,
            workflows=workflows,
            deployments=deployments,
            created_at=(
                project.created_at.isoformat()
            ),
            updated_at=(
                project.updated_at.isoformat()
            ),
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    def _validate(
        self,
        query: GetProjectQuery,
    ) -> None:
        """
        Validate query payload.
        """

        if (
            not query.project_id
            or not query.project_id.strip()
        ):
            raise ValueError(
                "Project ID is required"
            )

    """
    =====================================================
    Statistics
    =====================================================
    """

    async def _build_statistics(
        self,
        project: Project,
    ) -> ProjectStatistics:
        """
        Build project statistics.

        Placeholder implementation.
        """

        metadata = (
            project.metadata.custom
        )

        return ProjectStatistics(
            workflow_count=int(
                metadata.get(
                    "workflow_count",
                    0,
                )
            ),
            deployment_count=int(
                metadata.get(
                    "deployment_count",
                    0,
                )
            ),
            successful_deployments=int(
                metadata.get(
                    "successful_deployments",
                    0,
                )
            ),
            failed_deployments=int(
                metadata.get(
                    "failed_deployments",
                    0,
                )
            ),
            active_agents=int(
                metadata.get(
                    "active_agents",
                    0,
                )
            ),
        )

    """
    =====================================================
    Workflow Loading
    =====================================================
    """

    async def _load_workflows(
        self,
        project: Project,
    ) -> list[dict[str, Any]]:
        """
        Load workflow summaries.

        Placeholder implementation.
        """

        workflow_ids = (
            project.metadata.custom.get(
                "workflow_ids",
                [],
            )
        )

        return [
            {
                "id": workflow_id,
                "status": "ACTIVE",
            }
            for workflow_id in workflow_ids
        ]

    """
    =====================================================
    Deployment Loading
    =====================================================
    """

    async def _load_deployments(
        self,
        project: Project,
    ) -> list[dict[str, Any]]:
        """
        Load deployment summaries.

        Placeholder implementation.
        """

        last_deployment_id = (
            project.metadata.custom.get(
                "last_deployment_id"
            )
        )

        if not last_deployment_id:
            return []

        return [
            {
                "id": last_deployment_id,
                "environment": (
                    project.metadata.custom.get(
                        "last_deployment_environment"
                    )
                ),
                "version": (
                    project.metadata.custom.get(
                        "last_deployment_version"
                    )
                ),
                "status": "SUCCESS",
            }
        ]