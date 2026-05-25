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


export enum SecurityAgentStatus {

    PENDING = "pending",

    ACTIVE = "active",

    ANALYZING = "analyzing",

    ENFORCING = "enforcing",

    VALIDATING = "validating",

    AUDITING = "auditing",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum SecuritySeverity {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export enum SecurityTaskType {

    POLICY_VALIDATION = (
        "policy_validation"
    ),

    THREAT_DETECTION = (
        "threat_detection"
    ),

    COMPLIANCE_AUDIT = (
        "compliance_audit"
    ),

    SECRET_SCANNING = (
        "secret_scanning"
    ),

    ACCESS_REVIEW = (
        "access_review"
    ),

    VULNERABILITY_ANALYSIS = (
        "vulnerability_analysis"
    ),

    INCIDENT_RESPONSE = (
        "incident_response"
    ),

    EXECUTION_GOVERNANCE = (
        "execution_governance"
    ),
}


export enum SecurityDecisionType {

    APPROVE = "approve",

    DENY = "deny",

    ESCALATE = "escalate",

    QUARANTINE = "quarantine",

    REQUIRE_REMEDIATION = (
        "require_remediation"
    ),
}


export enum SecurityArtifactType {

    POLICY_REPORT = (
        "policy_report"
    ),

    AUDIT_REPORT = (
        "audit_report"
    ),

    THREAT_REPORT = (
        "threat_report"
    ),

    REMEDIATION_PLAN = (
        "remediation_plan"
    ),

    INCIDENT_RECORD = (
        "incident_record"
    ),

    COMPLIANCE_EVIDENCE = (
        "compliance_evidence"
    ),
}


export interface SecurityConstraint {

    constraintId: string

    title: string

    description: string

    severity: (
        SecuritySeverity
    )

    mandatory: boolean

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SecurityTask
    extends SnapshotSerializable {

    taskId: string

    title: string

    description: string

    type: (
        SecurityTaskType
    )

    severity: (
        SecuritySeverity
    )

    targetResources: string[]

    requestedCapabilities: string[]

    constraints: string[]

    evidence: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SecurityArtifact
    extends SnapshotSerializable {

    artifactId: string

    taskId: string

    type: (
        SecurityArtifactType
    )

    title: string

    description: string

    checksum: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SecurityFinding
    extends SnapshotSerializable {

    findingId: string

    taskId: string

    severity: (
        SecuritySeverity
    )

    title: string

    description: string

    affectedResources: string[]

    remediation: string

    resolved: boolean

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SecurityDecision
    extends SnapshotSerializable {

    decisionId: string

    taskId: string

    decisionType: (
        SecurityDecisionType
    )

    rationale: string

    approved: boolean

    requiredActions: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SecurityExecutionContext
    extends SnapshotSerializable {

    executionId: string

    participant: (
        CommunicationParticipant
    )

    tasks: SecurityTask[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SecurityExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    status: (
        SecurityAgentStatus
    )

    tasks: SecurityTask[]

    findings: SecurityFinding[]

    artifacts: SecurityArtifact[]

    decisions: SecurityDecision[]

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


export interface SecurityAgentConfiguration {

    agentId: string

    agentName: string

    tenantId: string

    organizationId: string

    workspaceRoot: string

    enableThreatDetection: boolean

    enableSecretScanning: boolean

    enableComplianceValidation: boolean

    enableIncidentResponse: boolean

    allowedFrameworks: string[]

    metadata?: Record<
        string,
        string
    >
}


export interface SecurityAgentMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    findingsDetected: number

    remediationsRequired: number

    escalatedIncidents: number

    approvedExecutions: number

    deniedExecutions: number

    averageLatencyMs: number
}


export function createSecurityTask(
    title: string,
    description: string,
    type: (
        SecurityTaskType
    ),
    severity: (
        SecuritySeverity
    ),
    targetResources: string[],
    requestedCapabilities: string[],
    constraints?: string[],
): SecurityTask {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const taskId = crypto.randomUUID()

    return {

        taskId,

        title,

        description,

        type,

        severity,

        targetResources,

        requestedCapabilities,

        constraints: (
            constraints
            ?? []
        ),

        evidence: [],

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                taskId,

                title,

                type,

                severity,

                targetResourceCount: (
                    targetResources
                    .length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                taskId,

                title,

                description,

                type,

                severity,

                targetResources,

                requestedCapabilities,

                constraints: (
                    constraints
                    ?? []
                ),

                evidence: [],

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createSecurityArtifact(
    taskId: string,
    type: (
        SecurityArtifactType
    ),
    title: string,
    description: string,
    checksum: string,
    metadata?: Record<
        string,
        string
    >,
): SecurityArtifact {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const artifactId = (
        crypto.randomUUID()
    )

    return {

        artifactId,

        taskId,

        type,

        title,

        description,

        checksum,

        metadata: (
            metadata
            ?? {}
        ),

        createdAt,

        snapshot: () => {

            return {
                artifactId,

                taskId,

                type,

                title,

                createdAt,
            }
        },

        serialize: () => {

            return {
                artifactId,

                taskId,

                type,

                title,

                description,

                checksum,

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt,
            }
        },
    }
}


export function createSecurityFinding(
    taskId: string,
    severity: (
        SecuritySeverity
    ),
    title: string,
    description: string,
    affectedResources: string[],
    remediation: string,
    resolved?: boolean,
): SecurityFinding {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const findingId = (
        crypto.randomUUID()
    )

    return {

        findingId,

        taskId,

        severity,

        title,

        description,

        affectedResources,

        remediation,

        resolved: (
            resolved
            ?? false
        ),

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                findingId,

                taskId,

                severity,

                affectedResourceCount: (
                    affectedResources
                    .length
                ),

                resolved: (
                    resolved
                    ?? false
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                findingId,

                taskId,

                severity,

                title,

                description,

                affectedResources,

                remediation,

                resolved: (
                    resolved
                    ?? false
                ),

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createSecurityDecision(
    taskId: string,
    decisionType: (
        SecurityDecisionType
    ),
    rationale: string,
    approved: boolean,
    requiredActions: string[],
): SecurityDecision {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const decisionId = (
        crypto.randomUUID()
    )

    return {

        decisionId,

        taskId,

        decisionType,

        rationale,

        approved,

        requiredActions,

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                decisionId,

                taskId,

                decisionType,

                approved,

                requiredActionCount: (
                    requiredActions
                    .length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                decisionId,

                taskId,

                decisionType,

                rationale,

                approved,

                requiredActions,

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createSecurityExecutionContext(
    participant: (
        CommunicationParticipant
    ),
    tasks: SecurityTask[],
    metadata?: Record<
        string,
        string
    >,
): SecurityExecutionContext {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const executionId = (
        crypto.randomUUID()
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