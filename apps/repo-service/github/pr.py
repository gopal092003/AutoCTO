"""
=========================================================
GitHub Pull Request Manager
=========================================================
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

from autocto_repo_service.github.adapter import (
    GitHubAdapter,
)
from autocto_repo_service.github.adapter import (
    PullRequest,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Pull Request Status
=========================================================
"""


class PullRequestStatus(
    str,
    Enum,
):
    """
    Pull request lifecycle state.
    """

    OPEN = "open"

    CLOSED = "closed"

    MERGED = "merged"

    DRAFT = "draft"


"""
=========================================================
Pull Request Review State
=========================================================
"""


class ReviewState(
    str,
    Enum,
):
    """
    Pull request review status.
    """

    APPROVED = (
        "APPROVED"
    )

    CHANGES_REQUESTED = (
        "CHANGES_REQUESTED"
    )

    COMMENTED = (
        "COMMENTED"
    )

    PENDING = (
        "PENDING"
    )


"""
=========================================================
Pull Request Review
=========================================================
"""


@dataclass(slots=True)
class PullRequestReview:
    """
    Pull request review metadata.
    """

    review_id: int

    reviewer: str

    state: ReviewState

    body: str

    submitted_at: datetime


"""
=========================================================
Pull Request Request
=========================================================
"""


@dataclass(slots=True)
class PullRequestRequest:
    """
    Pull request creation request.
    """

    owner: str

    repository: str

    title: str

    branch: str

    base_branch: str

    body: str

    draft: bool = False

    labels: list[
        str
    ] | None = None

    reviewers: list[
        str
    ] | None = None

    metadata: dict[
        str,
        Any,
    ] | None = None


"""
=========================================================
Pull Request Result
=========================================================
"""


@dataclass(slots=True)
class PullRequestResult:
    """
    Pull request workflow result.
    """

    success: bool

    repository: str

    number: (
        int | None
    )

    url: (
        str | None
    )

    branch: str

    base_branch: str

    created_at: datetime

    metadata: dict[
        str,
        Any,
    ]

    error: (
        str | None
    ) = None


"""
=========================================================
GitHub Pull Request Manager
=========================================================
"""


