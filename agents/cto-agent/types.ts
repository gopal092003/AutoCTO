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


export enum CTOAgentStatus {

    PENDING = "pending",

    ACTIVE = "active",

    ANALYZING = "analyzing",

    ARCHITECTING = (
        "architecting"
    ),

    VALIDATING = "validating",

    EXECUTING = "executing",

    DEGRADED = "degraded",

    COMPLETED = "completed",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum TechnicalPriority {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export enum ArchitectureDecisionType {

    APPROVE = "approve",

    REJECT = "reject",

    REVISE = "revise",

    ESCALATE = "escalate",

    DEFER = "defer",
}


export enum SystemDomainType {

    PLATFORM = "platform",

    INFRASTRUCTURE = (
        "infrastructure"
    ),

    APPLICATION = (
        "application"
    ),

    DATA = "data",

    SECURITY = "security",

    OBSERVABILITY = (
        "observability"
    ),

    AI = "ai",
}


export interface TechnicalObjective {

    objectiveId: string

    title: string

    description: string

    domain: (
        SystemDomainType
    )

    priority: (
        TechnicalPriority
    )

    requestedCapabilities: string[]

    constraints: string[]

    acceptanceCriteria: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string

    dueAt?: string
}


export interface ArchitectureDecision
    extends SnapshotSerializable {

    decisionId: string

    objectiveId: string

    decisionType: (
        ArchitectureDecisionType
    )

    rationale: string

    approved: boolean

    impactedDomains: (
        SystemDomainType[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TechnicalExecutionContext {

    executionId: string

    participant: (
        CommunicationParticipant
    )

    activeObjectives: (
        TechnicalObjective[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TechnicalExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    status: (
        CTOAgentStatus
    )

    objectives: (
        TechnicalObjective[]
    )

    architectureDecisions: (
        ArchitectureDecision[]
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


export interface CTOAgentMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    approvedArchitectures: number

    rejectedArchitectures: number

    escalatedArchitectures: number

    averageLatencyMs: number
}


export interface CTOAgentConfiguration {

    agentId: string

    agentName: string

    organizationId: string

    tenantId: string

    enableArchitectureValidation: boolean

    enableRiskAssessment: boolean

    enableGuardrails: boolean

    enablePolicyValidation: boolean

    maximumConcurrentObjectives: number

    metadata: Record<
        string,
        string
    >
}


export function createTechnicalObjective(
    title: string,
    description: string,
    domain: (
        SystemDomainType
    ),
    priority?: (
        TechnicalPriority
    ),
    requestedCapabilities?: string[],
    constraints?: string[],
    acceptanceCriteria?: string[],
    metadata?: Record<
        string,
        string
    >,
    dueAt?: string,
): TechnicalObjective {

    return {
        objectiveId: (
            crypto.randomUUID()
        ),

        title,

        description,

        domain,

        priority: (
            priority
            ?? TechnicalPriority
            .MEDIUM
        ),

        requestedCapabilities: (
            requestedCapabilities
            ?? []
        ),

        constraints: (
            constraints
            ?? []
        ),

        acceptanceCriteria: (
            acceptanceCriteria
            ?? []
        ),

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),

        dueAt,
    }
}


export function createArchitectureDecision(
    objectiveId: string,
    decisionType: (
        ArchitectureDecisionType
    ),
    rationale: string,
    approved: boolean,
    impactedDomains: (
        SystemDomainType[]
    ),
    metadata?: Record<
        string,
        string
    >,
): ArchitectureDecision {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const decision: (
        ArchitectureDecision
    ) = {

        decisionId: (
            crypto.randomUUID()
        ),

        objectiveId,

        decisionType,

        rationale,

        approved,

        impactedDomains,

        metadata: (
            metadata ?? {}
        ),

        createdAt,

        snapshot: () => {

            return {
                decisionId: (
                    decision
                    .decisionId
                ),

                objectiveId,

                decisionType,

                approved,

                impactedDomainCount: (
                    impactedDomains
                    .length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                decisionId: (
                    decision
                    .decisionId
                ),

                objectiveId,

                decisionType,

                rationale,

                approved,

                impactedDomains,

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt,
            }
        },
    }

    return decision
}


export function createTechnicalExecutionContext(
    participant: (
        CommunicationParticipant
    ),
    objectives?: (
        TechnicalObjective[]
    ),
    metadata?: Record<
        string,
        string
    >,
): TechnicalExecutionContext {

    return {
        executionId: (
            crypto.randomUUID()
        ),

        participant,

        activeObjectives: (
            objectives
            ?? []
        ),

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}