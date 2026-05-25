"""
=========================================================
Git Commit Manager
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from git import Actor
from git import Repo

from autocto_repo_service.git.operations import (
    GitOperations,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Commit Type
=========================================================
"""


class CommitType(
    str,
    Enum,
):
    """
    Conventional commit types.
    """

    FEAT = "feat"

    FIX = "fix"

    REFACTOR = (
        "refactor"
    )

    DOCS = "docs"

    TEST = "test"

    CHORE = "chore"

    PERF = "perf"

    BUILD = "build"

    CI = "ci"


"""
=========================================================
Commit Request
=========================================================
"""


@dataclass(slots=True)
class CommitRequest:
    """
    Structured commit request.
    """

    repository: str

    title: str

    commit_type: (
        CommitType
    )

    scope: (
        str | None
    )

    description: (
        str | None
    )

    files: list[str]

    author_name: str

    author_email: str

    push: bool = False

    metadata: dict[
        str,
        Any,
    ] | None = None


"""
=========================================================
Commit Result
=========================================================
"""


@dataclass(slots=True)
class CommitResult:
    """
    Commit execution result.
    """

    success: bool

    repository: str

    commit_hash: (
        str | None
    )

    branch: str

    committed_files: list[
        str
    ]

    message: str

    committed_at: datetime

    pushed: bool

    error: (
        str | None
    ) = None


"""
=========================================================
Git Commit Manager
=========================================================
"""


