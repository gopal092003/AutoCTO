"""
=========================================================
Create Project Command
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
class CreateProjectCommand:
    """
    =====================================================
    Create Project Command DTO
    =====================================================
    """

    organization_id: str

    owner_id: str

    name: str

    slug: str

    description: str | None = None

    repository_url: str | None = None

    branch: str = "main"

    metadata: dict[str, Any] | None = None


class CreateProjectCommandHandler:
    """
    =====================================================
    Create Project Command Handler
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
        command: CreateProjectCommand,
    ) -> Project:
        """
        Execute create project command.
        """

        self._validate(command)

        project = (
            await self._project_service.create_project(
                organization_id=(
                    command.organization_id
                ),
                owner_id=(
                    command.owner_id
                ),
                name=command.name,
                slug=command.slug,
                description=(
                    command.description
                ),
                repository_url=(
                    command.repository_url
                ),
                branch=command.branch,
            )
        )

        if command.metadata:
            for (
                key,
                value,
            ) in command.metadata.items():
                await (
                    self._project_service.set_metadata(
                        project.id,
                        key,
                        value,
                    )
                )

            project = (
                await self._project_service.get_project(
                    project.id
                )
            )

        return project

    """
    =====================================================
    Validation
    =====================================================
    """

    def _validate(
        self,
        command: CreateProjectCommand,
    ) -> None:
        """
        Validate command payload.
        """

        if (
            not command.organization_id
            or not command.organization_id.strip()
        ):
            raise ValueError(
                "Organization ID is required"
            )

        if (
            not command.owner_id
            or not command.owner_id.strip()
        ):
            raise ValueError(
                "Owner ID is required"
            )

        if (
            not command.name
            or not command.name.strip()
        ):
            raise ValueError(
                "Project name is required"
            )

        if (
            len(command.name.strip())
            < 3
        ):
            raise ValueError(
                "Project name must be at least 3 characters"
            )

        if (
            not command.slug
            or not command.slug.strip()
        ):
            raise ValueError(
                "Project slug is required"
            )

        normalized_slug = (
            command.slug.strip()
            .lower()
        )

        invalid_slug = any(
            char
            not in (
                "abcdefghijklmnopqrstuvwxyz"
                "0123456789-"
            )
            for char in normalized_slug
        )

        if invalid_slug:
            raise ValueError(
                "Project slug may only contain lowercase letters, numbers, and hyphens"
            )

        if (
            command.repository_url
            and not command.repository_url.startswith(
                (
                    "https://",
                    "http://",
                    "git@",
                )
            )
        ):
            raise ValueError(
                "Invalid repository URL"
            )

        if (
            not command.branch
            or not command.branch.strip()
        ):
            raise ValueError(
                "Repository branch is required"
            )