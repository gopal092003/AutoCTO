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
# THIRD PARTY IMPORTS
=====================================================

from fastapi import APIRouter
from fastapi import HTTPException
from pydantic import BaseModel
from pydantic import Field

=====================================================
# LOCAL IMPORTS
=====================================================

from application.approve_deployment import (
    ApproveDeploymentRequest,
)
from application.approve_deployment import (
    DeploymentApprovalService,
)
from application.evaluate_policy import (
    EvaluatePolicyRequest,
)
from application.evaluate_policy import (
    PolicyEvaluator,
)
from application.enforce_ai_policy import (
    AIPolicyEnforcementService,
)
from application.enforce_ai_policy import (
    EnforceAIPolicyRequest,
)
from domain.ApprovalRequest import (
    ApprovalPriority,
)
from domain.ApprovalRequest import (
    ApprovalRequest,
)
from domain.ApprovalRequest import (
    ApprovalType,
)
from domain.ApprovalRequest import (
    create_approval_request,
)
from domain.Policy import Policy
from domain.Policy import (
    PolicyType,
)
from domain.Policy import (
    create_policy,
)

=====================================================
# LOGGER
=====================================================

logger = logging.getLogger(__name__)

=====================================================
# ROUTER
=====================================================

router = APIRouter(
    prefix="/v1/policies",
    tags=[
        "policies",
    ],
)

=====================================================
# IN-MEMORY REGISTRIES
=====================================================

policy_registry: dict[
    str,
    Policy
] = {}

approval_registry: dict[
    str,
    ApprovalRequest
] = {}

=====================================================
# REQUEST MODELS
=====================================================


class CreatePolicyRequestModel(
    BaseModel,
):
    name: str

    description: str

    policy_type: str

    version: str = "1.0.0"

    metadata: dict[
        str,
        Any,
    ] = Field(
        default_factory=dict,
    )


class EvaluatePolicyRequestModel(
    BaseModel,
):
    payload: dict[
        str,
        Any,
    ]

    execution_id: (
        str | None
    ) = None

    metadata: dict[
        str,
        Any,
    ] = Field(
        default_factory=dict,
    )


class CreateApprovalRequestModel(
    BaseModel,
):
    tenant_id: str

    project_id: str

    approval_type: str

    priority: str

    title: str

    description: str

    requested_by: str

    approvers: list[str]

    execution_id: (
        str | None
    ) = None

    required_approvals: int = 1


class ApproveDeploymentRequestModel(
    BaseModel,
):
    reviewer_id: str

    comments: str

    deployment_id: str

    metadata: dict[
        str,
        Any,
    ] = Field(
        default_factory=dict,
    )


class EnforceAIPolicyRequestModel(
    BaseModel,
):
    provider: str

    model: str

    prompt: str

    tenant_id: str

    project_id: str

    execution_id: (
        str | None
    ) = None

    metadata: dict[
        str,
        Any,
    ] = Field(
        default_factory=dict,
    )


=====================================================
# API RUNTIME
=====================================================


@dataclass(slots=True)
class PolicyAPIRuntime:
    evaluator: (
        PolicyEvaluator
    )

    approval_service: (
        DeploymentApprovalService
    )

    ai_policy_service: (
        AIPolicyEnforcementService
    )

    async def snapshot(
        self,
    ) -> dict[str, Any]:
        return {
            "service": (
                "policy_api_runtime"
            ),
            "policy_count": len(
                policy_registry,
            ),
            "approval_request_count": len(
                approval_registry,
            ),
            "timestamp_utc": (
                datetime.now(
                    UTC,
                ).isoformat()
            ),
        }


=====================================================
# GLOBAL API RUNTIME
=====================================================

api_runtime: (
    PolicyAPIRuntime | None
) = None

=====================================================
# CONFIGURATION
=====================================================


def configure_policy_api(
    runtime: PolicyAPIRuntime,
) -> None:
    global api_runtime

    api_runtime = runtime

    logger.info(
        "policy_api_configured",
    )


=====================================================
# CREATE POLICY
=====================================================


