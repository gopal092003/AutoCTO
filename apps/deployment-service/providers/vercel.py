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
# VERCEL PROJECT
=====================================================


@dataclass(slots=True)
class VercelProject:
    project_id: str

    project_name: str

    framework: str | None

    production_domain: str | None

    created_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "project_id": (
                self.project_id
            ),
            "project_name": (
                self.project_name
            ),
            "framework": (
                self.framework
            ),
            "production_domain": (
                self.production_domain
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# VERCEL DEPLOYMENT
=====================================================


@dataclass(slots=True)
class VercelDeployment:
    deployment_id: str

    deployment_url: str

    deployment_state: str

    deployment_target: str

    project_id: str

    created_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "deployment_id": (
                self.deployment_id
            ),
            "deployment_url": (
                self.deployment_url
            ),
            "deployment_state": (
                self.deployment_state
            ),
            "deployment_target": (
                self.deployment_target
            ),
            "project_id": (
                self.project_id
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# VERCEL PROVIDER
=====================================================


@dataclass(slots=True)
class VercelProvider:
    access_token: str

    team_id: str | None = None

    api_base_url: str = (
        "https://api.vercel.com"
    )

    timeout_seconds: int = 60

    =================================================
    # PROJECT OPERATIONS
    =================================================

    async def list_projects(
        self,
    ) -> list[VercelProject]:
        logger.info(
            "vercel_list_projects_started",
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
                        "/v9/projects"
                    ),
                    headers=(
                        self._headers()
                    ),
                    params=(
                        self._team_params()
                    ),
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

        projects = []

        for project in payload.get(
            "projects",
            [],
        ):
            projects.append(
                VercelProject(
                    project_id=(
                        project["id"]
                    ),
                    project_name=(
                        project["name"]
                    ),
                    framework=(
                        project.get(
                            "framework",
                        )
                    ),
                    production_domain=(
                        project.get(
                            "latestDomains",
                            [
                            ],
                        )[0]
                        if project.get(
                            "latestDomains",
                        )
                        else None
                    ),
                    created_at=(
                        datetime.fromtimestamp(
                            (
                                project[
                                    "createdAt"
                                ]
                                / 1000
                            ),
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "node_version": (
                            project.get(
                                "nodeVersion",
                            )
                        ),
                    },
                )
            )

        logger.info(
            "vercel_list_projects_completed",
            extra={
                "project_count": len(
                    projects,
                ),
            },
        )

        return projects

    async def get_project(
        self,
        project_name: str,
    ) -> VercelProject:
        logger.info(
            "vercel_get_project_started",
            extra={
                "project_name": (
                    project_name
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
                        f"/v9/projects/{project_name}"
                    ),
                    headers=(
                        self._headers()
                    ),
                    params=(
                        self._team_params()
                    ),
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

        return VercelProject(
            project_id=(
                payload["id"]
            ),
            project_name=(
                payload["name"]
            ),
            framework=(
                payload.get(
                    "framework",
                )
            ),
            production_domain=(
                payload.get(
                    "latestDomains",
                    [],
                )[0]
                if payload.get(
                    "latestDomains",
                )
                else None
            ),
            created_at=(
                datetime.fromtimestamp(
                    (
                        payload[
                            "createdAt"
                        ]
                        / 1000
                    ),
                    tz=UTC,
                )
            ),
            metadata={
                "directory_listing": (
                    payload.get(
                        "directoryListing",
                    )
                ),
            },
        )

    =================================================
    # DEPLOYMENT OPERATIONS
    =================================================

    async def list_deployments(
        self,
        project_name: (
            str | None
        ) = None,
    ) -> list[VercelDeployment]:
        logger.info(
            "vercel_list_deployments_started",
            extra={
                "project_name": (
                    project_name
                ),
            },
        )

        params = (
            self._team_params()
        )

        if project_name:
            params["projectId"] = (
                project_name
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
                        "/v6/deployments"
                    ),
                    headers=(
                        self._headers()
                    ),
                    params=params,
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

        deployments = []

        for deployment in payload.get(
            "deployments",
            [],
        ):
            deployments.append(
                VercelDeployment(
                    deployment_id=(
                        deployment["uid"]
                    ),
                    deployment_url=(
                        deployment.get(
                            "url",
                            "",
                        )
                    ),
                    deployment_state=(
                        deployment.get(
                            "readyState",
                            "unknown",
                        )
                    ),
                    deployment_target=(
                        deployment.get(
                            "target",
                            "preview",
                        )
                    ),
                    project_id=(
                        deployment.get(
                            "projectId",
                            "",
                        )
                    ),
                    created_at=(
                        datetime.fromtimestamp(
                            (
                                deployment[
                                    "createdAt"
                                ]
                                / 1000
                            ),
                            tz=UTC,
                        )
                    ),
                    metadata={
                        "creator": (
                            deployment.get(
                                "creator",
                                {},
                            ).get(
                                "username",
                            )
                        ),
                    },
                )
            )

        logger.info(
            "vercel_list_deployments_completed",
            extra={
                "deployment_count": len(
                    deployments,
                ),
            },
        )

        return deployments

    async def remove_deployment(
        self,
        deployment_id: str,
    ) -> bool:
        logger.info(
            "vercel_remove_deployment_started",
            extra={
                "deployment_id": (
                    deployment_id
                ),
            },
        )

        async with httpx.AsyncClient(
            timeout=(
                self.timeout_seconds
            ),
        ) as client:
            response = (
                await client.delete(
                    (
                        f"{self.api_base_url}"
                        f"/v13/deployments/{deployment_id}"
                    ),
                    headers=(
                        self._headers()
                    ),
                    params=(
                        self._team_params()
                    ),
                )
            )

            response.raise_for_status()

        logger.info(
            "vercel_remove_deployment_completed",
            extra={
                "deployment_id": (
                    deployment_id
                ),
            },
        )

        return True

    =================================================
    # ENVIRONMENT VARIABLES
    =================================================

    async def create_environment_variable(
        self,
        project_name: str,
        key: str,
        value: str,
        target: str = (
            "production"
        ),
    ) -> dict[str, Any]:
        logger.info(
            "vercel_create_environment_variable_started",
            extra={
                "project_name": (
                    project_name
                ),
                "key": key,
            },
        )

        payload = {
            "key": key,
            "value": value,
            "target": [
                target,
            ],
            "type": "encrypted",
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
                        f"/v10/projects/{project_name}"
                        "/env"
                    ),
                    headers=(
                        self._headers()
                    ),
                    params=(
                        self._team_params()
                    ),
                    json=payload,
                )
            )

            response.raise_for_status()

            return (
                response.json()
            )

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

    def _team_params(
        self,
    ) -> dict[str, str]:
        if not self.team_id:
            return {}

        return {
            "teamId": (
                self.team_id
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_vercel_provider(
    access_token: str,
    team_id: (
        str | None
    ) = None,
) -> VercelProvider:
    return VercelProvider(
        access_token=(
            access_token
        ),
        team_id=team_id,
    )