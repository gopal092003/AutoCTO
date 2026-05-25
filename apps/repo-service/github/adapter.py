"""
=========================================================
GitHub Adapter
=========================================================
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any

import httpx


logger = logging.getLogger(
    __name__
)


"""
=========================================================
GitHub Repository
=========================================================
"""


@dataclass(slots=True)
class GitHubRepository:
    """
    GitHub repository metadata.
    """

    repository_id: int

    name: str

    full_name: str

    private: bool

    default_branch: str

    clone_url: str

    ssh_url: str

    html_url: str

    created_at: datetime

    updated_at: datetime

    metadata: dict[
        str,
        Any,
    ]


"""
=========================================================
Pull Request
=========================================================
"""


@dataclass(slots=True)
class PullRequest:
    """
    GitHub pull request metadata.
    """

    pull_request_id: int

    number: int

    title: str

    body: str

    state: str

    branch: str

    base_branch: str

    author: str

    html_url: str

    created_at: datetime

    updated_at: datetime


"""
=========================================================
GitHub Result
=========================================================
"""


@dataclass(slots=True)
class GitHubResult:
    """
    GitHub operation result.
    """

    success: bool

    operation: str

    executed_at: datetime

    metadata: dict[
        str,
        Any,
    ]

    error: (
        str | None
    ) = None


"""
=========================================================
GitHub Adapter
=========================================================
"""


class GitHubAdapter:
    """
    Async GitHub API adapter.
    """

    BASE_URL = (
        "https://api.github.com"
    )

    def __init__(
        self,
        *,
        token: str,
        timeout: int = 30,
    ) -> None:
        self._token = token

        self._client = (
            httpx.AsyncClient(
                timeout=timeout,
                headers={
                    "Authorization": (
                        f"Bearer {token}"
                    ),
                    "Accept": (
                        "application/vnd.github+json"
                    ),
                    "User-Agent": (
                        "AutoCTO"
                    ),
                },
            )
        )

    """
    =====================================================
    Repository APIs
    =====================================================
    """

    async def get_repository(
        self,
        *,
        owner: str,
        repository: str,
    ) -> (
        GitHubRepository
    ):
        """
        Retrieve GitHub repository metadata.
        """

        response = (
            await self._client.get(
                (
                    f"{self.BASE_URL}"
                    f"/repos/"
                    f"{owner}/"
                    f"{repository}"
                )
            )
        )

        response.raise_for_status()

        payload = (
            response.json()
        )

        return (
            self._deserialize_repository(
                payload
            )
        )

    async def create_repository(
        self,
        *,
        name: str,
        private: bool = True,
        description: (
            str | None
        ) = None,
        organization: (
            str | None
        ) = None,
    ) -> GitHubResult:
        """
        Create GitHub repository.
        """

        body = {
            "name": name,
            "private": private,
            "description": (
                description
                or ""
            ),
        }

        if organization:
            endpoint = (
                f"{self.BASE_URL}"
                f"/orgs/"
                f"{organization}"
                "/repos"
            )

        else:
            endpoint = (
                f"{self.BASE_URL}"
                "/user/repos"
            )

        try:
            response = (
                await self._client.post(
                    endpoint,
                    json=body,
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

            logger.info(
                "GitHub repository created",
                extra={
                    "repository": (
                        payload[
                            "full_name"
                        ]
                    )
                },
            )

            return (
                GitHubResult(
                    success=True,
                    operation=(
                        "create_repository"
                    ),
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "repository": (
                            payload[
                                "full_name"
                            ]
                        ),
                        "url": (
                            payload[
                                "html_url"
                            ]
                        ),
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "GitHub repository creation failed",
                exc_info=error,
            )

            return (
                GitHubResult(
                    success=False,
                    operation=(
                        "create_repository"
                    ),
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={},
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    Pull Requests
    =====================================================
    """

    async def create_pull_request(
        self,
        *,
        owner: str,
        repository: str,
        title: str,
        head: str,
        base: str,
        body: str = "",
    ) -> (
        PullRequest
    ):
        """
        Create GitHub pull request.
        """

        response = (
            await self._client.post(
                (
                    f"{self.BASE_URL}"
                    f"/repos/"
                    f"{owner}/"
                    f"{repository}"
                    "/pulls"
                ),
                json={
                    "title": title,
                    "head": head,
                    "base": base,
                    "body": body,
                },
            )
        )

        response.raise_for_status()

        payload = (
            response.json()
        )

        logger.info(
            "GitHub pull request created",
            extra={
                "repository": (
                    f"{owner}/"
                    f"{repository}"
                ),
                "number": (
                    payload[
                        "number"
                    ]
                ),
            },
        )

        return (
            self._deserialize_pull_request(
                payload
            )
        )

    async def merge_pull_request(
        self,
        *,
        owner: str,
        repository: str,
        pull_request: int,
        method: str = "merge",
    ) -> GitHubResult:
        """
        Merge GitHub pull request.
        """

        try:
            response = (
                await self._client.put(
                    (
                        f"{self.BASE_URL}"
                        f"/repos/"
                        f"{owner}/"
                        f"{repository}"
                        f"/pulls/"
                        f"{pull_request}"
                        "/merge"
                    ),
                    json={
                        "merge_method": (
                            method
                        )
                    },
                )
            )

            response.raise_for_status()

            payload = (
                response.json()
            )

            logger.info(
                "Pull request merged",
                extra={
                    "repository": (
                        f"{owner}/"
                        f"{repository}"
                    ),
                    "pull_request": (
                        pull_request
                    ),
                },
            )

            return (
                GitHubResult(
                    success=True,
                    operation="merge_pr",
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "merged": (
                            payload.get(
                                "merged",
                                False,
                            )
                        ),
                        "message": (
                            payload.get(
                                "message",
                                "",
                            )
                        ),
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "Pull request merge failed",
                exc_info=error,
            )

            return (
                GitHubResult(
                    success=False,
                    operation="merge_pr",
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={},
                    error=str(
                        error
                    ),
                )
            )

    async def list_pull_requests(
        self,
        *,
        owner: str,
        repository: str,
        state: str = "open",
    ) -> list[
        PullRequest
    ]:
        """
        Retrieve repository pull requests.
        """

        response = (
            await self._client.get(
                (
                    f"{self.BASE_URL}"
                    f"/repos/"
                    f"{owner}/"
                    f"{repository}"
                    "/pulls"
                ),
                params={
                    "state": state
                },
            )
        )

        response.raise_for_status()

        payload = (
            response.json()
        )

        return [
            self._deserialize_pull_request(
                item
            )
            for item in payload
        ]

    """
    =====================================================
    Branches
    =====================================================
    """

    async def create_branch(
        self,
        *,
        owner: str,
        repository: str,
        branch: str,
        source_branch: str,
    ) -> GitHubResult:
        """
        Create GitHub branch reference.
        """

        try:
            source = (
                await self._client.get(
                    (
                        f"{self.BASE_URL}"
                        f"/repos/"
                        f"{owner}/"
                        f"{repository}"
                        f"/git/ref/"
                        f"heads/"
                        f"{source_branch}"
                    )
                )
            )

            source.raise_for_status()

            source_payload = (
                source.json()
            )

            sha = (
                source_payload[
                    "object"
                ]["sha"]
            )

            response = (
                await self._client.post(
                    (
                        f"{self.BASE_URL}"
                        f"/repos/"
                        f"{owner}/"
                        f"{repository}"
                        "/git/refs"
                    ),
                    json={
                        "ref": (
                            f"refs/heads/"
                            f"{branch}"
                        ),
                        "sha": sha,
                    },
                )
            )

            response.raise_for_status()

            logger.info(
                "GitHub branch created",
                extra={
                    "repository": (
                        f"{owner}/"
                        f"{repository}"
                    ),
                    "branch": branch,
                },
            )

            return (
                GitHubResult(
                    success=True,
                    operation=(
                        "create_branch"
                    ),
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "branch": branch,
                        "sha": sha,
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "GitHub branch creation failed",
                exc_info=error,
            )

            return (
                GitHubResult(
                    success=False,
                    operation=(
                        "create_branch"
                    ),
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={},
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    Commits
    =====================================================
    """

    async def latest_commit(
        self,
        *,
        owner: str,
        repository: str,
        branch: str,
    ) -> dict[
        str,
        Any,
    ]:
        """
        Retrieve latest branch commit.
        """

        response = (
            await self._client.get(
                (
                    f"{self.BASE_URL}"
                    f"/repos/"
                    f"{owner}/"
                    f"{repository}"
                    "/commits/"
                    f"{branch}"
                )
            )
        )

        response.raise_for_status()

        return response.json()

    """
    =====================================================
    Repository Contents
    =====================================================
    """

    async def contents(
        self,
        *,
        owner: str,
        repository: str,
        path: str = "",
        branch: (
            str | None
        ) = None,
    ) -> list[
        dict[str, Any]
    ]:
        """
        Retrieve repository contents.
        """

        params = {}

        if branch:
            params["ref"] = (
                branch
            )

        response = (
            await self._client.get(
                (
                    f"{self.BASE_URL}"
                    f"/repos/"
                    f"{owner}/"
                    f"{repository}"
                    "/contents/"
                    f"{path}"
                ),
                params=params,
            )
        )

        response.raise_for_status()

        payload = (
            response.json()
        )

        if isinstance(
            payload,
            list,
        ):
            return payload

        return [payload]

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _deserialize_repository(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> (
        GitHubRepository
    ):
        """
        Deserialize repository payload.
        """

        return (
            GitHubRepository(
                repository_id=(
                    payload["id"]
                ),
                name=(
                    payload["name"]
                ),
                full_name=(
                    payload[
                        "full_name"
                    ]
                ),
                private=(
                    payload[
                        "private"
                    ]
                ),
                default_branch=(
                    payload[
                        "default_branch"
                    ]
                ),
                clone_url=(
                    payload[
                        "clone_url"
                    ]
                ),
                ssh_url=(
                    payload[
                        "ssh_url"
                    ]
                ),
                html_url=(
                    payload[
                        "html_url"
                    ]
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
                updated_at=(
                    datetime.fromisoformat(
                        payload[
                            "updated_at"
                        ].replace(
                            "Z",
                            "+00:00",
                        )
                    )
                ),
                metadata=payload,
            )
        )

    def _deserialize_pull_request(
        self,
        payload: dict[
            str,
            Any,
        ],
    ) -> PullRequest:
        """
        Deserialize pull request payload.
        """

        return (
            PullRequest(
                pull_request_id=(
                    payload["id"]
                ),
                number=(
                    payload[
                        "number"
                    ]
                ),
                title=(
                    payload[
                        "title"
                    ]
                ),
                body=(
                    payload.get(
                        "body",
                        "",
                    )
                ),
                state=(
                    payload[
                        "state"
                    ]
                ),
                branch=(
                    payload[
                        "head"
                    ]["ref"]
                ),
                base_branch=(
                    payload[
                        "base"
                    ]["ref"]
                ),
                author=(
                    payload[
                        "user"
                    ]["login"]
                ),
                html_url=(
                    payload[
                        "html_url"
                    ]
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
                updated_at=(
                    datetime.fromisoformat(
                        payload[
                            "updated_at"
                        ].replace(
                            "Z",
                            "+00:00",
                        )
                    )
                ),
            )
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_repository(
        self,
        repository: (
            GitHubRepository
        ),
    ) -> dict[str, Any]:
        """
        Serialize repository metadata.
        """

        return {
            "repository_id": (
                repository.repository_id
            ),
            "name": (
                repository.name
            ),
            "full_name": (
                repository.full_name
            ),
            "private": (
                repository.private
            ),
            "default_branch": (
                repository.default_branch
            ),
            "clone_url": (
                repository.clone_url
            ),
            "ssh_url": (
                repository.ssh_url
            ),
            "html_url": (
                repository.html_url
            ),
            "created_at": (
                repository.created_at.isoformat()
            ),
            "updated_at": (
                repository.updated_at.isoformat()
            ),
        }

    def serialize_pull_request(
        self,
        pull_request: (
            PullRequest
        ),
    ) -> dict[str, Any]:
        """
        Serialize pull request.
        """

        return {
            "pull_request_id": (
                pull_request.pull_request_id
            ),
            "number": (
                pull_request.number
            ),
            "title": (
                pull_request.title
            ),
            "body": (
                pull_request.body
            ),
            "state": (
                pull_request.state
            ),
            "branch": (
                pull_request.branch
            ),
            "base_branch": (
                pull_request.base_branch
            ),
            "author": (
                pull_request.author
            ),
            "html_url": (
                pull_request.html_url
            ),
            "created_at": (
                pull_request.created_at.isoformat()
            ),
            "updated_at": (
                pull_request.updated_at.isoformat()
            ),
        }

    def serialize_result(
        self,
        result: (
            GitHubResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize GitHub result.
        """

        return {
            "success": (
                result.success
            ),
            "operation": (
                result.operation
            ),
            "executed_at": (
                result.executed_at.isoformat()
            ),
            "metadata": (
                result.metadata
            ),
            "error": (
                result.error
            ),
        }

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def close(
        self,
    ) -> None:
        """
        Close HTTP client.
        """

        await self._client.aclose()

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build adapter diagnostics.
        """

        return {
            "base_url": (
                self.BASE_URL
            ),
            "authenticated": bool(
                self._token
            ),
            "transport": "httpx",
        }


"""
=========================================================
Factory
=========================================================
"""


def create_github_adapter(
    *,
    token: str,
) -> GitHubAdapter:
    """
    Build GitHub adapter.
    """

    return GitHubAdapter(
        token=token
    )