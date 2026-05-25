"""
=========================================================
AutoCTO Project Repository
=========================================================
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod
from collections.abc import Sequence
from typing import Any

from sqlalchemy import delete
from sqlalchemy import func
from sqlalchemy import select
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from autocto_api_gateway.src.domain.project.Project import (
    Project,
)
from autocto_api_gateway.src.domain.project.Project import (
    ProjectMetadata,
)
from autocto_api_gateway.src.domain.project.Project import (
    ProjectStatus,
)


class ProjectRepository(ABC):
    """
    =====================================================
    Project Repository Contract
    =====================================================
    """

    @abstractmethod
    async def create(
        self,
        project: Project,
    ) -> Project:
        """
        Persist project.
        """

    @abstractmethod
    async def update(
        self,
        project: Project,
    ) -> Project:
        """
        Update existing project.
        """

    @abstractmethod
    async def delete(
        self,
        project_id: str,
    ) -> bool:
        """
        Delete project.
        """

    @abstractmethod
    async def find_by_id(
        self,
        project_id: str,
    ) -> Project | None:
        """
        Find project by ID.
        """

    @abstractmethod
    async def find_by_slug(
        self,
        organization_id: str,
        slug: str,
    ) -> Project | None:
        """
        Find project by slug.
        """

    @abstractmethod
    async def list_by_organization(
        self,
        organization_id: str,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> Sequence[Project]:
        """
        List organization projects.
        """

    @abstractmethod
    async def exists_by_slug(
        self,
        organization_id: str,
        slug: str,
    ) -> bool:
        """
        Check slug uniqueness.
        """

    @abstractmethod
    async def count_by_organization(
        self,
        organization_id: str,
    ) -> int:
        """
        Count organization projects.
        """


class SqlAlchemyProjectRepository(
    ProjectRepository
):
    """
    =====================================================
    SQLAlchemy Project Repository
    =====================================================
    """

    def __init__(
        self,
        session: AsyncSession,
        projects_table: Any,
    ) -> None:
        self._session = session

        self._projects = (
            projects_table
        )

    """
    =====================================================
    Create
    =====================================================
    """

    async def create(
        self,
        project: Project,
    ) -> Project:
        await self._session.execute(
            self._projects.insert().values(
                self._serialize(
                    project
                )
            )
        )

        await self._session.commit()

        return project

    """
    =====================================================
    Update
    =====================================================
    """

    async def update(
        self,
        project: Project,
    ) -> Project:
        query = (
            update(self._projects)
            .where(
                self._projects.c.id
                == project.id
            )
            .values(
                self._serialize(
                    project
                )
            )
        )

        await self._session.execute(
            query
        )

        await self._session.commit()

        return project

    """
    =====================================================
    Delete
    =====================================================
    """

    async def delete(
        self,
        project_id: str,
    ) -> bool:
        query = (
            delete(self._projects)
            .where(
                self._projects.c.id
                == project_id
            )
        )

        result = (
            await self._session.execute(
                query
            )
        )

        await self._session.commit()

        return (
            result.rowcount or 0
        ) > 0

    """
    =====================================================
    Find
    =====================================================
    """

    async def find_by_id(
        self,
        project_id: str,
    ) -> Project | None:
        query = select(
            self._projects
        ).where(
            self._projects.c.id
            == project_id
        )

        result = (
            await self._session.execute(
                query
            )
        )

        row = result.mappings().first()

        if not row:
            return None

        return self._deserialize(
            dict(row)
        )

    async def find_by_slug(
        self,
        organization_id: str,
        slug: str,
    ) -> Project | None:
        query = select(
            self._projects
        ).where(
            self._projects.c.organization_id
            == organization_id,
            self._projects.c.slug
            == slug,
        )

        result = (
            await self._session.execute(
                query
            )
        )

        row = result.mappings().first()

        if not row:
            return None

        return self._deserialize(
            dict(row)
        )

    """
    =====================================================
    List
    =====================================================
    """

    async def list_by_organization(
        self,
        organization_id: str,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> Sequence[Project]:
        query = (
            select(
                self._projects
            )
            .where(
                self._projects.c.organization_id
                == organization_id
            )
            .order_by(
                self._projects.c.created_at.desc()
            )
            .limit(limit)
            .offset(offset)
        )

        result = (
            await self._session.execute(
                query
            )
        )

        rows = (
            result.mappings().all()
        )

        return [
            self._deserialize(
                dict(row)
            )
            for row in rows
        ]

    """
    =====================================================
    Exists
    =====================================================
    """

    async def exists_by_slug(
        self,
        organization_id: str,
        slug: str,
    ) -> bool:
        query = select(
            func.count()
        ).select_from(
            self._projects
        ).where(
            self._projects.c.organization_id
            == organization_id,
            self._projects.c.slug
            == slug,
        )

        result = (
            await self._session.execute(
                query
            )
        )

        count = (
            result.scalar_one()
        )

        return count > 0

    """
    =====================================================
    Count
    =====================================================
    """

    async def count_by_organization(
        self,
        organization_id: str,
    ) -> int:
        query = select(
            func.count()
        ).select_from(
            self._projects
        ).where(
            self._projects.c.organization_id
            == organization_id
        )

        result = (
            await self._session.execute(
                query
            )
        )

        return int(
            result.scalar_one()
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def _serialize(
        self,
        project: Project,
    ) -> dict[str, Any]:
        return {
            "id": project.id,
            "organization_id": (
                project.organization_id
            ),
            "owner_id": (
                project.owner_id
            ),
            "name": project.name,
            "slug": project.slug,
            "description": (
                project.description
            ),
            "repository_url": (
                project.repository_url
            ),
            "branch": project.branch,
            "status": (
                project.status.value
            ),
            "metadata": {
                "repository_provider": (
                    project.metadata.repository_provider
                ),
                "default_branch": (
                    project.metadata.default_branch
                ),
                "language": (
                    project.metadata.language
                ),
                "framework": (
                    project.metadata.framework
                ),
                "tags": (
                    project.metadata.tags
                ),
                "custom": (
                    project.metadata.custom
                ),
            },
            "created_at": (
                project.created_at
            ),
            "updated_at": (
                project.updated_at
            ),
        }

    def _deserialize(
        self,
        row: dict[str, Any],
    ) -> Project:
        metadata = row.get(
            "metadata",
            {},
        )

        return Project(
            id=row["id"],
            organization_id=row[
                "organization_id"
            ],
            owner_id=row[
                "owner_id"
            ],
            name=row["name"],
            slug=row["slug"],
            description=row.get(
                "description"
            ),
            repository_url=row.get(
                "repository_url"
            ),
            branch=row.get(
                "branch",
                "main",
            ),
            status=ProjectStatus(
                row.get(
                    "status",
                    ProjectStatus.ACTIVE.value,
                )
            ),
            metadata=ProjectMetadata(
                repository_provider=metadata.get(
                    "repository_provider"
                ),
                default_branch=metadata.get(
                    "default_branch",
                    "main",
                ),
                language=metadata.get(
                    "language"
                ),
                framework=metadata.get(
                    "framework"
                ),
                tags=list(
                    metadata.get(
                        "tags",
                        [],
                    )
                ),
                custom=dict(
                    metadata.get(
                        "custom",
                        {},
                    )
                ),
            ),
            created_at=row[
                "created_at"
            ],
            updated_at=row[
                "updated_at"
            ],
        )