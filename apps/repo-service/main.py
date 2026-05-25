"""
=========================================================
AutoCTO Repository Service
=========================================================
"""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi import status

from autocto_repo_service.git.branch import (
    BranchType,
)
from autocto_repo_service.git.branch import (
    create_git_branch_manager,
)
from autocto_repo_service.git.commit import (
    CommitRequest,
)
from autocto_repo_service.git.commit import (
    CommitType,
)
from autocto_repo_service.git.commit import (
    create_git_commit_manager,
)
from autocto_repo_service.git.operations import (
    create_git_operations,
)
from autocto_repo_service.github.adapter import (
    create_github_adapter,
)
from autocto_repo_service.github.pr import (
    PullRequestRequest,
)
from autocto_repo_service.github.pr import (
    PullRequestStatus,
)
from autocto_repo_service.github.pr import (
    create_pull_request_manager,
)
from autocto_repo_service.hooks.runner import (
    create_hook_runner,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s "
        "%(levelname)s "
        "%(name)s "
        "%(message)s"
    ),
)

logger = logging.getLogger(
    __name__
)


"""
=========================================================
Configuration
=========================================================
"""


PORT = int(
    os.getenv(
        "PORT",
        "8092",
    )
)

WORKSPACE = os.getenv(
    "REPOSITORY_WORKSPACE",
    "./workspace",
)

GITHUB_TOKEN = os.getenv(
    "GITHUB_TOKEN",
    "",
)

HOOKS_FILE = os.getenv(
    "HOOKS_FILE",
    "./hooks/definitions.yaml",
)


"""
=========================================================
Runtime
=========================================================
"""


class RepositoryRuntime:
    """
    Shared repository runtime.
    """

    def __init__(
        self,
    ) -> None:
        self.git = None

        self.branches = None

        self.commits = None

        self.github = None

        self.pull_requests = None

        self.hooks = None


runtime = (
    RepositoryRuntime()
)


"""
=========================================================
Lifecycle
=========================================================
"""


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    """
    Application lifecycle.
    """

    logger.info(
        "Starting repository service"
    )

    Path(
        WORKSPACE
    ).mkdir(
        parents=True,
        exist_ok=True,
    )

    runtime.git = (
        create_git_operations(
            workspace=WORKSPACE
        )
    )

    runtime.branches = (
        create_git_branch_manager(
            operations=runtime.git
        )
    )

    runtime.commits = (
        create_git_commit_manager(
            operations=runtime.git
        )
    )

    if GITHUB_TOKEN:
        runtime.github = (
            create_github_adapter(
                token=(
                    GITHUB_TOKEN
                )
            )
        )

        runtime.pull_requests = (
            create_pull_request_manager(
                adapter=(
                    runtime.github
                )
            )
        )

    runtime.hooks = (
        create_hook_runner(
            hooks_file=HOOKS_FILE
        )
    )

    await runtime.hooks.initialize()

    app.state.runtime = (
        runtime
    )

    yield

    logger.warning(
        "Stopping repository service"
    )

    if runtime.github:
        await runtime.github.close()

    if runtime.hooks:
        await runtime.hooks.close()


"""
=========================================================
Application
=========================================================
"""


