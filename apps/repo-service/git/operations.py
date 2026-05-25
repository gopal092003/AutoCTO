"""
=========================================================
Git Repository Operations
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
import shutil
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

import git
from git import Repo
from git.exc import (
    GitCommandError,
)
from git.exc import (
    InvalidGitRepositoryError,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Git Operation Result
=========================================================
"""


@dataclass(slots=True)
class GitOperationResult:
    """
    Generic git operation result.
    """

    success: bool

    repository: str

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
Commit Metadata
=========================================================
"""


@dataclass(slots=True)
class CommitMetadata:
    """
    Repository commit metadata.
    """

    commit_hash: str

    author: str

    email: str

    message: str

    committed_at: datetime


"""
=========================================================
Repository Status
=========================================================
"""


@dataclass(slots=True)
class RepositoryStatus:
    """
    Repository working tree status.
    """

    branch: str

    clean: bool

    modified: list[str]

    untracked: list[str]

    staged: list[str]

    ahead: int

    behind: int


"""
=========================================================
Git Operations
=========================================================
"""


class GitOperations:
    """
    Git repository lifecycle operations.
    """

    def __init__(
        self,
        *,
        workspace: str,
    ) -> None:
        self._workspace = Path(
            workspace
        )

        self._workspace.mkdir(
            parents=True,
            exist_ok=True,
        )

        self._lock = (
            asyncio.Lock()
        )

    """
    =====================================================
    Repository Utilities
    =====================================================
    """

    def repository_path(
        self,
        repository: str,
    ) -> Path:
        """
        Build repository filesystem path.
        """

        sanitized = (
            repository.replace(
                "/",
                "_",
            )
            .replace(
                ":",
                "_",
            )
            .replace(
                ".git",
                "",
            )
        )

        return (
            self._workspace
            / sanitized
        )

    def open_repository(
        self,
        repository: str,
    ) -> Repo:
        """
        Open git repository.
        """

        path = (
            self.repository_path(
                repository
            )
        )

        if not path.exists():
            raise FileNotFoundError(
                (
                    "Repository not found: "
                    f"{path}"
                )
            )

        try:
            return Repo(path)

        except (
            InvalidGitRepositoryError
        ) as error:
            raise RuntimeError(
                (
                    "Invalid git repository: "
                    f"{path}"
                )
            ) from error

    """
    =====================================================
    Clone
    =====================================================
    """

    async def clone(
        self,
        *,
        repository: str,
        branch: str = "main",
        depth: (
            int | None
        ) = None,
    ) -> (
        GitOperationResult
    ):
        """
        Clone remote repository.
        """

        path = (
            self.repository_path(
                repository
            )
        )

        if path.exists():
            logger.warning(
                "Repository already cloned",
                extra={
                    "repository": (
                        repository
                    )
                },
            )

            return (
                GitOperationResult(
                    success=True,
                    repository=(
                        repository
                    ),
                    operation="clone",
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "path": str(
                            path
                        ),
                        "cached": True,
                    },
                )
            )

        clone_kwargs: dict[
            str,
            Any,
        ] = {
            "branch": branch,
        }

        if depth:
            clone_kwargs[
                "depth"
            ] = depth

        try:
            async with self._lock:
                await asyncio.to_thread(
                    Repo.clone_from,
                    repository,
                    path,
                    **clone_kwargs,
                )

            logger.info(
                "Repository cloned",
                extra={
                    "repository": (
                        repository
                    ),
                    "branch": branch,
                },
            )

            return (
                GitOperationResult(
                    success=True,
                    repository=(
                        repository
                    ),
                    operation="clone",
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "path": str(
                            path
                        ),
                        "branch": branch,
                    },
                )
            )

        except (
            GitCommandError
        ) as error:
            logger.exception(
                "Repository clone failed",
                exc_info=error,
            )

            return (
                GitOperationResult(
                    success=False,
                    repository=(
                        repository
                    ),
                    operation="clone",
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
    Pull
    =====================================================
    """

    async def pull(
        self,
        *,
        repository: str,
        remote: str = "origin",
        branch: (
            str | None
        ) = None,
    ) -> (
        GitOperationResult
    ):
        """
        Pull latest repository changes.
        """

        try:
            repo = (
                self.open_repository(
                    repository
                )
            )

            target_branch = (
                branch
                or repo.active_branch.name
            )

            await asyncio.to_thread(
                repo.remotes[
                    remote
                ].pull,
                target_branch,
            )

            logger.info(
                "Repository pulled",
                extra={
                    "repository": (
                        repository
                    ),
                    "branch": (
                        target_branch
                    ),
                },
            )

            return (
                GitOperationResult(
                    success=True,
                    repository=(
                        repository
                    ),
                    operation="pull",
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "branch": (
                            target_branch
                        ),
                        "remote": (
                            remote
                        ),
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "Repository pull failed",
                exc_info=error,
            )

            return (
                GitOperationResult(
                    success=False,
                    repository=(
                        repository
                    ),
                    operation="pull",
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
    Checkout
    =====================================================
    """

    async def checkout(
        self,
        *,
        repository: str,
        branch: str,
        create: bool = False,
    ) -> (
        GitOperationResult
    ):
        """
        Checkout repository branch.
        """

        try:
            repo = (
                self.open_repository(
                    repository
                )
            )

            if create:
                await asyncio.to_thread(
                    repo.git.checkout,
                    "-b",
                    branch,
                )

            else:
                await asyncio.to_thread(
                    repo.git.checkout,
                    branch,
                )

            logger.info(
                "Repository branch checked out",
                extra={
                    "repository": (
                        repository
                    ),
                    "branch": branch,
                },
            )

            return (
                GitOperationResult(
                    success=True,
                    repository=(
                        repository
                    ),
                    operation="checkout",
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "branch": branch,
                        "created": create,
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "Repository checkout failed",
                exc_info=error,
            )

            return (
                GitOperationResult(
                    success=False,
                    repository=(
                        repository
                    ),
                    operation="checkout",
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
    Commit
    =====================================================
    """

    async def commit(
        self,
        *,
        repository: str,
        message: str,
        author_name: str = (
            "AutoCTO"
        ),
        author_email: str = (
            "bot@autocto.ai"
        ),
    ) -> (
        GitOperationResult
    ):
        """
        Commit staged repository changes.
        """

        try:
            repo = (
                self.open_repository(
                    repository
                )
            )

            if not repo.is_dirty(
                untracked_files=True
            ):
                return (
                    GitOperationResult(
                        success=True,
                        repository=(
                            repository
                        ),
                        operation="commit",
                        executed_at=(
                            datetime.now(
                                UTC
                            )
                        ),
                        metadata={
                            "skipped": True,
                            "reason": (
                                "no_changes"
                            ),
                        },
                    )
                )

            await asyncio.to_thread(
                repo.git.add,
                A=True,
            )

            actor = git.Actor(
                author_name,
                author_email,
            )

            commit = (
                await asyncio.to_thread(
                    repo.index.commit,
                    message,
                    author=actor,
                    committer=actor,
                )
            )

            logger.info(
                "Repository committed",
                extra={
                    "repository": (
                        repository
                    ),
                    "commit": (
                        commit.hexsha
                    ),
                },
            )

            return (
                GitOperationResult(
                    success=True,
                    repository=(
                        repository
                    ),
                    operation="commit",
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "commit_hash": (
                            commit.hexsha
                        ),
                        "message": (
                            message
                        ),
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "Repository commit failed",
                exc_info=error,
            )

            return (
                GitOperationResult(
                    success=False,
                    repository=(
                        repository
                    ),
                    operation="commit",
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
    Push
    =====================================================
    """

    async def push(
        self,
        *,
        repository: str,
        remote: str = "origin",
        branch: (
            str | None
        ) = None,
        force: bool = False,
    ) -> (
        GitOperationResult
    ):
        """
        Push repository changes.
        """

        try:
            repo = (
                self.open_repository(
                    repository
                )
            )

            target_branch = (
                branch
                or repo.active_branch.name
            )

            push_args = []

            if force:
                push_args.append(
                    "--force"
                )

            await asyncio.to_thread(
                repo.remotes[
                    remote
                ].push,
                target_branch,
                *push_args,
            )

            logger.info(
                "Repository pushed",
                extra={
                    "repository": (
                        repository
                    ),
                    "branch": (
                        target_branch
                    ),
                },
            )

            return (
                GitOperationResult(
                    success=True,
                    repository=(
                        repository
                    ),
                    operation="push",
                    executed_at=(
                        datetime.now(
                            UTC
                        )
                    ),
                    metadata={
                        "branch": (
                            target_branch
                        ),
                        "remote": (
                            remote
                        ),
                        "force": force,
                    },
                )
            )

        except Exception as error:
            logger.exception(
                "Repository push failed",
                exc_info=error,
            )

            return (
                GitOperationResult(
                    success=False,
                    repository=(
                        repository
                    ),
                    operation="push",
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
    Status
    =====================================================
    """

    async def status(
        self,
        repository: str,
    ) -> RepositoryStatus:
        """
        Retrieve repository status.
        """

        repo = self.open_repository(
            repository
        )

        modified = [
            item.a_path
            for item in (
                repo.index.diff(
                    None
                )
            )
        ]

        staged = [
            item.a_path
            for item in (
                repo.index.diff(
                    "HEAD"
                )
            )
        ]

        untracked = list(
            repo.untracked_files
        )

        ahead = 0
        behind = 0

        try:
            tracking = (
                repo.active_branch.tracking_branch()
            )

            if tracking:
                ahead = sum(
                    1
                    for _ in (
                        repo.iter_commits(
                            (
                                f"{tracking}.."
                                "HEAD"
                            )
                        )
                    )
                )

                behind = sum(
                    1
                    for _ in (
                        repo.iter_commits(
                            (
                                "HEAD.."
                                f"{tracking}"
                            )
                        )
                    )
                )

        except Exception:
            logger.debug(
                "Tracking status unavailable"
            )

        return RepositoryStatus(
            branch=(
                repo.active_branch.name
            ),
            clean=not repo.is_dirty(
                untracked_files=True
            ),
            modified=modified,
            untracked=untracked,
            staged=staged,
            ahead=ahead,
            behind=behind,
        )

    """
    =====================================================
    History
    =====================================================
    """

    async def history(
        self,
        *,
        repository: str,
        limit: int = 20,
    ) -> list[
        CommitMetadata
    ]:
        """
        Retrieve repository commit history.
        """

        repo = self.open_repository(
            repository
        )

        commits = (
            await asyncio.to_thread(
                lambda: list(
                    repo.iter_commits(
                        max_count=limit
                    )
                )
            )
        )

        history: list[
            CommitMetadata
        ] = []

        for commit in commits:
            history.append(
                CommitMetadata(
                    commit_hash=(
                        commit.hexsha
                    ),
                    author=(
                        commit.author.name
                    ),
                    email=(
                        commit.author.email
                    ),
                    message=(
                        commit.message.strip()
                    ),
                    committed_at=(
                        datetime.fromtimestamp(
                            commit.committed_date,
                            tz=UTC,
                        )
                    ),
                )
            )

        return history

    """
    =====================================================
    Cleanup
    =====================================================
    """

    async def delete_repository(
        self,
        repository: str,
    ) -> bool:
        """
        Delete local repository clone.
        """

        path = (
            self.repository_path(
                repository
            )
        )

        if not path.exists():
            return False

        try:
            await asyncio.to_thread(
                shutil.rmtree,
                path,
            )

            logger.warning(
                "Repository deleted",
                extra={
                    "repository": (
                        repository
                    )
                },
            )

            return True

        except Exception as error:
            logger.exception(
                "Repository deletion failed",
                exc_info=error,
            )

            return False

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: (
            GitOperationResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize operation result.
        """

        return {
            "success": (
                result.success
            ),
            "repository": (
                result.repository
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

    def serialize_status(
        self,
        status: (
            RepositoryStatus
        ),
    ) -> dict[str, Any]:
        """
        Serialize repository status.
        """

        return {
            "branch": (
                status.branch
            ),
            "clean": (
                status.clean
            ),
            "modified": (
                status.modified
            ),
            "untracked": (
                status.untracked
            ),
            "staged": (
                status.staged
            ),
            "ahead": (
                status.ahead
            ),
            "behind": (
                status.behind
            ),
        }

    def serialize_commit(
        self,
        commit: (
            CommitMetadata
        ),
    ) -> dict[str, Any]:
        """
        Serialize commit metadata.
        """

        return {
            "commit_hash": (
                commit.commit_hash
            ),
            "author": (
                commit.author
            ),
            "email": (
                commit.email
            ),
            "message": (
                commit.message
            ),
            "committed_at": (
                commit.committed_at.isoformat()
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
        Build repository diagnostics.
        """

        repositories = []

        for path in (
            self._workspace.glob(
                "*"
            )
        ):
            if (
                path.is_dir()
            ):
                repositories.append(
                    path.name
                )

        return {
            "workspace": str(
                self._workspace
            ),
            "repositories": (
                repositories
            ),
            "repository_count": (
                len(
                    repositories
                )
            ),
        }


"""
=========================================================
Factory
=========================================================
"""


def create_git_operations(
    *,
    workspace: str,
) -> GitOperations:
    """
    Build git operations manager.
    """

    return GitOperations(
        workspace=workspace
    )