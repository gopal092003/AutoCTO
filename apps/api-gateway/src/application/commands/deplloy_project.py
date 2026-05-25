"""
=========================================================
Deploy Project Command
=========================================================
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from typing import Any
from uuid import uuid4

from autocto_api_gateway.src.domain.project.Project import (
    Project,
)
from autocto_api_gateway.src.domain.project.ProjectService import (
    ProjectService,
)


@dataclass(slots=True, frozen=True)
class DeployProjectCommand:
    """
    =====================================================
    Deploy Project Command DTO
    =====================================================
    """

    project_id: str

    deployed_by_id: str

    environment: str

    version: str

    commit_sha: str

    strategy: str = "rolling"

    build_id: str | None = None

    variables: dict[str, Any] | None = None

    metadata: dict[str, Any] | None = None


@dataclass(slots=True)
class DeploymentResult:
    """
    =====================================================
    Deployment Result
    =====================================================
    """

    deployment_id: str

    project_id: str

    environment: str

    version: str

    status: str

    strategy: str

    commit_sha: str

    deployed_by_id: str

    started_at: datetime

    metadata: dict[str, Any]


class DeployProjectCommandHandler:
    """
    =====================================================
    Deploy Project Command Handler
    =====================================================
    """

    SUPPORTED_ENVIRONMENTS = {
        "development",
        "staging",
        "production",
        "preview",
    }

    SUPPORTED_STRATEGIES = {
        "rolling",
        "blue-green",
        "canary",
        "recreate",
    }

    def __init__(
        self,
        project_service: ProjectService,
    ) -> None:
        self._project_service = (
            project_service
        )

    """
    =====================================================
    Execute
    =====================================================
    """

    async def execute(
        self,
        command: DeployProjectCommand,
    ) -> DeploymentResult:
        """
        Execute deployment command.
        """

        self._validate(command)

        project = (
            await self._project_service.get_project(
                command.project_id
            )
        )

        self._validate_project(
            project
        )

        deployment_id = str(
            uuid4()
        )

        started_at = datetime.now(
            UTC
        )

        deployment_metadata = {
            "build_id": (
                command.build_id
            ),
            "strategy": (
                command.strategy
            ),
            "repository_url": (
                project.repository_url
            ),
            "branch": (
                project.branch
            ),
            "triggered_at": (
                started_at.isoformat()
            ),
        }

        if command.variables:
            deployment_metadata[
                "variables"
            ] = command.variables

        if command.metadata:
            deployment_metadata.update(
                command.metadata
            )

        result = DeploymentResult(
            deployment_id=deployment_id,
            project_id=project.id,
            environment=(
                command.environment
            ),
            version=command.version,
            status="QUEUED",
            strategy=command.strategy,
            commit_sha=(
                command.commit_sha
            ),
            deployed_by_id=(
                command.deployed_by_id
            ),
            started_at=started_at,
            metadata=deployment_metadata,
        )

        await self._record_deployment(
            project=project,
            result=result,
        )

        return result

    """
    =====================================================
    Validation
    =====================================================
    """

    def _validate(
        self,
        command: DeployProjectCommand,
    ) -> None:
        """
        Validate deployment command.
        """

        if (
            not command.project_id
            or not command.project_id.strip()
        ):
            raise ValueError(
                "Project ID is required"
            )

        if (
            not command.deployed_by_id
            or not command.deployed_by_id.strip()
        ):
            raise ValueError(
                "Deployed by ID is required"
            )

        environment = (
            command.environment
            .strip()
            .lower()
        )

        if (
            environment
            not in self.SUPPORTED_ENVIRONMENTS
        ):
            raise ValueError(
                "Unsupported deployment environment"
            )

        strategy = (
            command.strategy
            .strip()
            .lower()
        )

        if (
            strategy
            not in self.SUPPORTED_STRATEGIES
        ):
            raise ValueError(
                "Unsupported deployment strategy"
            )

        if (
            not command.version
            or not command.version.strip()
        ):
            raise ValueError(
                "Deployment version is required"
            )

        if (
            not command.commit_sha
            or not command.commit_sha.strip()
        ):
            raise ValueError(
                "Commit SHA is required"
            )

        if (
            len(
                command.commit_sha.strip()
            )
            < 7
        ):
            raise ValueError(
                "Commit SHA appears invalid"
            )

    def _validate_project(
        self,
        project: Project,
    ) -> None:
        """
        Validate deployable project state.
        """

        if not project.is_active:
            raise ValueError(
                "Only active projects can be deployed"
            )

        if (
            not project.repository_url
        ):
            raise ValueError(
                "Project repository is not configured"
            )

    """
    =====================================================
    Deployment Recording
    =====================================================
    """

    async def _record_deployment(
        self,
        *,
        project: Project,
        result: DeploymentResult,
    ) -> None:
        """
        Persist deployment metadata.

        Placeholder implementation.
        """

        project.set_metadata(
            "last_deployment_id",
            result.deployment_id,
        )

        project.set_metadata(
            "last_deployment_environment",
            result.environment,
        )

        project.set_metadata(
            "last_deployment_version",
            result.version,
        )

        project.set_metadata(
            "last_deployment_at",
            result.started_at.isoformat(),
        )

        await self._project_service.update_project(
            project.id,
            metadata=project.metadata,
        )