app = FastAPI(
    title=(
        "AutoCTO "
        "Repository Service"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


"""
=========================================================
Health
=========================================================
"""


@app.get(
    "/health"
)
async def health(
) -> dict[str, Any]:
    """
    Health endpoint.
    """

    return {
        "status": "healthy",
        "service": (
            "repo-service"
        ),
    }


"""
=========================================================
Diagnostics
=========================================================
"""


@app.get(
    "/v1/diagnostics"
)
async def diagnostics(
) -> dict[str, Any]:
    """
    Runtime diagnostics.
    """

    payload: dict[
        str,
        Any,
    ] = {
        "git": (
            runtime.git.snapshot()
        ),
        "branches": (
            runtime.branches.snapshot()
        ),
        "commits": (
            runtime.commits.snapshot()
        ),
        "hooks": (
            runtime.hooks.snapshot()
        ),
    }

    if runtime.github:
        payload[
            "github"
        ] = (
            runtime.github.snapshot()
        )

    if runtime.pull_requests:
        payload[
            "pull_requests"
        ] = (
            runtime.pull_requests.snapshot()
        )

    return payload


"""
=========================================================
Repository Operations
=========================================================
"""


@app.post(
    "/v1/repositories/clone"
)
async def clone_repository(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Clone repository.
    """

    result = (
        await runtime.git.clone(
            repository=(
                payload[
                    "repository"
                ]
            ),
            branch=(
                payload.get(
                    "branch",
                    "main",
                )
            ),
            depth=(
                payload.get(
                    "depth"
                )
            ),
        )
    )

    if result.success:
        await runtime.hooks.dispatch(
            event=(
                "repository.clone.completed"
            ),
            payload=payload,
        )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return runtime.git.serialize_result(
        result
    )


@app.post(
    "/v1/repositories/pull"
)
async def pull_repository(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Pull repository updates.
    """

    result = (
        await runtime.git.pull(
            repository=(
                payload[
                    "repository"
                ]
            ),
            remote=(
                payload.get(
                    "remote",
                    "origin",
                )
            ),
            branch=(
                payload.get(
                    "branch"
                )
            ),
        )
    )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return runtime.git.serialize_result(
        result
    )


@app.get(
    "/v1/repositories/status"
)
async def repository_status(
    repository: str,
) -> dict[str, Any]:
    """
    Repository working tree status.
    """

    status_result = (
        await runtime.git.status(
            repository
        )
    )

    return (
        runtime.git.serialize_status(
            status_result
        )
    )


@app.get(
    "/v1/repositories/history"
)
async def repository_history(
    repository: str,
    limit: int = 20,
) -> dict[str, Any]:
    """
    Repository commit history.
    """

    commits = (
        await runtime.git.history(
            repository=(
                repository
            ),
            limit=limit,
        )
    )

    return {
        "commits": [
            runtime.git.serialize_commit(
                item
            )
            for item in commits
        ]
    }


@app.delete(
    "/v1/repositories"
)
async def delete_repository(
    repository: str,
) -> dict[str, Any]:
    """
    Delete local repository.
    """

    deleted = (
        await runtime.git.delete_repository(
            repository
        )
    )

    if deleted:
        await runtime.hooks.dispatch(
            event=(
                "repository.delete.completed"
            ),
            payload={
                "repository": (
                    repository
                )
            },
        )

    return {
        "deleted": deleted
    }


"""
=========================================================
Branch Operations
=========================================================
"""


@app.post(
    "/v1/branches"
)
async def create_branch(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Create repository branch.
    """

    branch_name = payload.get(
        "branch"
    )

    if not branch_name:
        branch_name = (
            runtime.branches.build_branch_name(
                branch_type=(
                    BranchType(
                        payload.get(
                            "type",
                            "feature",
                        )
                    )
                ),
                slug=(
                    payload[
                        "slug"
                    ]
                ),
            )
        )

    result = (
        await runtime.branches.create(
            repository=(
                payload[
                    "repository"
                ]
            ),
            branch=branch_name,
            checkout=(
                payload.get(
                    "checkout",
                    True,
                )
            ),
            from_branch=(
                payload.get(
                    "from_branch"
                )
            ),
            push=(
                payload.get(
                    "push",
                    False,
                )
            ),
        )
    )

    if result.success:
        await runtime.hooks.dispatch(
            event=(
                "branch.create.completed"
            ),
            payload={
                "repository": (
                    payload[
                        "repository"
                    ]
                ),
                "branch": (
                    branch_name
                ),
            },
        )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return (
        runtime.branches.serialize_result(
            result
        )
    )


@app.post(
    "/v1/branches/checkout"
)
async def checkout_branch(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Checkout repository branch.
    """

    result = (
        await runtime.branches.checkout(
            repository=(
                payload[
                    "repository"
                ]
            ),
            branch=(
                payload[
                    "branch"
                ]
            ),
        )
    )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return (
        runtime.branches.serialize_result(
            result
        )
    )


@app.post(
    "/v1/branches/merge"
)
async def merge_branch(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Merge repository branches.
    """

    result = (
        await runtime.branches.merge(
            repository=(
                payload[
                    "repository"
                ]
            ),
            source_branch=(
                payload[
                    "source_branch"
                ]
            ),
            target_branch=(
                payload[
                    "target_branch"
                ]
            ),
            push=(
                payload.get(
                    "push",
                    False,
                )
            ),
        )
    )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return (
        runtime.branches.serialize_result(
            result
        )
    )


@app.delete(
    "/v1/branches"
)
async def delete_branch(
    repository: str,
    branch: str,
    force: bool = False,
    remote: bool = False,
) -> dict[str, Any]:
    """
    Delete repository branch.
    """

    result = (
        await runtime.branches.delete(
            repository=(
                repository
            ),
            branch=branch,
            force=force,
            remote=remote,
        )
    )

    if result.success:
        await runtime.hooks.dispatch(
            event=(
                "branch.delete.completed"
            ),
            payload={
                "repository": (
                    repository
                ),
                "branch": branch,
            },
        )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return (
        runtime.branches.serialize_result(
            result
        )
    )


@app.get(
    "/v1/branches"
)
async def list_branches(
    repository: str,
    include_remote: bool = True,
) -> dict[str, Any]:
    """
    List repository branches.
    """

    branches = (
        await runtime.branches.list_branches(
            repository=(
                repository
            ),
            include_remote=(
                include_remote
            ),
        )
    )

    return {
        "branches": [
            runtime.branches.serialize_branch(
                branch
            )
            for branch in (
                branches
            )
        ]
    }


"""
=========================================================
Commit Operations
=========================================================
"""


@app.post(
    "/v1/commits"
)
async def create_commit(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Create repository commit.
    """

    request = (
        CommitRequest(
            repository=(
                payload[
                    "repository"
                ]
            ),
            title=(
                payload[
                    "title"
                ]
            ),
            commit_type=(
                CommitType(
                    payload.get(
                        "commit_type",
                        "feat",
                    )
                )
            ),
            scope=(
                payload.get(
                    "scope"
                )
            ),
            description=(
                payload.get(
                    "description"
                )
            ),
            files=list(
                payload.get(
                    "files",
                    [],
                )
            ),
            author_name=(
                payload.get(
                    "author_name",
                    "AutoCTO",
                )
            ),
            author_email=(
                payload.get(
                    "author_email",
                    "bot@autocto.ai",
                )
            ),
            push=(
                payload.get(
                    "push",
                    False,
                )
            ),
            metadata=(
                payload.get(
                    "metadata"
                )
            ),
        )
    )

    if not (
        runtime.commits.validate_commit_request(
            request
        )
    ):
        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=(
                "Invalid commit request"
            ),
        )

    result = (
        await runtime.commits.commit(
            request
        )
    )

    if result.success:
        await runtime.hooks.dispatch(
            event="commit.completed",
            payload={
                "repository": (
                    request.repository
                ),
                "branch": (
                    result.branch
                ),
                "commit_hash": (
                    result.commit_hash
                ),
            },
        )

        if result.pushed:
            await runtime.hooks.dispatch(
                event="push.completed",
                payload={
                    "repository": (
                        request.repository
                    ),
                    "branch": (
                        result.branch
                    ),
                },
            )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return (
        runtime.commits.serialize_result(
            result
        )
    )


@app.get(
    "/v1/commits/diff"
)
async def repository_diff(
    repository: str,
    staged: bool = False,
) -> dict[str, Any]:
    """
    Retrieve repository diff.
    """

    diff = (
        await runtime.commits.diff(
            repository=(
                repository
            ),
            staged=staged,
        )
    )

    return {
        "diff": diff
    }


"""
=========================================================
Pull Requests
=========================================================
"""


@app.post(
    "/v1/pull-requests"
)
async def create_pull_request(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Create GitHub pull request.
    """

    if not (
        runtime.pull_requests
    ):
        raise HTTPException(
            status_code=503,
            detail=(
                "GitHub integration disabled"
            ),
        )

    request = (
        PullRequestRequest(
            owner=(
                payload[
                    "owner"
                ]
            ),
            repository=(
                payload[
                    "repository"
                ]
            ),
            title=(
                payload[
                    "title"
                ]
            ),
            branch=(
                payload[
                    "branch"
                ]
            ),
            base_branch=(
                payload[
                    "base_branch"
                ]
            ),
            body=(
                payload.get(
                    "body",
                    "",
                )
            ),
            draft=(
                payload.get(
                    "draft",
                    False,
                )
            ),
            labels=(
                payload.get(
                    "labels"
                )
            ),
            reviewers=(
                payload.get(
                    "reviewers"
                )
            ),
            metadata=(
                payload.get(
                    "metadata"
                )
            ),
        )
    )

    result = (
        await runtime.pull_requests.create(
            request
        )
    )

    if result.success:
        await runtime.hooks.dispatch(
            event=(
                "pull_request.created"
            ),
            payload={
                "repository": (
                    request.repository
                ),
                "branch": (
                    request.branch
                ),
                "pull_request": (
                    result.number
                ),
            },
        )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return (
        runtime.pull_requests.serialize_result(
            result
        )
    )


@app.post(
    "/v1/pull-requests/merge"
)
async def merge_pull_request(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Merge GitHub pull request.
    """

    if not (
        runtime.pull_requests
    ):
        raise HTTPException(
            status_code=503,
            detail=(
                "GitHub integration disabled"
            ),
        )

    result = (
        await runtime.pull_requests.merge(
            owner=(
                payload[
                    "owner"
                ]
            ),
            repository=(
                payload[
                    "repository"
                ]
            ),
            pull_request=(
                payload[
                    "pull_request"
                ]
            ),
            method=(
                payload.get(
                    "method",
                    "squash",
                )
            ),
        )
    )

    if result.success:
        await runtime.hooks.dispatch(
            event=(
                "pull_request.merged"
            ),
            payload={
                "repository": (
                    payload[
                        "repository"
                    ]
                ),
                "pull_request": (
                    payload[
                        "pull_request"
                    ]
                ),
            },
        )

    if not result.success:
        raise HTTPException(
            status_code=500,
            detail=result.error,
        )

    return (
        runtime.pull_requests.serialize_result(
            result
        )
    )


@app.get(
    "/v1/pull-requests"
)
async def list_pull_requests(
    owner: str,
    repository: str,
    state: str = "open",
) -> dict[str, Any]:
    """
    List GitHub pull requests.
    """

    if not (
        runtime.pull_requests
    ):
        raise HTTPException(
            status_code=503,
            detail=(
                "GitHub integration disabled"
            ),
        )

    pull_requests = (
        await runtime.pull_requests.list(
            owner=owner,
            repository=repository,
            state=(
                PullRequestStatus(
                    state
                )
            ),
        )
    )

    return {
        "pull_requests": [
            runtime.pull_requests.serialize_pull_request(
                item
            )
            for item in (
                pull_requests
            )
        ]
    }


"""
=========================================================
Hooks
=========================================================
"""


@app.post(
    "/v1/hooks/dispatch"
)
async def dispatch_hook(
    payload: dict[
        str,
        Any,
    ],
) -> dict[str, Any]:
    """
    Dispatch hook event.
    """

    results = (
        await runtime.hooks.dispatch(
            event=(
                payload[
                    "event"
                ]
            ),
            payload=(
                payload.get(
                    "payload",
                    {},
                )
            ),
        )
    )

    return {
        "results": [
            runtime.hooks.serialize_execution_result(
                result
            )
            for result in (
                results
            )
        ]
    }


"""
=========================================================
Main
=========================================================
"""


def run(
) -> None:
    """
    Launch repository service.
    """

    uvicorn.run(
        (
            "autocto_repo_service.main:app"
        ),
        host="0.0.0.0",
        port=PORT,
        reload=False,
    )


if __name__ == "__main__":
    run()