@router.post(
    "",
)
async def create_policy_endpoint(
    request: (
        CreatePolicyRequestModel
    ),
) -> dict[str, Any]:
    logger.info(
        "policy_create_request_received",
        extra={
            "name": request.name,
            "policy_type": (
                request.policy_type
            ),
        },
    )

    try:
        policy_type = (
            PolicyType(
                request.policy_type,
            )
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=(
                "invalid_policy_type"
            ),
        ) from error

    policy = create_policy(
        name=request.name,
        description=(
            request.description
        ),
        policy_type=policy_type,
        version=request.version,
        metadata=(
            request.metadata
        ),
    )

    policy_registry[
        policy.policy_id
    ] = policy

    logger.info(
        "policy_created",
        extra={
            "policy_id": (
                policy.policy_id
            ),
        },
    )

    return {
        "policy": (
            policy.serialize_policy()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# LIST POLICIES
=====================================================


@router.get(
    "",
)
async def list_policies_endpoint(
) -> dict[str, Any]:
    return {
        "policies": [
            policy.serialize_policy()
            for policy in (
                policy_registry.values()
            )
        ],
        "count": len(
            policy_registry,
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# GET POLICY
=====================================================


@router.get(
    "/{policy_id}",
)
async def get_policy_endpoint(
    policy_id: str,
) -> dict[str, Any]:
    policy = (
        policy_registry.get(
            policy_id,
        )
    )

    if policy is None:
        raise HTTPException(
            status_code=404,
            detail="policy_not_found",
        )

    return {
        "policy": (
            policy.serialize_policy()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# EVALUATE POLICY
=====================================================


@router.post(
    "/{policy_id}/evaluate",
)
async def evaluate_policy_endpoint(
    policy_id: str,
    request: (
        EvaluatePolicyRequestModel
    ),
) -> dict[str, Any]:
    global api_runtime

    if api_runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "api_runtime_unavailable"
            ),
        )

    policy = (
        policy_registry.get(
            policy_id,
        )
    )

    if policy is None:
        raise HTTPException(
            status_code=404,
            detail="policy_not_found",
        )

    evaluate_request = (
        EvaluatePolicyRequest(
            policy=policy,
            payload=(
                request.payload
            ),
            execution_id=(
                request.execution_id
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    response = (
        await api_runtime.evaluator.evaluate(
            request=(
                evaluate_request
            ),
        )
    )

    return {
        "result": (
            response.serialize_response()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# CREATE APPROVAL REQUEST
=====================================================


@router.post(
    "/approvals",
)
async def create_approval_endpoint(
    request: (
        CreateApprovalRequestModel
    ),
) -> dict[str, Any]:
    logger.info(
        "approval_request_create_started",
        extra={
            "tenant_id": (
                request.tenant_id
            ),
            "project_id": (
                request.project_id
            ),
        },
    )

    try:
        approval_type = (
            ApprovalType(
                request.approval_type,
            )
        )

        priority = (
            ApprovalPriority(
                request.priority,
            )
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=(
                "invalid_approval_configuration"
            ),
        ) from error

    approval_request = (
        create_approval_request(
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            approval_type=(
                approval_type
            ),
            priority=priority,
            title=request.title,
            description=(
                request.description
            ),
            requested_by=(
                request.requested_by
            ),
            approvers=(
                request.approvers
            ),
            execution_id=(
                request.execution_id
            ),
            required_approvals=(
                request.required_approvals
            ),
        )
    )

    approval_registry[
        approval_request.request_id
    ] = approval_request

    return {
        "approval_request": (
            approval_request.serialize_request()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# APPROVE DEPLOYMENT
=====================================================


@router.post(
    "/approvals/{request_id}/approve",
)
async def approve_deployment_endpoint(
    request_id: str,
    request: (
        ApproveDeploymentRequestModel
    ),
) -> dict[str, Any]:
    global api_runtime

    if api_runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "api_runtime_unavailable"
            ),
        )

    approval_request = (
        approval_registry.get(
            request_id,
        )
    )

    if approval_request is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "approval_request_not_found"
            ),
        )

    approval_response = (
        await api_runtime.approval_service.approve(
            request=(
                ApproveDeploymentRequest(
                    approval_request=(
                        approval_request
                    ),
                    reviewer_id=(
                        request.reviewer_id
                    ),
                    comments=(
                        request.comments
                    ),
                    deployment_id=(
                        request.deployment_id
                    ),
                    metadata=(
                        request.metadata
                    ),
                )
            ),
        )
    )

    return {
        "result": (
            approval_response.serialize_response()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# ENFORCE AI POLICY
=====================================================


@router.post(
    "/{policy_id}/enforce-ai",
)
async def enforce_ai_policy_endpoint(
    policy_id: str,
    request: (
        EnforceAIPolicyRequestModel
    ),
) -> dict[str, Any]:
    global api_runtime

    if api_runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "api_runtime_unavailable"
            ),
        )

    policy = (
        policy_registry.get(
            policy_id,
        )
    )

    if policy is None:
        raise HTTPException(
            status_code=404,
            detail="policy_not_found",
        )

    enforce_request = (
        EnforceAIPolicyRequest(
            policy=policy,
            provider=(
                request.provider
            ),
            model=request.model,
            prompt=request.prompt,
            tenant_id=(
                request.tenant_id
            ),
            project_id=(
                request.project_id
            ),
            execution_id=(
                request.execution_id
            ),
            metadata=(
                request.metadata
            ),
        )
    )

    response = (
        await api_runtime.ai_policy_service.enforce(
            request=(
                enforce_request
            ),
        )
    )

    return {
        "result": (
            response.serialize_response()
        ),
        "timestamp_utc": (
            datetime.now(
                UTC,
            ).isoformat()
        ),
    }


=====================================================
# RUNTIME DIAGNOSTICS
=====================================================


@router.get(
    "/diagnostics/runtime",
)
async def runtime_diagnostics_endpoint(
) -> dict[str, Any]:
    global api_runtime

    if api_runtime is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "api_runtime_unavailable"
            ),
        )

    return (
        await api_runtime.snapshot()
    )


=====================================================
# FACTORY
=====================================================


def create_policy_api_runtime(
    evaluator: PolicyEvaluator,
    approval_service: (
        DeploymentApprovalService
    ),
    ai_policy_service: (
        AIPolicyEnforcementService
    ),
) -> PolicyAPIRuntime:
    return PolicyAPIRuntime(
        evaluator=evaluator,
        approval_service=(
            approval_service
        ),
        ai_policy_service=(
            ai_policy_service
        ),
    )