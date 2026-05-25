from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from enum import Enum
from typing import Any

=====================================================
# DOMAIN IMPORTS
=====================================================

from domain.Organization import (
    Organization,
)

from domain.Tenant import (
    Tenant,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# PROJECT STATUS
=====================================================


class ProjectAssignmentStatus(
    str,
    Enum,
):
    ASSIGNED = "assigned"

    UNASSIGNED = "unassigned"

    SUSPENDED = "suspended"

    ARCHIVED = "archived"


=====================================================
# PROJECT ASSIGNMENT
=====================================================


@dataclass(slots=True)
class ProjectAssignment:
    assignment_id: str

    organization_id: str

    tenant_id: str

    project_id: str

    project_name: str

    assigned_by: str

    status: (
        ProjectAssignmentStatus
    )

    environment: str

    region: str

    tags: list[str]

    metadata: dict[str, Any]

    created_at: datetime

    updated_at: datetime

    suspended_at: (
        datetime | None
    ) = None

    archived_at: (
        datetime | None
    ) = None

    =================================================
    # SERIALIZATION
    =================================================

    def serialize(
        self,
    ) -> dict[str, Any]:
        return {
            "assignment_id": (
                self.assignment_id
            ),
            "organization_id": (
                self.organization_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "project_name": (
                self.project_name
            ),
            "assigned_by": (
                self.assigned_by
            ),
            "status": (
                self.status.value
            ),
            "environment": (
                self.environment
            ),
            "region": (
                self.region
            ),
            "tags": (
                self.tags
            ),
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "updated_at": (
                self.updated_at.isoformat()
            ),
            "suspended_at": (
                self.suspended_at.isoformat()
                if self.suspended_at
                else None
            ),
            "archived_at": (
                self.archived_at.isoformat()
                if self.archived_at
                else None
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "assignment_id": (
                self.assignment_id
            ),
            "project_id": (
                self.project_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "status": (
                self.status.value
            ),
            "environment": (
                self.environment
            ),
        }

    =================================================
    # STATUS OPERATIONS
    =================================================

    def suspend(
        self,
    ) -> None:
        self.status = (
            ProjectAssignmentStatus.SUSPENDED
        )

        self.suspended_at = (
            datetime.now(
                UTC,
            )
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def archive(
        self,
    ) -> None:
        self.status = (
            ProjectAssignmentStatus.ARCHIVED
        )

        self.archived_at = (
            datetime.now(
                UTC,
            )
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def unassign(
        self,
    ) -> None:
        self.status = (
            ProjectAssignmentStatus.UNASSIGNED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )

    def reactivate(
        self,
    ) -> None:
        self.status = (
            ProjectAssignmentStatus.ASSIGNED
        )

        self.updated_at = (
            datetime.now(
                UTC,
            )
        )


=====================================================
# ASSIGN PROJECT REQUEST
=====================================================


@dataclass(slots=True)
class AssignProjectRequest:
    organization: Organization

    tenant: Tenant

    project_id: str

    project_name: str

    assigned_by: str

    environment: str

    region: str

    tags: list[str]

    metadata: dict[str, Any]

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "organization_id": (
                self.organization.organization_id
            ),
            "tenant_id": (
                self.tenant.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "environment": (
                self.environment
            ),
            "region": (
                self.region
            ),
        }


=====================================================
# ASSIGN PROJECT RESPONSE
=====================================================


@dataclass(slots=True)
class AssignProjectResponse:
    assignment: ProjectAssignment

    success: bool

    message: str

    assigned_at: datetime

    metadata: dict[str, Any]

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "assignment": (
                self.assignment.serialize()
            ),
            "success": (
                self.success
            ),
            "message": (
                self.message
            ),
            "assigned_at": (
                self.assigned_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }


=====================================================
# PROJECT ASSIGNMENT SERVICE
=====================================================


@dataclass(slots=True)
class ProjectAssignmentService:
    enforce_quota_limits: bool = True

    auto_increment_usage: bool = True

    =================================================
    # ASSIGNMENT OPERATIONS
    =================================================

    async def assign_project(
        self,
        request: (
            AssignProjectRequest
        ),
    ) -> AssignProjectResponse:
        logger.info(
            "project_assignment_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        validation_result = (
            await self.validate_assignment(
                request,
            )
        )

        if not validation_result[
            "valid"
        ]:
            raise ValueError(
                (
                    "project_assignment_validation_failed:"
                    f"{validation_result['errors']}"
                )
            )

        assignment = (
            ProjectAssignment(
                assignment_id=str(
                    uuid.uuid4(),
                ),
                organization_id=(
                    request.organization.organization_id
                ),
                tenant_id=(
                    request.tenant.tenant_id
                ),
                project_id=(
                    request.project_id
                ),
                project_name=(
                    request.project_name
                ),
                assigned_by=(
                    request.assigned_by
                ),
                status=(
                    ProjectAssignmentStatus.ASSIGNED
                ),
                environment=(
                    request.environment
                ),
                region=(
                    request.region
                ),
                tags=request.tags,
                metadata={
                    **request.metadata,
                    "organization_slug": (
                        request.organization.slug
                    ),
                    "tenant_slug": (
                        request.tenant.slug
                    ),
                },
                created_at=(
                    datetime.now(
                        UTC,
                    )
                ),
                updated_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        if (
            self.auto_increment_usage
        ):
            request.tenant.increment_projects(
                1,
            )

        logger.info(
            "project_assignment_completed",
            extra={
                "assignment": (
                    assignment.snapshot()
                ),
            },
        )

        return AssignProjectResponse(
            assignment=assignment,
            success=True,
            message=(
                "project_assigned_successfully"
            ),
            assigned_at=(
                datetime.now(
                    UTC,
                )
            ),
            metadata={
                "quota_enforced": (
                    self.enforce_quota_limits
                ),
                "usage_incremented": (
                    self.auto_increment_usage
                ),
            },
        )

    =================================================
    # VALIDATION
    =================================================

    async def validate_assignment(
        self,
        request: (
            AssignProjectRequest
        ),
    ) -> dict[str, Any]:
        logger.info(
            "project_assignment_validation_started",
            extra={
                "project_id": (
                    request.project_id
                ),
            },
        )

        validation_errors = []

        if not (
            request.organization.is_active()
        ):
            validation_errors.append(
                (
                    "organization_is_not_active"
                )
            )

        if not (
            request.tenant.is_active()
        ):
            validation_errors.append(
                "tenant_is_not_active"
            )

        if (
            self.enforce_quota_limits
            and not request.tenant.can_create_project()
        ):
            validation_errors.append(
                (
                    "tenant_project_quota_exceeded"
                )
            )

        if (
            request.organization.organization_id
            != request.tenant.organization_id
        ):
            validation_errors.append(
                (
                    "tenant_does_not_belong_to_organization"
                )
            )

        if (
            len(
                request.project_name.strip(),
            )
            < 3
        ):
            validation_errors.append(
                (
                    "project_name_must_be_at_least_3_characters"
                )
            )

        validation_result = {
            "valid": (
                len(
                    validation_errors,
                )
                == 0
            ),
            "errors": (
                validation_errors
            ),
            "validated_at": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }

        logger.info(
            "project_assignment_validation_completed",
            extra={
                "validation_result": (
                    validation_result
                ),
            },
        )

        return validation_result

    =================================================
    # UNASSIGNMENT OPERATIONS
    =================================================

    async def unassign_project(
        self,
        assignment: (
            ProjectAssignment
        ),
    ) -> ProjectAssignment:
        logger.info(
            "project_unassignment_started",
            extra={
                "assignment_id": (
                    assignment.assignment_id
                ),
            },
        )

        assignment.unassign()

        logger.info(
            "project_unassignment_completed",
            extra={
                "assignment": (
                    assignment.snapshot()
                ),
            },
        )

        return assignment

    =================================================
    # SNAPSHOT
    =================================================

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "project_assignment_service"
            ),
            "enforce_quota_limits": (
                self.enforce_quota_limits
            ),
            "auto_increment_usage": (
                self.auto_increment_usage
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# FACTORY
=====================================================


def create_project_assignment_service(
    enforce_quota_limits: bool = True,
    auto_increment_usage: bool = True,
) -> ProjectAssignmentService:
    return ProjectAssignmentService(
        enforce_quota_limits=(
            enforce_quota_limits
        ),
        auto_increment_usage=(
            auto_increment_usage
        ),
    )