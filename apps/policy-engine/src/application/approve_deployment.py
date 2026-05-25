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
# LOCAL IMPORTS
=====================================================

from domain.ApprovalRequest import (
    ApprovalRequest,
)
from domain.ApprovalRequest import (
    ApprovalStatus,
)
from domain.PolicyDecision import (
    DecisionSeverity,
)
from domain.PolicyDecision import (
    DecisionType,
)
from domain.PolicyDecision import (
    PolicyDecision,
)
from domain.PolicyDecision import (
    create_policy_action,
)
from domain.PolicyDecision import (
    create_policy_decision,
)
from domain.PolicyDecision import (
    create_policy_violation,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# APPROVAL REQUEST
=====================================================


@dataclass(slots=True)
class ApproveDeploymentRequest:
    approval_request: (
        ApprovalRequest
    )

    reviewer_id: str

    comments: str

    deployment_id: str

    metadata: dict[str, Any] | None = None

    def serialize_request(
        self,
    ) -> dict[str, Any]:
        return {
            "request_id": (
                self.approval_request.request_id
            ),
            "reviewer_id": (
                self.reviewer_id
            ),
            "deployment_id": (
                self.deployment_id
            ),
            "comments": (
                self.comments
            ),
            "metadata": (
                self.metadata or {}
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "request_id": (
                self.approval_request.request_id
            ),
            "reviewer_id": (
                self.reviewer_id
            ),
            "deployment_id": (
                self.deployment_id
            ),
        }


=====================================================
# APPROVAL RESPONSE
=====================================================


@dataclass(slots=True)
class ApproveDeploymentResponse:
    approval_request: (
        ApprovalRequest
    )

    decision: PolicyDecision

    approved: bool

    completed_at: datetime

    def serialize_response(
        self,
    ) -> dict[str, Any]:
        return {
            "approval_request": (
                self.approval_request.serialize_request()
            ),
            "decision": (
                self.decision.serialize_decision()
            ),
            "approved": (
                self.approved
            ),
            "completed_at": (
                self.completed_at.isoformat()
            ),
        }

    def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "request_id": (
                self.approval_request.request_id
            ),
            "decision_id": (
                self.decision.decision_id
            ),
            "approved": (
                self.approved
            ),
            "status": (
                self.approval_request.status.value
            ),
        }


=====================================================
# DEPLOYMENT APPROVAL SERVICE
=====================================================


@dataclass(slots=True)
class DeploymentApprovalService:
    async def approve(
        self,
        request: (
            ApproveDeploymentRequest
        ),
    ) -> ApproveDeploymentResponse:
        logger.info(
            "deployment_approval_started",
            extra={
                "request": (
                    request.snapshot()
                ),
            },
        )

        approval_request = (
            request.approval_request
        )

        if (
            approval_request.is_expired()
        ):
            await approval_request.expire()

            raise RuntimeError(
                "approval_request_expired"
            )

        if (
            approval_request.status !=
            ApprovalStatus.PENDING
        ):
            raise RuntimeError(
                "approval_request_not_pending"
            )

        if (
            request.reviewer_id
            not in
            approval_request.approvers
        ):
            raise RuntimeError(
                "reviewer_not_authorized"
            )

        await approval_request.approve(
            reviewer_id=(
                request.reviewer_id
            ),
            comments=request.comments,
            metadata={
                "deployment_id": (
                    request.deployment_id
                ),
                "approved_via": (
                    "deployment_approval_service"
                ),
            },
        )

        approved = (
            approval_request.status ==
            ApprovalStatus.APPROVED
        )

        decision_type = (
            DecisionType.ALLOW
            if approved
            else (
                DecisionType.REQUIRE_APPROVAL
            )
        )

        severity = (
            DecisionSeverity.LOW
            if approved
            else (
                DecisionSeverity.MEDIUM
            )
        )

        decision = (
            create_policy_decision(
                policy_id=(
                    "deployment-approval-policy"
                ),
                execution_id=(
                    approval_request.execution_id
                ),
                decision_type=(
                    decision_type
                ),
                severity=severity,
                approved=approved,
                metadata={
                    "deployment_id": (
                        request.deployment_id
                    ),
                    "approval_request_id": (
                        approval_request.request_id
                    ),
                    "reviewer_id": (
                        request.reviewer_id
                    ),
                },
            )
        )

        if approved:
            deployment_action = (
                create_policy_action(
                    action_type=(
                        "deployment.execute"
                    ),
                    parameters={
                        "deployment_id": (
                            request.deployment_id
                        ),
                    },
                    blocking=False,
                )
            )

            decision.add_action(
                deployment_action,
            )

            notification_action = (
                create_policy_action(
                    action_type=(
                        "notification.dispatch"
                    ),
                    parameters={
                        "event": (
                            "deployment_approved"
                        ),
                    },
                    blocking=False,
                )
            )

            decision.add_action(
                notification_action,
            )

        else:
            violation = (
                create_policy_violation(
                    rule_id=(
                        "deployment_approval_pending"
                    ),
                    category=(
                        "deployment"
                    ),
                    message=(
                        "deployment requires "
                        "additional approvals"
                    ),
                    severity=(
                        DecisionSeverity.MEDIUM
                    ),
                    metadata={
                        "required_approvals": (
                            approval_request.required_approvals
                        ),
                        "current_approvals": (
                            approval_request.get_approval_count()
                        ),
                    },
                )
            )

            decision.add_violation(
                violation,
            )

            action = (
                create_policy_action(
                    action_type=(
                        "deployment.pause"
                    ),
                    parameters={
                        "deployment_id": (
                            request.deployment_id
                        ),
                    },
                    blocking=True,
                )
            )

            decision.add_action(
                action,
            )

        response = (
            ApproveDeploymentResponse(
                approval_request=(
                    approval_request
                ),
                decision=decision,
                approved=approved,
                completed_at=(
                    datetime.now(
                        UTC,
                    )
                ),
            )
        )

        logger.info(
            "deployment_approval_completed",
            extra={
                "response": (
                    response.snapshot()
                ),
            },
        )

        return response

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "deployment_approval_service"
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


def create_deployment_approval_service(
) -> DeploymentApprovalService:
    return (
        DeploymentApprovalService()
    )