class GitCommitManager:
    """
    High-level commit orchestration manager.
    """

    def __init__(
        self,
        *,
        operations: (
            GitOperations
        ),
    ) -> None:
        self._operations = (
            operations
        )

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Commit Message
    =====================================================
    """

    def build_message(
        self,
        *,
        commit_type: (
            CommitType
        ),
        title: str,
        scope: (
            str | None
        ) = None,
        description: (
            str | None
        ) = None,
    ) -> str:
        """
        Build conventional commit message.
        """

        prefix = (
            commit_type.value
        )

        if scope:
            prefix = (
                f"{prefix}"
                f"({scope})"
            )

        headline = (
            f"{prefix}: "
            f"{title.strip()}"
        )

        if not description:
            return headline

        return (
            f"{headline}\n\n"
            f"{description.strip()}"
        )

    """
    =====================================================
    Commit
    =====================================================
    """

    async def commit(
        self,
        request: (
            CommitRequest
        ),
    ) -> CommitResult:
        """
        Execute repository commit workflow.
        """

        committed_at = (
            datetime.now(
                UTC
            )
        )

        try:
            repo = (
                self._operations.open_repository(
                    request.repository
                )
            )

            branch = (
                repo.active_branch.name
            )

            commit_message = (
                self.build_message(
                    commit_type=(
                        request.commit_type
                    ),
                    title=(
                        request.title
                    ),
                    scope=(
                        request.scope
                    ),
                    description=(
                        request.description
                    ),
                )
            )

            staged_files = (
                await self._stage_files(
                    repo=repo,
                    files=(
                        request.files
                    ),
                )
            )

            if not staged_files:
                return (
                    CommitResult(
                        success=False,
                        repository=(
                            request.repository
                        ),
                        commit_hash=None,
                        branch=branch,
                        committed_files=[],
                        message=(
                            commit_message
                        ),
                        committed_at=(
                            committed_at
                        ),
                        pushed=False,
                        error=(
                            "No files staged"
                        ),
                    )
                )

            async with self._lock:
                actor = Actor(
                    request.author_name,
                    request.author_email,
                )

                commit = (
                    await asyncio.to_thread(
                        repo.index.commit,
                        commit_message,
                        author=actor,
                        committer=actor,
                    )
                )

            pushed = False

            if request.push:
                push_result = (
                    await self._operations.push(
                        repository=(
                            request.repository
                        ),
                    )
                )

                pushed = (
                    push_result.success
                )

            logger.info(
                "Repository committed",
                extra={
                    "repository": (
                        request.repository
                    ),
                    "commit_hash": (
                        commit.hexsha
                    ),
                    "branch": branch,
                },
            )

            return CommitResult(
                success=True,
                repository=(
                    request.repository
                ),
                commit_hash=(
                    commit.hexsha
                ),
                branch=branch,
                committed_files=(
                    staged_files
                ),
                message=(
                    commit_message
                ),
                committed_at=(
                    committed_at
                ),
                pushed=pushed,
            )

        except Exception as error:
            logger.exception(
                "Commit workflow failed",
                exc_info=error,
            )

            return CommitResult(
                success=False,
                repository=(
                    request.repository
                ),
                commit_hash=None,
                branch="unknown",
                committed_files=[],
                message=request.title,
                committed_at=(
                    committed_at
                ),
                pushed=False,
                error=str(
                    error
                ),
            )

    """
    =====================================================
    Staging
    =====================================================
    """

    async def _stage_files(
        self,
        *,
        repo: Repo,
        files: list[str],
    ) -> list[str]:
        """
        Stage repository files.
        """

        staged: list[
            str
        ] = []

        repository_root = Path(
            repo.working_tree_dir
            or "."
        )

        for file_path in files:
            path = (
                repository_root
                / file_path
            )

            if not path.exists():
                logger.warning(
                    "Commit file missing",
                    extra={
                        "path": (
                            file_path
                        )
                    },
                )

                continue

            await asyncio.to_thread(
                repo.git.add,
                file_path,
            )

            staged.append(
                file_path
            )

        return staged

    """
    =====================================================
    Amend
    =====================================================
    """

    async def amend_last_commit(
        self,
        *,
        repository: str,
        message: (
            str | None
        ) = None,
    ) -> CommitResult:
        """
        Amend latest repository commit.
        """

        committed_at = (
            datetime.now(
                UTC
            )
        )

        try:
            repo = (
                self._operations.open_repository(
                    repository
                )
            )

            branch = (
                repo.active_branch.name
            )

            original = (
                repo.head.commit
            )

            amend_args = [
                "--amend",
                "--no-edit",
            ]

            if message:
                amend_args = [
                    "--amend",
                    "-m",
                    message,
                ]

            await asyncio.to_thread(
                repo.git.commit,
                *amend_args,
            )

            amended = (
                repo.head.commit
            )

            logger.info(
                "Commit amended",
                extra={
                    "repository": (
                        repository
                    ),
                    "commit_hash": (
                        amended.hexsha
                    ),
                },
            )

            return CommitResult(
                success=True,
                repository=(
                    repository
                ),
                commit_hash=(
                    amended.hexsha
                ),
                branch=branch,
                committed_files=[],
                message=(
                    amended.message.strip()
                ),
                committed_at=(
                    committed_at
                ),
                pushed=False,
            )

        except Exception as error:
            logger.exception(
                "Commit amend failed",
                exc_info=error,
            )

            return CommitResult(
                success=False,
                repository=(
                    repository
                ),
                commit_hash=None,
                branch="unknown",
                committed_files=[],
                message=(
                    message
                    or ""
                ),
                committed_at=(
                    committed_at
                ),
                pushed=False,
                error=str(
                    error
                ),
            )

    """
    =====================================================
    Diff
    =====================================================
    """

    async def diff(
        self,
        *,
        repository: str,
        staged: bool = False,
    ) -> str:
        """
        Retrieve repository diff.
        """

        repo = (
            self._operations.open_repository(
                repository
            )
        )

        if staged:
            return await asyncio.to_thread(
                repo.git.diff,
                "--cached",
            )

        return await asyncio.to_thread(
            repo.git.diff
        )

    """
    =====================================================
    Validation
    =====================================================
    """

    def validate_commit_request(
        self,
        request: (
            CommitRequest
        ),
    ) -> bool:
        """
        Validate commit request.
        """

        if not (
            request.repository
        ):
            return False

        if not (
            request.title
        ):
            return False

        if not (
            request.files
        ):
            return False

        return True

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: (
            CommitResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize commit result.
        """

        return {
            "success": (
                result.success
            ),
            "repository": (
                result.repository
            ),
            "commit_hash": (
                result.commit_hash
            ),
            "branch": (
                result.branch
            ),
            "committed_files": (
                result.committed_files
            ),
            "message": (
                result.message
            ),
            "committed_at": (
                result.committed_at.isoformat()
            ),
            "pushed": (
                result.pushed
            ),
            "error": (
                result.error
            ),
        }

    def serialize_request(
        self,
        request: (
            CommitRequest
        ),
    ) -> dict[str, Any]:
        """
        Serialize commit request.
        """

        return {
            "repository": (
                request.repository
            ),
            "title": (
                request.title
            ),
            "commit_type": (
                request.commit_type.value
            ),
            "scope": (
                request.scope
            ),
            "description": (
                request.description
            ),
            "files": (
                request.files
            ),
            "author_name": (
                request.author_name
            ),
            "author_email": (
                request.author_email
            ),
            "push": (
                request.push
            ),
            "metadata": (
                request.metadata
                or {}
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
        Build commit diagnostics.
        """

        return {
            "manager": (
                "GitCommitManager"
            ),
            "conventional_commits": True,
            "supported_types": [
                item.value
                for item in (
                    CommitType
                )
            ],
        }


"""
=========================================================
Factory
=========================================================
"""


def create_git_commit_manager(
    *,
    operations: (
        GitOperations
    ),
) -> (
    GitCommitManager
):
    """
    Build git commit manager.
    """

    return (
        GitCommitManager(
            operations=operations
        )
    )