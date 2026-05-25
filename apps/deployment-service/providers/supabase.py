from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

=====================================================
# THIRD PARTY IMPORTS
=====================================================

import httpx

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# SUPABASE PROJECT
=====================================================


@dataclass(slots=True)
class SupabaseProject:
    project_id: str

    project_ref: str

    project_name: str

    region: str

    status: str

    database_host: str | None

    dashboard_url: str | None

    created_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "project_id": (
                self.project_id
            ),
            "project_ref": (
                self.project_ref
            ),
            "project_name": (
                self.project_name
            ),
            "region": (
                self.region
            ),
            "status": (
                self.status
            ),
            "database_host": (
                self.database_host
            ),
            "dashboard_url": (
                self.dashboard_url
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# SUPABASE DEPLOYMENT
=====================================================


@dataclass(slots=True)
class SupabaseDeployment:
    deployment_id: str

    project_ref: str

    deployment_status: str

    deployed_version: str | None

    deployment_url: str | None

    created_at: datetime

    updated_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment_id
            ),
            "project_ref": (
                self.project_ref
            ),
            "deployment_status": (
                self.deployment_status
            ),
            "deployed_version": (
                self.deployed_version
            ),
            "deployment_url": (
                self.deployment_url
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# SUPABASE EDGE FUNCTION
=====================================================


@dataclass(slots=True)
class SupabaseEdgeFunction:
    function_id: str

    function_name: str

    slug: str

    status: str

    verify_jwt: bool

    version: int

    created_at: datetime

    updated_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "function_id": (
                self.function_id
            ),
            "function_name": (
                self.function_name
            ),
            "slug": (
                self.slug
            ),
            "status": (
                self.status
            ),
            "verify_jwt": (
                self.verify_jwt
            ),
            "version": (
                self.version
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# SUPABASE PROVIDER
=====================================================


@dataclass(slots=True)
class SupabaseProvider:
    access_token: str

    api_base_url: str = (
        "https://api.supabase.com/v1"
    )

    timeout_seconds: int = 90

    =================================================
    # PROJECT OPERATIONS
    =================================================

    async def list_projects(
        self,
    ) -> list[SupabaseProject]:
        logger.info(
            "supabase_list_projects_started",
        )

        async with httpx.AsyncClient(
            timeout=(
                self.timeout_seconds
            ),
        ) as client:
            response = (
                await client.get(
                    (
                        f"{self.api_base_url}"
                        "/projects"
                    ),
                    headers=(
                        self._headers()
                    ),
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

        projects = []

        for project in payload:
            projects.append(
                SupabaseProject(
                    project_id=(
                        project["id"]
                    ),
                    project_ref=(
                        project["ref"]
                    ),
                    project_name=(
                        project["name"]
                    ),
                    region=(
                        project.get(
                            "region",
                            "unknown",
                        )
                    ),
                    status=(
                        project.get(
                            "status",
                            "unknown",
                        )
                    ),
                    database_host=(
                        project.get(
                            "database",
                            {},
                        ).get(
                            "host",
                        )
                    ),
                    dashboard_url=(
                        (
                            "https://supabase.com/dashboard"
                            f"/project/{project['ref']}"
                        )
                    ),
                    created_at=(
                        datetime.fromisoformat(
                            project[
                                "created_at"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                    metadata={
                        "organization_id": (
                            project.get(
                                "organization_id",
                            )
                        ),
                        "plan": (
                            project.get(
                                "plan",
                            )
                        ),
                    },
                )
            )

        logger.info(
            "supabase_list_projects_completed",
            extra={
                "project_count": len(
                    projects,
                ),
            },
        )

        return projects

    async def get_project(
        self,
        project_ref: str,
    ) -> SupabaseProject:
        logger.info(
            "supabase_get_project_started",
            extra={
                "project_ref": (
                    project_ref
                ),
            },
        )

        async with httpx.AsyncClient(
            timeout=(
                self.timeout_seconds
            ),
        ) as client:
            response = (
                await client.get(
                    (
                        f"{self.api_base_url}"
                        f"/projects/{project_ref}"
                    ),
                    headers=(
                        self._headers()
                    ),
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

        return SupabaseProject(
            project_id=(
                payload["id"]
            ),
            project_ref=(
                payload["ref"]
            ),
            project_name=(
                payload["name"]
            ),
            region=(
                payload.get(
                    "region",
                    "unknown",
                )
            ),
            status=(
                payload.get(
                    "status",
                    "unknown",
                )
            ),
            database_host=(
                payload.get(
                    "database",
                    {},
                ).get(
                    "host",
                )
            ),
            dashboard_url=(
                (
                    "https://supabase.com/dashboard"
                    f"/project/{payload['ref']}"
                )
            ),
            created_at=(
                datetime.fromisoformat(
                    payload[
                        "created_at"
                    ].replace(
                        "Z",
                        "+00:00",
                    )
                )
            ),
            metadata={
                "organization_id": (
                    payload.get(
                        "organization_id",
                    )
                ),
                "jwt_secret_exists": (
                    payload.get(
                        "jwt_secret",
                    )
                    is not None
                ),
            },
        )

    =================================================
    # DEPLOYMENT OPERATIONS
    =================================================

    async def list_deployments(
        self,
        project_ref: str,
    ) -> list[
        SupabaseDeployment
    ]:
        logger.info(
            "supabase_list_deployments_started",
            extra={
                "project_ref": (
                    project_ref
                ),
            },
        )

        async with httpx.AsyncClient(
            timeout=(
                self.timeout_seconds
            ),
        ) as client:
            response = (
                await client.get(
                    (
                        f"{self.api_base_url}"
                        f"/projects/{project_ref}"
                        "/deployments"
                    ),
                    headers=(
                        self._headers()
                    ),
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

        deployments = []

        for deployment in payload:
            deployments.append(
                SupabaseDeployment(
                    deployment_id=(
                        deployment["id"]
                    ),
                    project_ref=(
                        project_ref
                    ),
                    deployment_status=(
                        deployment.get(
                            "status",
                            "unknown",
                        )
                    ),
                    deployed_version=(
                        deployment.get(
                            "version",
                        )
                    ),
                    deployment_url=(
                        deployment.get(
                            "dashboard_url",
                        )
                    ),
                    created_at=(
                        datetime.fromisoformat(
                            deployment[
                                "created_at"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                    updated_at=(
                        datetime.fromisoformat(
                            deployment[
                                "updated_at"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                    metadata={
                        "initiated_by": (
                            deployment.get(
                                "initiated_by",
                            )
                        ),
                    },
                )
            )

        logger.info(
            "supabase_list_deployments_completed",
            extra={
                "deployment_count": len(
                    deployments,
                ),
            },
        )

        return deployments

    =================================================
    # EDGE FUNCTION OPERATIONS
    =================================================

    async def list_edge_functions(
        self,
        project_ref: str,
    ) -> list[
        SupabaseEdgeFunction
    ]:
        logger.info(
            "supabase_list_edge_functions_started",
            extra={
                "project_ref": (
                    project_ref
                ),
            },
        )

        async with httpx.AsyncClient(
            timeout=(
                self.timeout_seconds
            ),
        ) as client:
            response = (
                await client.get(
                    (
                        f"{self.api_base_url}"
                        f"/projects/{project_ref}"
                        "/functions"
                    ),
                    headers=(
                        self._headers()
                    ),
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

        functions = []

        for function in payload:
            functions.append(
                SupabaseEdgeFunction(
                    function_id=(
                        function["id"]
                    ),
                    function_name=(
                        function["name"]
                    ),
                    slug=(
                        function["slug"]
                    ),
                    status=(
                        function.get(
                            "status",
                            "unknown",
                        )
                    ),
                    verify_jwt=(
                        function.get(
                            "verify_jwt",
                            True,
                        )
                    ),
                    version=int(
                        function.get(
                            "version",
                            1,
                        )
                    ),
                    created_at=(
                        datetime.fromisoformat(
                            function[
                                "created_at"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                    updated_at=(
                        datetime.fromisoformat(
                            function[
                                "updated_at"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                    metadata={
                        "entrypoint_path": (
                            function.get(
                                "entrypoint_path",
                            )
                        ),
                    },
                )
            )

        logger.info(
            "supabase_list_edge_functions_completed",
            extra={
                "function_count": len(
                    functions,
                ),
            },
        )

        return functions

    async def deploy_edge_function(
        self,
        project_ref: str,
        function_name: str,
        verify_jwt: bool = True,
    ) -> dict[str, Any]:
        logger.info(
            "supabase_deploy_edge_function_started",
            extra={
                "project_ref": (
                    project_ref
                ),
                "function_name": (
                    function_name
                ),
            },
        )

        payload = {
            "slug": (
                function_name
            ),
            "verify_jwt": (
                verify_jwt
            ),
        }

        async with httpx.AsyncClient(
            timeout=(
                self.timeout_seconds
            ),
        ) as client:
            response = (
                await client.post(
                    (
                        f"{self.api_base_url}"
                        f"/projects/{project_ref}"
                        "/functions/deploy"
                    ),
                    headers=(
                        self._headers()
                    ),
                    json=payload,
                )
            )

            response.raise_for_status()

            deployment_payload = (
                response.json()
            )

        logger.info(
            "supabase_deploy_edge_function_completed",
            extra={
                "project_ref": (
                    project_ref
                ),
                "function_name": (
                    function_name
                ),
            },
        )

        return deployment_payload

    =================================================
    # DATABASE OPERATIONS
    =================================================

    async def run_migration(
        self,
        project_ref: str,
        migration_name: str,
        migration_sql: str,
    ) -> bool:
        logger.info(
            "supabase_run_migration_started",
            extra={
                "project_ref": (
                    project_ref
                ),
                "migration_name": (
                    migration_name
                ),
            },
        )

        payload = {
            "name": (
                migration_name
            ),
            "query": (
                migration_sql
            ),
        }

        async with httpx.AsyncClient(
            timeout=(
                self.timeout_seconds
            ),
        ) as client:
            response = (
                await client.post(
                    (
                        f"{self.api_base_url}"
                        f"/projects/{project_ref}"
                        "/database/query"
                    ),
                    headers=(
                        self._headers()
                    ),
                    json=payload,
                )
            )

            response.raise_for_status()

        logger.info(
            "supabase_run_migration_completed",
            extra={
                "project_ref": (
                    project_ref
                ),
                "migration_name": (
                    migration_name
                ),
            },
        )

        return True

    =================================================
    # INTERNAL OPERATIONS
    =================================================

    def _headers(
        self,
    ) -> dict[str, str]:
        return {
            "Authorization": (
                f"Bearer {self.access_token}"
            ),
            "Content-Type": (
                "application/json"
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_supabase_provider(
    access_token: str,
) -> SupabaseProvider:
    return SupabaseProvider(
        access_token=(
            access_token
        ),
    )