"""
=========================================================
Git Branch Manager
=========================================================
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

from git import Head
from git import Repo

from autocto_repo_service.git.operations import (
    GitOperations,
)


logger = logging.getLogger(
    __name__
)


"""
=========================================================
Branch Type
=========================================================
"""


class BranchType(
    str,
    Enum,
):
    """
    Repository branch classification.
    """

    FEATURE = "feature"

    BUGFIX = "bugfix"

    HOTFIX = "hotfix"

    RELEASE = "release"

    CHORE = "chore"

    EXPERIMENT = (
        "experiment"
    )


"""
=========================================================
Branch Metadata
=========================================================
"""


@dataclass(slots=True)
class BranchMetadata:
    """
    Git branch metadata.
    """

    name: str

    commit_hash: str

    author: str

    message: str

    active: bool

    remote: bool

    created_at: datetime


"""
=========================================================
Branch Result
=========================================================
"""


@dataclass(slots=True)
class BranchResult:
    """
    Branch operation result.
    """

    success: bool

    repository: str

    branch: str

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
Git Branch Manager
=========================================================
"""


class GitBranchManager:
    """
    Repository branch orchestration manager.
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
    Naming
    =====================================================
    """

    def build_branch_name(
        self,
        *,
        branch_type: (
            BranchType
        ),
        slug: str,
    ) -> str:
        """
        Build normalized branch name.
        """

        normalized = (
            slug.strip()
            .lower()
            .replace(
                " ",
                "-",
            )
            .replace(
                "_",
                "-",
            )
        )

        return (
            f"{branch_type.value}/"
            f"{normalized}"
        )

    """
    =====================================================
    Create
    =====================================================
    """

    async def create(
        self,
        *,
        repository: str,
        branch: str,
        checkout: bool = True,
        from_branch: (
            str | None
        ) = None,
        push: bool = False,
    ) -> BranchResult:
        """
        Create repository branch.
        """

        executed_at = (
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

            if from_branch:
                await asyncio.to_thread(
                    repo.git.checkout,
                    from_branch,
                )

            async with self._lock:
                await asyncio.to_thread(
                    repo.git.branch,
                    branch,
                )

            if checkout:
                await asyncio.to_thread(
                    repo.git.checkout,
                    branch,
                )

            pushed = False

            if push:
                await asyncio.to_thread(
                    repo.git.push,
                    "--set-upstream",
                    "origin",
                    branch,
                )

                pushed = True

            logger.info(
                "Branch created",
                extra={
                    "repository": (
                        repository
                    ),
                    "branch": branch,
                },
            )

            return BranchResult(
                success=True,
                repository=(
                    repository
                ),
                branch=branch,
                operation="create",
                executed_at=(
                    executed_at
                ),
                metadata={
                    "checkout": (
                        checkout
                    ),
                    "from_branch": (
                        from_branch
                    ),
                    "pushed": pushed,
                },
            )

        except Exception as error:
            logger.exception(
                "Branch creation failed",
                exc_info=error,
            )

            return BranchResult(
                success=False,
                repository=(
                    repository
                ),
                branch=branch,
                operation="create",
                executed_at=(
                    executed_at
                ),
                metadata={},
                error=str(
                    error
                ),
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
    ) -> BranchResult:
        """
        Checkout repository branch.
        """

        executed_at = (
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

            await asyncio.to_thread(
                repo.git.checkout,
                branch,
            )

            logger.info(
                "Branch checked out",
                extra={
                    "repository": (
                        repository
                    ),
                    "branch": branch,
                },
            )

            return BranchResult(
                success=True,
                repository=(
                    repository
                ),
                branch=branch,
                operation="checkout",
                executed_at=(
                    executed_at
                ),
                metadata={},
            )

        except Exception as error:
            logger.exception(
                "Branch checkout failed",
                exc_info=error,
            )

            return BranchResult(
                success=False,
                repository=(
                    repository
                ),
                branch=branch,
                operation="checkout",
                executed_at=(
                    executed_at
                ),
                metadata={},
                error=str(
                    error
                ),
            )

    """
    =====================================================
    Merge
    =====================================================
    """

    async def merge(
        self,
        *,
        repository: str,
        source_branch: str,
        target_branch: str,
        push: bool = False,
    ) -> BranchResult:
        """
        Merge source branch into target branch.
        """

        executed_at = (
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

            await asyncio.to_thread(
                repo.git.checkout,
                target_branch,
            )

            await asyncio.to_thread(
                repo.git.merge,
                source_branch,
            )

            if push:
                await asyncio.to_thread(
                    repo.git.push,
                    "origin",
                    target_branch,
                )

            logger.info(
                "Branches merged",
                extra={
                    "repository": (
                        repository
                    ),
                    "source_branch": (
                        source_branch
                    ),
                    "target_branch": (
                        target_branch
                    ),
                },
            )

            return BranchResult(
                success=True,
                repository=(
                    repository
                ),
                branch=target_branch,
                operation="merge",
                executed_at=(
                    executed_at
                ),
                metadata={
                    "source_branch": (
                        source_branch
                    ),
                    "target_branch": (
                        target_branch
                    ),
                    "pushed": push,
                },
            )

        except Exception as error:
            logger.exception(
                "Branch merge failed",
                exc_info=error,
            )

            return BranchResult(
                success=False,
                repository=(
                    repository
                ),
                branch=target_branch,
                operation="merge",
                executed_at=(
                    executed_at
                ),
                metadata={
                    "source_branch": (
                        source_branch
                    )
                },
                error=str(
                    error
                ),
            )

    """
    =====================================================
    Delete
    =====================================================
    """

    async def delete(
        self,
        *,
        repository: str,
        branch: str,
        force: bool = False,
        remote: bool = False,
    ) -> BranchResult:
        """
        Delete repository branch.
        """

        executed_at = (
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

            if remote:
                await asyncio.to_thread(
                    repo.git.push,
                    "origin",
                    "--delete",
                    branch,
                )

            else:
                flag = (
                    "-D"
                    if force
                    else "-d"
                )

                await asyncio.to_thread(
                    repo.git.branch,
                    flag,
                    branch,
                )

            logger.warning(
                "Branch deleted",
                extra={
                    "repository": (
                        repository
                    ),
                    "branch": branch,
                    "remote": remote,
                },
            )

            return BranchResult(
                success=True,
                repository=(
                    repository
                ),
                branch=branch,
                operation="delete",
                executed_at=(
                    executed_at
                ),
                metadata={
                    "force": force,
                    "remote": remote,
                },
            )

        except Exception as error:
            logger.exception(
                "Branch deletion failed",
                exc_info=error,
            )

            return BranchResult(
                success=False,
                repository=(
                    repository
                ),
                branch=branch,
                operation="delete",
                executed_at=(
                    executed_at
                ),
                metadata={
                    "force": force,
                    "remote": remote,
                },
                error=str(
                    error
                ),
            )

    """
    =====================================================
    Listing
    =====================================================
    """

    async def list_branches(
        self,
        *,
        repository: str,
        include_remote: bool = True,
    ) -> list[
        BranchMetadata
    ]:
        """
        Retrieve repository branches.
        """

        repo = (
            self._operations.open_repository(
                repository
            )
        )

        branches: list[
            BranchMetadata
        ] = []

        local_branches = list(
            repo.branches
        )

        for branch in (
            local_branches
        ):
            branches.append(
                self._build_branch_metadata(
                    branch=branch,
                    active=(
                        branch.name
                        == repo.active_branch.name
                    ),
                    remote=False,
                )
            )

        if include_remote:
            for branch in (
                repo.remote().refs
            ):
                branches.append(
                    BranchMetadata(
                        name=(
                            branch.name
                        ),
                        commit_hash=(
                            branch.commit.hexsha
                        ),
                        author=(
                            branch.commit.author.name
                        ),
                        message=(
                            branch.commit.message.strip()
                        ),
                        active=False,
                        remote=True,
                        created_at=(
                            datetime.fromtimestamp(
                                branch.commit.committed_date,
                                tz=UTC,
                            )
                        ),
                    )
                )

        return branches

    """
    =====================================================
    Existence
    =====================================================
    """

    async def exists(
        self,
        *,
        repository: str,
        branch: str,
    ) -> bool:
        """
        Check branch existence.
        """

        repo = (
            self._operations.open_repository(
                repository
            )
        )

        local = any(
            item.name == branch
            for item in (
                repo.branches
            )
        )

        remote = any(
            ref.name.endswith(
                f"/{branch}"
            )
            for ref in (
                repo.remote().refs
            )
        )

        return (
            local
            or remote
        )

    """
    =====================================================
    Helpers
    =====================================================
    """

    def _build_branch_metadata(
        self,
        *,
        branch: Head,
        active: bool,
        remote: bool,
    ) -> BranchMetadata:
        """
        Build branch metadata.
        """

        commit = (
            branch.commit
        )

        return (
            BranchMetadata(
                name=(
                    branch.name
                ),
                commit_hash=(
                    commit.hexsha
                ),
                author=(
                    commit.author.name
                ),
                message=(
                    commit.message.strip()
                ),
                active=active,
                remote=remote,
                created_at=(
                    datetime.fromtimestamp(
                        commit.committed_date,
                        tz=UTC,
                    )
                ),
            )
        )

    """
    =====================================================
    Serialization
    =====================================================
    """

    def serialize_result(
        self,
        result: (
            BranchResult
        ),
    ) -> dict[str, Any]:
        """
        Serialize branch result.
        """

        return {
            "success": (
                result.success
            ),
            "repository": (
                result.repository
            ),
            "branch": (
                result.branch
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

    def serialize_branch(
        self,
        branch: (
            BranchMetadata
        ),
    ) -> dict[str, Any]:
        """
        Serialize branch metadata.
        """

        return {
            "name": (
                branch.name
            ),
            "commit_hash": (
                branch.commit_hash
            ),
            "author": (
                branch.author
            ),
            "message": (
                branch.message
            ),
            "active": (
                branch.active
            ),
            "remote": (
                branch.remote
            ),
            "created_at": (
                branch.created_at.isoformat()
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
        Build branch diagnostics.
        """

        return {
            "manager": (
                "GitBranchManager"
            ),
            "branch_types": [
                item.value
                for item in (
                    BranchType
                )
            ],
        }


"""
=========================================================
Factory
=========================================================
"""


def create_git_branch_manager(
    *,
    operations: (
        GitOperations
    ),
) -> (
    GitBranchManager
):
    """
    Build git branch manager.
    """

    return (
        GitBranchManager(
            operations=operations
        )
    )