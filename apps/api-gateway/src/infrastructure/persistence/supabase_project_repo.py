"""
=========================================================
Supabase Project Repository
=========================================================
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from postgrest.base_request_builder import (
    APIResponse,
)
from supabase import AsyncClient

from autocto_api_gateway.src.domain.project.Project import (
    Project,
)
from autocto_api_gateway.src.domain.project.Project import (
    ProjectMetadata,
)
from autocto_api_gateway.src.domain.project.Project import (
    ProjectStatus,
)
from autocto_api_gateway.src.domain.project.ProjectRepository import (
    ProjectRepository,
)


class SupabaseProjectRepository(
    ProjectRepository
):
    """
    =====================================================
    Supabase Project Repository
    =====================================================
    """

    TABLE_NAME = "projects"

    def __init__(
        self,
        client: AsyncClient,
    ) -> None:
        self._client = client

    """
    =====================================================
    Create
    =====================================================
    """

    async def create(
        self,
        project: Project,
    ) -> Project:
        payload = self._serialize(
            project
        )

        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .insert(payload)
            .execute()
        )

        self._ensure_response(
            response
        )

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
        payload = self._serialize(
            project
        )

        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .update(payload)
            .eq(
                "id",
                project.id,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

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
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .delete()
            .eq(
                "id",
                project_id,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

        return bool(
            response.data
        )

    """
    =====================================================
    Find
    =====================================================
    """

    async def find_by_id(
        self,
        project_id: str,
    ) -> Project | None:
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select("*")
            .eq(
                "id",
                project_id,
            )
            .limit(1)
            .execute()
        )

        self._ensure_response(
            response
        )

        if not response.data:
            return None

        return self._deserialize(
            response.data[0]
        )

    async def find_by_slug(
        self,
        organization_id: str,
        slug: str,
    ) -> Project | None:
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select("*")
            .eq(
                "organization_id",
                organization_id,
            )
            .eq(
                "slug",
                slug,
            )
            .limit(1)
            .execute()
        )

        self._ensure_response(
            response
        )

        if not response.data:
            return None

        return self._deserialize(
            response.data[0]
        )

    """
    =====================================================
    Lists
    =====================================================
    """

    async def list_by_organization(
        self,
        organization_id: str,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> Sequence[Project]:
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select("*")
            .eq(
                "organization_id",
                organization_id,
            )
            .order(
                "created_at",
                desc=True,
            )
            .range(
                offset,
                offset + limit - 1,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

        return [
            self._deserialize(
                row
            )
            for row in (
                response.data
                or []
            )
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
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select(
                "id",
                count="exact",
            )
            .eq(
                "organization_id",
                organization_id,
            )
            .eq(
                "slug",
                slug,
            )
            .limit(1)
            .execute()
        )

        self._ensure_response(
            response
        )

        return (
            (response.count or 0)
            > 0
        )

    """
    =====================================================
    Count
    =====================================================
    """

    async def count_by_organization(
        self,
        organization_id: str,
    ) -> int:
        response: APIResponse = (
            await self._client.table(
                self.TABLE_NAME
            )
            .select(
                "id",
                count="exact",
            )
            .eq(
                "organization_id",
                organization_id,
            )
            .execute()
        )

        self._ensure_response(
            response
        )

        return int(
            response.count or 0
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
                project.created_at.isoformat()
            ),
            "updated_at": (
                project.updated_at.isoformat()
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

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _ensure_response(
        self,
        response: APIResponse,
    ) -> None:
        """
        Validate Supabase response.
        """

        if getattr(
            response,
            "error",
            None,
        ):
            raise RuntimeError(
                f"Supabase query failed: "
                f"{response.error}"
            )