class GitHubPullRequestManager:
    """
    High-level GitHub pull request workflow manager.
    """

    def __init__(
        self,
        *,
        adapter: (
            GitHubAdapter
        ),
    ) -> None:
        self._adapter = (
            adapter
        )

    """
    =====================================================
    Pull Request Creation
    =====================================================
    """

    async def create(
        self,
        request: (
            PullRequestRequest
        ),
    ) -> (
        PullRequestResult
    ):
        """
        Create GitHub pull request workflow.
        """

        created_at = (
            datetime.now(
                UTC
            )
        )

        try:
            body = (
                self._build_body(
                    body=request.body,
                    metadata=(
                        request.metadata
                    ),
                )
            )

            pull_request = (
                await self._adapter.create_pull_request(
                    owner=(
                        request.owner
                    ),
                    repository=(
                        request.repository
                    ),
                    title=(
                        request.title
                    ),
                    head=(
                        request.branch
                    ),
                    base=(
                        request.base_branch
                    ),
                    body=body,
                )
            )

            if request.labels:
                await self.add_labels(
                    owner=(
                        request.owner
                    ),
                    repository=(
                        request.repository
                    ),
                    pull_request=(
                        pull_request.number
                    ),
                    labels=(
                        request.labels
                    ),
                )

            if request.reviewers:
                await self.request_reviewers(
                    owner=(
                        request.owner
                    ),
                    repository=(
                        request.repository
                    ),
                    pull_request=(
                        pull_request.number
                    ),
                    reviewers=(
                        request.reviewers
                    ),
                )

            logger.info(
                "Pull request workflow completed",
                extra={
                    "repository": (
                        f"{request.owner}/"
                        f"{request.repository}"
                    ),
                    "pull_request": (
                        pull_request.number
                    ),
                },
            )

            return (
                PullRequestResult(
                    success=True,
                    repository=(
                        request.repository
                    ),
                    number=(
                        pull_request.number
                    ),
                    url=(
                        pull_request.html_url
                    ),
                    branch=(
                        request.branch
                    ),
                    base_branch=(
                        request.base_branch
                    ),
                    created_at=(
                        created_at
                    ),
                    metadata={
                        "draft": (
                            request.draft
                        ),
                        "labels": (
                            request.labels
                            or []
                        ),
                        "reviewers": (
                            request.reviewers
                            or []
                        ),
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "Pull request creation failed",
                exc_info=error,
            )

            return (
                PullRequestResult(
                    success=False,
                    repository=(
                        request.repository
                    ),
                    number=None,
                    url=None,
                    branch=(
                        request.branch
                    ),
                    base_branch=(
                        request.base_branch
                    ),
                    created_at=(
                        created_at
                    ),
                    metadata={},
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    Pull Request Merge
    =====================================================
    """

    async def merge(
        self,
        *,
        owner: str,
        repository: str,
        pull_request: int,
        method: str = "squash",
    ) -> (
        PullRequestResult
    ):
        """
        Merge GitHub pull request.
        """

        created_at = (
            datetime.now(
                UTC
            )
        )

        try:
            result = (
                await self._adapter.merge_pull_request(
                    owner=owner,
                    repository=(
                        repository
                    ),
                    pull_request=(
                        pull_request
                    ),
                    method=method,
                )
            )

            return (
                PullRequestResult(
                    success=(
                        result.success
                    ),
                    repository=(
                        repository
                    ),
                    number=(
                        pull_request
                    ),
                    url=None,
                    branch="unknown",
                    base_branch="unknown",
                    created_at=(
                        created_at
                    ),
                    metadata={
                        "merge_method": (
                            method
                        ),
                        "result": (
                            result.metadata
                        ),
                    },
                    error=(
                        result.error
                    ),
                )
            )

        except Exception as error:
            logger.exception(
                "Pull request merge failed",
                exc_info=error,
            )

            return (
                PullRequestResult(
                    success=False,
                    repository=(
                        repository
                    ),
                    number=(
                        pull_request
                    ),
                    url=None,
                    branch="unknown",
                    base_branch="unknown",
                    created_at=(
                        created_at
                    ),
                    metadata={},
                    error=str(
                        error
                    ),
                )
            )

    """
    =====================================================
    Labels
    =====================================================
    """

    async def add_labels(
        self,
        *,
        owner: str,
        repository: str,
        pull_request: int,
        labels: list[
            str
        ],
    ) -> None:
        """
        Add labels to pull request.
        """

        response = (
            await self._adapter._client.post(
                (
                    f"{self._adapter.BASE_URL}"
                    f"/repos/"
                    f"{owner}/"
                    f"{repository}"
                    f"/issues/"
                    f"{pull_request}"
                    "/labels"
                ),
                json={
                    "labels": labels
                },
            )
        )

        response.raise_for_status()

        logger.info(
            "Pull request labels added",
            extra={
                "pull_request": (
                    pull_request
                ),
                "labels": labels,
            },
        )

    """
    =====================================================
    Reviewers
    =====================================================
    """

    async def request_reviewers(
        self,
        *,
        owner: str,
        repository: str,
        pull_request: int,
        reviewers: list[
            str
        ],
    ) -> None:
        """
        Request pull request reviewers.
        """

        response = (
            await self._adapter._client.post(
                (
                    f"{self._adapter.BASE_URL}"
                    f"/repos/"
                    f"{owner}/"
                    f"{repository}"
                    f"/pulls/"
                    f"{pull_request}"
                    "/requested_reviewers"
                ),
                json={
                    "reviewers": (
                        reviewers
                    )
                },
            )
        )

        response.raise_for_status()

        logger.info(
            "Pull request reviewers requested",
            extra={
                "pull_request": (
                    pull_request
                ),
                "reviewers": (
                    reviewers
                ),
            },
        )

    """
    =====================================================
    Reviews
    =====================================================
    """

    async def reviews(
        self,
        *,
        owner: str,
        repository: str,
        pull_request: int,
    ) -> list[
        PullRequestReview
    ]:
        """
        Retrieve pull request reviews.
        """

        response = (
            await self._adapter._client.get(
                (
                    f"{self._adapter.BASE_URL}"
                    f"/repos/"
                    f"{owner}/"
                    f"{repository}"
                    f"/pulls/"
                    f"{pull_request}"
                    "/reviews"
                )
            )
        )

        response.raise_for_status()

        payload = (
            response.json()
        )

        reviews: list[
            PullRequestReview
        ] = []

        for item in payload:
            state = (
                item.get(
                    "state",
                    "COMMENTED",
                )
            )

            try:
                review_state = (
                    ReviewState(
                        state
                    )
                )

            except Exception:
                review_state = (
                    ReviewState.COMMENTED
                )

            reviews.append(
                PullRequestReview(
                    review_id=(
                        item["id"]
                    ),
                    reviewer=(
                        item["user"][
                            "login"
                        ]
                    ),
                    state=(
                        review_state
                    ),
                    body=(
                        item.get(
                            "body",
                            "",
                        )
                    ),
                    submitted_at=(
                        datetime.fromisoformat(
                            item[
                                "submitted_at"
                            ].replace(
                                "Z",
                                "+00:00",
                            )
                        )
                    ),
                )
            )

        return reviews

    """
    =====================================================
    Pull Request Listing
    =====================================================
    """

    async def list(
        self,
        *,
        owner: str,
        repository: str,
        state: (
            PullRequestStatus
        ) = (
            PullRequestStatus.OPEN
        ),
    ) -> list[
        PullRequest
    ]:
        """
        Retrieve repository pull requests.
        """

        return (
            await self._adapter.list_pull_requests(
                owner=owner,
                repository=(
                    repository
                ),
                state=(
                    state.value
                ),
            )
        )

    """
    =====================================================
    Templates
    =====================================================
    """

    def _build_body(
        self,
        *,
        body: str,
        metadata: (
            dict[str, Any]
            | None
        ),
    ) -> str:
        """
        Build enriched pull request body.
        """

        sections = [body.strip()]

        if metadata:
            sections.append(
                "\n---\n"
            )

            sections.append(
                "### Metadata\n"
            )

            for (
                key,
                value,
            ) in metadata.items():
                sections.append(
                    (
                        f"- **{key}**: "
                        f"{value}"
                    )
                )

        return "\n".join(
            sections
        ).strip()

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: (
            PullRequestResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize pull request result.
        """

        return {
            "success": (
                result.success
            ),
            "repository": (
                result.repository
            ),
            "number": (
                result.number
            ),
            "url": (
                result.url
            ),
            "branch": (
                result.branch
            ),
            "base_branch": (
                result.base_branch
            ),
            "created_at": (
                result.created_at.isoformat()
            ),
            "metadata": (
                result.metadata
            ),
            "error": (
                result.error
            ),
        }

    def serialize_review(
        self,
        review: (
            PullRequestReview
        ),
    ) -> dict[str, Any]:
        """
        Serialize review metadata.
        """

        return {
            "review_id": (
                review.review_id
            ),
            "reviewer": (
                review.reviewer
            ),
            "state": (
                review.state.value
            ),
            "body": (
                review.body
            ),
            "submitted_at": (
                review.submitted_at.isoformat()
            ),
        }

    def serialize_pull_request(
        self,
        pull_request: (
            PullRequest
        ),
    ) -> dict[str, Any]:
        """
        Serialize pull request metadata.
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

    """
    =====================================================
    Diagnostics
    =====================================================
    """

    def snapshot(
        self,
    ) -> dict[str, Any]:
        """
        Build PR manager diagnostics.
        """

        return {
            "manager": (
                "GitHubPullRequestManager"
            ),
            "review_states": [
                state.value
                for state in (
                    ReviewState
                )
            ],
            "pull_request_states": [
                state.value
                for state in (
                    PullRequestStatus
                )
            ],
        }


"""
=========================================================
Factory
=========================================================
"""


def create_pull_request_manager(
    *,
    adapter: (
        GitHubAdapter
    ),
) -> (
    GitHubPullRequestManager
):
    """
    Build pull request manager.
    """

    return (
        GitHubPullRequestManager(
            adapter=adapter
        )
    )