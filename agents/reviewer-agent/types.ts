import crypto from "node:crypto"

import {
    JsonObject,
    SnapshotSerializable,
} from "../sdk/types.js"

import {
    CommunicationParticipant,
} from "../shared/communication/types.js"

import {
    ExecutionPolicyDecision,
} from "../shared/policies/execution_policy.js"

import {
    GuardrailEvaluationResult,
} from "../shared/policies/guardrails.js"

import {
    PlanExecutionResult,
} from "../shared/reasoning/plan_and_execute.js"

import {
    ReactLoopResult,
} from "../shared/reasoning/react_loop.js"


export enum ReviewerAgentStatus {

    PENDING = "pending",

    ACTIVE = "active",

    ANALYZING = "analyzing",

    REVIEWING = "reviewing",

    VALIDATING = "validating",

    ESCALATING = "escalating",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum ReviewType {

    CODE_REVIEW = "code_review",

    ARCHITECTURE_REVIEW = (
        "architecture_review"
    ),

    SECURITY_REVIEW = (
        "security_review"
    ),

    COMPLIANCE_REVIEW = (
        "compliance_review"
    ),

    PERFORMANCE_REVIEW = (
        "performance_review"
    ),

    RELEASE_REVIEW = (
        "release_review"
    ),
}


export enum ReviewSeverity {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export enum ReviewStatus {

    PENDING = "pending",

    APPROVED = "approved",

    CHANGES_REQUIRED = (
        "changes_required"
    ),

    REJECTED = "rejected",

    ESCALATED = "escalated",
}


export enum ReviewArtifactType {

    SOURCE_CODE = "source_code",

    DOCUMENTATION = (
        "documentation"
    ),

    CONFIGURATION = (
        "configuration"
    ),

    INFRASTRUCTURE = (
        "infrastructure"
    ),

    TEST_SUITE = "test_suite",

    RELEASE_PACKAGE = (
        "release_package"
    ),
}


export interface ReviewArtifact
    extends SnapshotSerializable {

    artifactId: string

    artifactType: (
        ReviewArtifactType
    )

    name: string

    path: string

    checksum: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReviewComment
    extends SnapshotSerializable {

    commentId: string

    severity: (
        ReviewSeverity
    )

    filePath?: string

    lineNumber?: number

    title: string

    description: string

    recommendation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReviewTask
    extends SnapshotSerializable {

    taskId: string

    reviewType: (
        ReviewType
    )

    title: string

    description: string

    artifacts: (
        ReviewArtifact[]
    )

    constraints: string[]

    requestedCapabilities: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReviewDecision
    extends SnapshotSerializable {

    decisionId: string

    taskId: string

    status: (
        ReviewStatus
    )

    rationale: string

    requiredActions: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReviewExecutionContext
    extends SnapshotSerializable {

    executionId: string

    participant: (
        CommunicationParticipant
    )

    tasks: (
        ReviewTask[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReviewExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    status: (
        ReviewerAgentStatus
    )

    tasks: (
        ReviewTask[]
    )

    comments: (
        ReviewComment[]
    )

    decisions: (
        ReviewDecision[]
    )

    policyDecision?: (
        ExecutionPolicyDecision
    )

    guardrailResult?: (
        GuardrailEvaluationResult
    )

    planningResult?: (
        PlanExecutionResult
    )

    reactLoopResult?: (
        ReactLoopResult
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReviewerAgentConfiguration {

    agentId: string

    agentName: string

    tenantId: string

    organizationId: string

    workspaceRoot: string

    enableSecurityReview: boolean

    enableComplianceValidation: boolean

    enableReleaseGovernance: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface ReviewerAgentMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    approvedReviews: number

    rejectedReviews: number

    escalatedReviews: number

    generatedComments: number

    averageLatencyMs: number
}


export function createReviewArtifact(
    artifactType: (
        ReviewArtifactType
    ),
    name: string,
    path: string,
    checksum: string,
): ReviewArtifact {

    const artifactId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        artifactId,

        artifactType,

        name,

        path,

        checksum,

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                artifactId,

                artifactType,

                name,

                path,

                createdAt,
            }
        },

        serialize: () => {

            return {
                artifactId,

                artifactType,

                name,

                path,

                checksum,

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createReviewComment(
    severity: (
        ReviewSeverity
    ),
    title: string,
    description: string,
    recommendation: string,
    filePath?: string,
    lineNumber?: number,
): ReviewComment {

    const commentId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        commentId,

        severity,

        filePath,

        lineNumber,

        title,

        description,

        recommendation,

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                commentId,

                severity,

                title,

                filePath,

                lineNumber,

                createdAt,
            }
        },

        serialize: () => {

            return {
                commentId,

                severity,

                filePath,

                lineNumber,

                title,

                description,

                recommendation,

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createReviewTask(
    reviewType: (
        ReviewType
    ),
    title: string,
    description: string,
    artifacts: (
        ReviewArtifact[]
    ),
    constraints?: string[],
    requestedCapabilities?: string[],
): ReviewTask {

    const taskId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        taskId,

        reviewType,

        title,

        description,

        artifacts,

        constraints: (
            constraints
            ?? []
        ),

        requestedCapabilities: (
            requestedCapabilities
            ?? []
        ),

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                taskId,

                reviewType,

                title,

                artifactCount: (
                    artifacts.length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                taskId,

                reviewType,

                title,

                description,

                artifacts: (
                    artifacts.map(
                        (
                            artifact,
                        ) => {

                            return (
                                artifact
                                .serialize()
                            )
                        },
                    )
                ),

                constraints: (
                    constraints
                    ?? []
                ),

                requestedCapabilities: (
                    requestedCapabilities
                    ?? []
                ),

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createReviewDecision(
    taskId: string,
    status: (
        ReviewStatus
    ),
    rationale: string,
    requiredActions?: string[],
): ReviewDecision {

    const decisionId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        decisionId,

        taskId,

        status,

        rationale,

        requiredActions: (
            requiredActions
            ?? []
        ),

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                decisionId,

                taskId,

                status,

                requiredActionCount: (
                    (
                        requiredActions
                        ?? []
                    ).length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                decisionId,

                taskId,

                status,

                rationale,

                requiredActions: (
                    requiredActions
                    ?? []
                ),

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createReviewExecutionContext(
    participant: (
        CommunicationParticipant
    ),
    tasks: (
        ReviewTask[]
    ),
    metadata?: Record<
        string,
        string
    >,
): ReviewExecutionContext {

    const executionId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        executionId,

        participant,

        tasks,

        metadata: (
            metadata
            ?? {}
        ),

        createdAt,

        snapshot: () => {

            return {
                executionId,

                participantId: (
                    participant
                    .participantId
                ),

                taskCount: (
                    tasks.length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                executionId,

                participant: (
                    participant
                    .serialize()
                ),

                tasks: (
                    tasks.map(
                        (
                            task,
                        ) => {

                            return (
                                task
                                .serialize()
                            )
                        },
                    )
                ),

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt,
            }
        },
    }
}