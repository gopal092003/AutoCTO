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
# RENDER SERVICE
=====================================================


@dataclass(slots=True)
class RenderService:
    service_id: str

    service_name: str

    service_type: str

    service_url: str | None

    environment_id: str | None

    suspended: bool

    created_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "service_id": (
                self.service_id
            ),
            "service_name": (
                self.service_name
            ),
            "service_type": (
                self.service_type
            ),
            "service_url": (
                self.service_url
            ),
            "environment_id": (
                self.environment_id
            ),
            "suspended": (
                self.suspended
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# RENDER DEPLOY
=====================================================


@dataclass(slots=True)
class RenderDeploy:
    deploy_id: str

    service_id: str

    status: str

    commit_id: str | None

    deploy_url: str | None

    created_at: datetime

    updated_at: datetime

    metadata: dict[str, Any]

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "deploy_id": (
                self.deploy_id
            ),
            "service_id": (
                self.service_id
            ),
            "status": (
                self.status
            ),
            "commit_id": (
                self.commit_id
            ),
            "deploy_url": (
                self.deploy_url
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
# RENDER PROVIDER
=====================================================


@dataclass(slots=True)
class RenderProvider:
    api_key: str

    api_base_url: str = (
        "https://api.render.com/v1"
    )

    timeout_seconds: int = 60

    =================================================
    # SERVICE OPERATIONS
    =================================================

    async def list_services(
        self,
    ) -> list[RenderService]:
        logger.info(
            "render_list_services_started",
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
                        "/services"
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

        services = []

        for service in payload:
            services.append(
                RenderService(
                    service_id=(
                        service["id"]
                    ),
                    service_name=(
                        service["service"]["name"]
                    ),
                    service_type=(
                        service["type"]
                    ),
                    service_url=(
                        service.get(
                            "serviceDetails",
                            {},
                        ).get(
                            "url",
                        )
                    ),
                    environment_id=(
                        service.get(
                            "env",
                        )
                    ),
                    suspended=(
                        service.get(
                            "suspended",
                            False,
                        )
                    ),
                    created_at=(
                        datetime.fromisoformat(
                            service[
                                "createdAt"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                    metadata={
                        "owner_id": (
                            service.get(
                                "ownerId",
                            )
                        ),
                        "slug": (
                            service.get(
                                "slug",
                            )
                        ),
                    },
                )
            )

        logger.info(
            "render_list_services_completed",
            extra={
                "service_count": len(
                    services,
                ),
            },
        )

        return services

    async def get_service(
        self,
        service_id: str,
    ) -> RenderService:
        logger.info(
            "render_get_service_started",
            extra={
                "service_id": (
                    service_id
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
                        f"/services/{service_id}"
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

        return RenderService(
            service_id=(
                payload["id"]
            ),
            service_name=(
                payload["service"][
                    "name"
                ]
            ),
            service_type=(
                payload["type"]
            ),
            service_url=(
                payload.get(
                    "serviceDetails",
                    {},
                ).get(
                    "url",
                )
            ),
            environment_id=(
                payload.get(
                    "env",
                )
            ),
            suspended=(
                payload.get(
                    "suspended",
                    False,
                )
            ),
            created_at=(
                datetime.fromisoformat(
                    payload[
                        "createdAt"
                    ].replace(
                        "Z",
                        "+00:00",
                    )
                )
            ),
            metadata={
                "repo": (
                    payload.get(
                        "repo",
                    )
                ),
                "branch": (
                    payload.get(
                        "branch",
                    )
                ),
            },
        )

    =================================================
    # DEPLOY OPERATIONS
    =================================================

    async def list_deploys(
        self,
        service_id: str,
    ) -> list[RenderDeploy]:
        logger.info(
            "render_list_deploys_started",
            extra={
                "service_id": (
                    service_id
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
                        f"/services/{service_id}"
                        "/deploys"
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

        deploys = []

        for deploy in payload:
            deploys.append(
                RenderDeploy(
                    deploy_id=(
                        deploy["id"]
                    ),
                    service_id=(
                        service_id
                    ),
                    status=(
                        deploy.get(
                            "status",
                            "unknown",
                        )
                    ),
                    commit_id=(
                        deploy.get(
                            "commit",
                            {},
                        ).get(
                            "id",
                        )
                    ),
                    deploy_url=(
                        deploy.get(
                            "deployUrl",
                        )
                    ),
                    created_at=(
                        datetime.fromisoformat(
                            deploy[
                                "createdAt"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                    updated_at=(
                        datetime.fromisoformat(
                            deploy[
                                "updatedAt"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                    metadata={
                        "trigger": (
                            deploy.get(
                                "trigger",
                            )
                        ),
                    },
                )
            )

        logger.info(
            "render_list_deploys_completed",
            extra={
                "deploy_count": len(
                    deploys,
                ),
            },
        )

        return deploys

    async def get_deploy(
        self,
        service_id: str,
        deploy_id: str,
    ) -> RenderDeploy:
        logger.info(
            "render_get_deploy_started",
            extra={
                "service_id": (
                    service_id
                ),
                "deploy_id": (
                    deploy_id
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
                        f"/services/{service_id}"
                        f"/deploys/{deploy_id}"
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

        return RenderDeploy(
            deploy_id=(
                payload["id"]
            ),
            service_id=(
                service_id
            ),
            status=(
                payload.get(
                    "status",
                    "unknown",
                )
            ),
            commit_id=(
                payload.get(
                    "commit",
                    {},
                ).get(
                    "id",
                )
            ),
            deploy_url=(
                payload.get(
                    "deployUrl",
                )
            ),
            created_at=(
                datetime.fromisoformat(
                    payload[
                        "createdAt"
                    ].replace(
                        "Z",
                        "+00:00",
                    )
                )
            ),
            updated_at=(
                datetime.fromisoformat(
                    payload[
                        "updatedAt"
                    ].replace(
                        "Z",
                        "+00:00",
                    )
                )
            ),
            metadata={
                "trigger": (
                    payload.get(
                        "trigger",
                    )
                ),
                "commit_message": (
                    payload.get(
                        "commit",
                        {},
                    ).get(
                        "message",
                    )
                ),
            },
        )

    async def trigger_deploy(
        self,
        service_id: str,
        clear_cache: bool = False,
    ) -> dict[str, Any]:
        logger.info(
            "render_trigger_deploy_started",
            extra={
                "service_id": (
                    service_id
                ),
            },
        )

        payload = {
            "clearCache": (
                clear_cache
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
                        f"/services/{service_id}"
                        "/deploys"
                    ),
                    headers=(
                        self._headers()
                    ),
                    json=payload,
                )
            )

            response.raise_for_status()

            deploy_payload = (
                response.json()
            )

        logger.info(
            "render_trigger_deploy_completed",
            extra={
                "service_id": (
                    service_id
                ),
                "deploy_id": (
                    deploy_payload.get(
                        "id",
                    )
                ),
            },
        )

        return deploy_payload

    =================================================
    # ENVIRONMENT VARIABLES
    =================================================

    async def update_environment_variables(
        self,
        service_id: str,
        environment_variables: (
            dict[str, str]
        ),
    ) -> bool:
        logger.info(
            "render_update_environment_variables_started",
            extra={
                "service_id": (
                    service_id
                ),
                "variable_count": len(
                    environment_variables,
                ),
            },
        )

        payload = {
            "envVars": [
                {
                    "key": key,
                    "value": value,
                }
                for key, value in (
                    environment_variables.items()
                )
            ],
        }

        async with httpx.AsyncClient(
            timeout=(
                self.timeout_seconds
            ),
        ) as client:
            response = (
                await client.put(
                    (
                        f"{self.api_base_url}"
                        f"/services/{service_id}"
                        "/env-vars"
                    ),
                    headers=(
                        self._headers()
                    ),
                    json=payload,
                )
            )

            response.raise_for_status()

        logger.info(
            "render_update_environment_variables_completed",
            extra={
                "service_id": (
                    service_id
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
                f"Bearer {self.api_key}"
            ),
            "Content-Type": (
                "application/json"
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_render_provider(
    api_key: str,
) -> RenderProvider:
    return RenderProvider(
        api_key=api_key,
    )