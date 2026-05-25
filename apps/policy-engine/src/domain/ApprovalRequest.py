from __future__ import annotations

=====================================================
# IMPORTS
=====================================================

import json
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from enum import StrEnum
from typing import Any

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# APPROVAL ENUMS
=====================================================


class ApprovalStatus(StrEnum):
    PENDING = "pending"

    APPROVED = "approved"

    REJECTED = "rejected"

    EXPIRED = "expired"

    CANCELLED = "cancelled"


class ApprovalPriority(StrEnum):
    LOW = "low"

    MEDIUM = "medium"

    HIGH = "high"

    CRITICAL = "critical"


class ApprovalType(StrEnum):
    SECURITY = "security"

    DEPLOYMENT = "deployment"

    EXECUTION = "execution"

    REPOSITORY = "repository"

    SANDBOX = "sandbox"

    BILLING = "billing"


=====================================================
# APPROVAL REVIEW
=====================================================


@dataclass(slots=True)
class ApprovalReview:
    review_id: str
    reviewer_id: str
    approved: bool
    comments: str
    reviewed_at: datetime
    metadata: dict[str, Any]

    def serialize_review(
        self,
    ) -> dict[str, Any]:
        return {
            "review_id": (
                self.review_id
            ),
            "reviewer_id": (
                self.reviewer_id
            ),
            "approved": (
                self.approved
            ),
            "comments": (
                self.comments
            ),
            "reviewed_at": (
                self.reviewed_at.isoformat()
            ),
            "metadata": (
                self.metadata
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "review_id": (
                self.review_id
            ),
            "reviewer_id": (
                self.reviewer_id
            ),
            "approved": (
                self.approved
            ),
        }


=====================================================
# APPROVAL REQUEST
=====================================================


@dataclass(slots=True)
class ApprovalRequest:
    request_id: str
    tenant_id: str
    project_id: str
    execution_id: str | None
    approval_type: ApprovalType
    priority: ApprovalPriority
    status: ApprovalStatus
    title: str
    description: str
    requested_by: str
    approvers: list[str]
    reviews: list[
        ApprovalReview
    ]
    required_approvals: int
    metadata: dict[str, Any]
    created_at: datetime
    expires_at: datetime | None
    resolved_at: datetime | None

    async def approve(
        self,
        reviewer_id: str,
        comments: str = "",
        metadata: (
            dict[str, Any] | None
        ) = None,
    ) -> ApprovalReview:
        logger.info(
            "approval_review_started",
            extra={
                "request_id": (
                    self.request_id
                ),
                "reviewer_id": (
                    reviewer_id
                ),
            },
        )

        if (
            self.status !=
            ApprovalStatus.PENDING
        ):
            raise RuntimeError(
                "approval_request_not_pending"
            )

        review = ApprovalReview(
            review_id=str(
                uuid.uuid4(),
            ),
            reviewer_id=(
                reviewer_id
            ),
            approved=True,
            comments=comments,
            reviewed_at=(
                datetime.now(
                    UTC,
                )
            ),
            metadata=(
                metadata or {}
            ),
        )

        self.reviews.append(
            review,
        )

        if (
            self.get_approval_count() >=
            self.required_approvals
        ):
            self.status = (
                ApprovalStatus.APPROVED
            )

            self.resolved_at = (
                datetime.now(
                    UTC,
                )
            )

        logger.info(
            "approval_request_approved",
            extra={
                "request_id": (
                    self.request_id
                ),
                "review": (
                    review.snapshot()
                ),
                "approval_count": (
                    self.get_approval_count()
                ),
            },
        )

        return review

    async def reject(
        self,
        reviewer_id: str,
        comments: str,
        metadata: (
            dict[str, Any] | None
        ) = None,
    ) -> ApprovalReview:
        logger.warning(
            "approval_rejection_started",
            extra={
                "request_id": (
                    self.request_id
                ),
                "reviewer_id": (
                    reviewer_id
                ),
            },
        )

        if (
            self.status !=
            ApprovalStatus.PENDING
        ):
            raise RuntimeError(
                "approval_request_not_pending"
            )

        review = ApprovalReview(
            review_id=str(
                uuid.uuid4(),
            ),
            reviewer_id=(
                reviewer_id
            ),
            approved=False,
            comments=comments,
            reviewed_at=(
                datetime.now(
                    UTC,
                )
            ),
            metadata=(
                metadata or {}
            ),
        )

        self.reviews.append(
            review,
        )

        self.status = (
            ApprovalStatus.REJECTED
        )

        self.resolved_at = (
            datetime.now(
                UTC,
            )
        )

        logger.warning(
            "approval_request_rejected",
            extra={
                "request_id": (
                    self.request_id
                ),
                "review": (
                    review.snapshot()
                ),
            },
        )

        return review

    async def expire(
        self,
    ) -> None:
        self.status = (
            ApprovalStatus.EXPIRED
        )

        self.resolved_at = (
            datetime.now(
                UTC,
            )
        )

        logger.warning(
            "approval_request_expired",
            extra={
                "request_id": (
                    self.request_id
                ),
            },
        )

    def is_expired(
        self,
    ) -> bool:
        if self.expires_at is None:
            return False

        return (
            datetime.now(
                UTC,
            ) > self.expires_at
        )

    def get_approval_count(
        self,
    ) -> int:
        return len(
            [
                review
                for review in (
                    self.reviews
                )
                if review.approved
            ]
        )

    def get_rejection_count(
        self,
    ) -> int:
        return len(
            [
                review
                for review in (
                    self.reviews
                )
                if not review.approved
            ]
        )

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "request_id": (
                self.request_id
            ),
            "tenant_id": (
                self.tenant_id
            ),
            "project_id": (
                self.project_id
            ),
            "execution_id": (
                self.execution_id
            ),
            "approval_type": (
                self.approval_type.value
            ),
            "priority": (
                self.priority.value
            ),
            "status": (
                self.status.value
            ),
            "title": self.title,
            "description": (
                self.description
            ),
            "requested_by": (
                self.requested_by
            ),
            "approvers": (
                self.approvers
            ),
            "reviews": [
                review.serialize_review()
                for review in (
                    self.reviews
                )
            ],
            "required_approvals": (
                self.required_approvals
            ),
            "metadata": (
                self.metadata
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
            "expires_at": (
                self.expires_at.isoformat()
                if self.expires_at
                else None
            ),
            "resolved_at": (
                self.resolved_at.isoformat()
                if self.resolved_at
                else None
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "request_id": (
                self.request_id
            ),
            "approval_type": (
                self.approval_type.value
            ),
            "priority": (
                self.priority.value
            ),
            "status": (
                self.status.value
            ),
            "approval_count": (
                self.get_approval_count()
            ),
            "rejection_count": (
                self.get_rejection_count()
            ),
            "required_approvals": (
                self.required_approvals
            ),
            "expired": (
                self.is_expired()
            ),
        }

    def to_json(
        self,
    ) -> str:
        return json.dumps(
            self.serialize_request(),
            indent=2,
        )


=====================================================
# FACTORIES
=====================================================


def create_approval_review(
    reviewer_id: str,
    approved: bool,
    comments: str,
    metadata: (
        dict[str, Any] | None
    ) = None,
) -> ApprovalReview:
    return ApprovalReview(
        review_id=str(
            uuid.uuid4(),
        ),
        reviewer_id=reviewer_id,
        approved=approved,
        comments=comments,
        reviewed_at=datetime.now(
            UTC,
        ),
        metadata=(
            metadata or {}
        ),
    )


def create_approval_request(
    tenant_id: str,
    project_id: str,
    approval_type: ApprovalType,
    priority: ApprovalPriority,
    title: str,
    description: str,
    requested_by: str,
    approvers: list[str],
    execution_id: (
        str | None
    ) = None,
    required_approvals: int = 1,
    expires_in_hours: (
        int | None
    ) = 24,
    metadata: (
        dict[str, Any] | None
    ) = None,
) -> ApprovalRequest:
    now = datetime.now(
        UTC,
    )

    expires_at = None

    if expires_in_hours is not None:
        expires_at = (
            now +
            timedelta(
                hours=expires_in_hours,
            )
        )

    return ApprovalRequest(
        request_id=str(
            uuid.uuid4(),
        ),
        tenant_id=tenant_id,
        project_id=project_id,
        execution_id=execution_id,
        approval_type=approval_type,
        priority=priority,
        status=ApprovalStatus.PENDING,
        title=title,
        description=description,
        requested_by=requested_by,
        approvers=approvers,
        reviews=[],
        required_approvals=(
            required_approvals
        ),
        metadata=(
            metadata or {}
        ),
        created_at=now,
        expires_at=expires_at,
        resolved_at=None,
    )