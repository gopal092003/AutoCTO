"""
=========================================================
AutoCTO Project Service
=========================================================
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from autocto_api_gateway.src.domain.project.Project import (
    Project,
)
from autocto_api_gateway.src.domain.project.ProjectRepository import (
    ProjectRepository,
)


class ProjectService:
    """
    =====================================================
    Project Application Service
    =====================================================
    """

    def __init__(
        self,
        repository: ProjectRepository,
    ) -> None:
        self._repository = repository

    """
    =====================================================
    Create Project
    =====================================================
    """

    async def create_project(
        self,
        *,
        organization_id: str,
        owner_id: str,
        name: str,
        slug: str,
        description: str | None = None,
        repository_url: str | None = None,
        branch: str = "main",
    ) -> Project:
        """
        Create a new project.
        """

        normalized_slug = (
            slug.strip()
            .lower()
            .replace(" ", "-")
        )

        exists = (
            await self._repository.exists_by_slug(
                organization_id,
                normalized_slug,
            )
        )

        if exists:
            raise ValueError(
                "Project slug already exists"
            )

        project = Project.create(
            organization_id=organization_id,
            owner_id=owner_id,
            name=name,
            slug=normalized_slug,
            description=description,
            repository_url=repository_url,
            branch=branch,
        )

        return (
            await self._repository.create(
                project
            )
        )

    """
    =====================================================
    Get Project
    =====================================================
    """

    async def get_project(
        self,
        project_id: str,
    ) -> Project:
        """
        Retrieve project by ID.
        """

        project = (
            await self._repository.find_by_id(
                project_id
            )
        )

        if not project:
            raise ValueError(
                "Project not found"
            )

        return project

    async def get_project_by_slug(
        self,
        organization_id: str,
        slug: str,
    ) -> Project:
        """
        Retrieve project by slug.
        """

        project = (
            await self._repository.find_by_slug(
                organization_id,
                slug,
            )
        )

        if not project:
            raise ValueError(
                "Project not found"
            )

        return project

    """
    =====================================================
    List Projects
    =====================================================
    """

    async def list_projects(
        self,
        organization_id: str,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> Sequence[Project]:
        """
        List organization projects.
        """

        limit = max(
            1,
            min(limit, 100),
        )

        offset = max(offset, 0)

        return (
            await self._repository.list_by_organization(
                organization_id,
                limit=limit,
                offset=offset,
            )
        )

    async def count_projects(
        self,
        organization_id: str,
    ) -> int:
        """
        Count organization projects.
        """

        return (
            await self._repository.count_by_organization(
                organization_id
            )
        )

    """
    =====================================================
    Update Project
    =====================================================
    """

    async def update_project(
        self,
        project_id: str,
        *,
        name: str | None = None,
        description: str | None = None,
        repository_url: str | None = None,
        branch: str | None = None,
        metadata: dict[str, Any]
        | None = None,
    ) -> Project:
        """
        Update project.
        """

        project = (
            await self.get_project(
                project_id
            )
        )

        if name is not None:
            project.rename(name)

        if description is not None:
            project.update_description(
                description
            )

        if repository_url:
            project.update_repository(
                repository_url,
                branch or project.branch,
            )

        if metadata:
            for (
                key,
                value,
            ) in metadata.items():
                project.set_metadata(
                    key,
                    value,
                )

        return (
            await self._repository.update(
                project
            )
        )

    """
    =====================================================
    Archive Project
    =====================================================
    """

    async def archive_project(
        self,
        project_id: str,
    ) -> Project:
        """
        Archive project.
        """

        project = (
            await self.get_project(
                project_id
            )
        )

        project.archive()

        return (
            await self._repository.update(
                project
            )
        )

    """
    =====================================================
    Activate Project
    =====================================================
    """

    async def activate_project(
        self,
        project_id: str,
    ) -> Project:
        """
        Activate project.
        """

        project = (
            await self.get_project(
                project_id
            )
        )

        project.activate()

        return (
            await self._repository.update(
                project
            )
        )

    """
    =====================================================
    Disable Project
    =====================================================
    """

    async def disable_project(
        self,
        project_id: str,
    ) -> Project:
        """
        Disable project.
        """

        project = (
            await self.get_project(
                project_id
            )
        )

        project.disable()

        return (
            await self._repository.update(
                project
            )
        )

    """
    =====================================================
    Delete Project
    =====================================================
    """

    async def delete_project(
        self,
        project_id: str,
    ) -> bool:
        """
        Delete project.
        """

        project = (
            await self._repository.find_by_id(
                project_id
            )
        )

        if not project:
            raise ValueError(
                "Project not found"
            )

        return (
            await self._repository.delete(
                project_id
            )
        )

    """
    =====================================================
    Tags
    =====================================================
    """

    async def add_tag(
        self,
        project_id: str,
        tag: str,
    ) -> Project:
        """
        Add project tag.
        """

        project = (
            await self.get_project(
                project_id
            )
        )

        project.add_tag(tag)

        return (
            await self._repository.update(
                project
            )
        )

    async def remove_tag(
        self,
        project_id: str,
        tag: str,
    ) -> Project:
        """
        Remove project tag.
        """

        project = (
            await self.get_project(
                project_id
            )
        )

        project.remove_tag(tag)

        return (
            await self._repository.update(
                project
            )
        )

    """
    =====================================================
    Metadata
    =====================================================
    """

    async def set_metadata(
        self,
        project_id: str,
        key: str,
        value: Any,
    ) -> Project:
        """
        Set metadata value.
        """

        project = (
            await self.get_project(
                project_id
            )
        )

        project.set_metadata(
            key,
            value,
        )

        return (
            await self._repository.update(
                project
            )
        )

    async def remove_metadata(
        self,
        project_id: str,
        key: str,
    ) -> Project:
        """
        Remove metadata value.
        """

        project = (
            await self.get_project(
                project_id
            )
        )

        project.remove_metadata(
            key
        )

        return (
            await self._repository.update(
                project
            )
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    async def validate_slug(
        self,
        organization_id: str,
        slug: str,
    ) -> bool:
        """
        Validate slug availability.
        """

        normalized_slug = (
            slug.strip()
            .lower()
            .replace(" ", "-")
        )

        exists = (
            await self._repository.exists_by_slug(
                organization_id,
                normalized_slug,
            )
        )

        return not exists