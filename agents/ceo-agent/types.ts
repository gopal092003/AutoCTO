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


export enum CEOAgentStatus {

    PENDING = "pending",

    ACTIVE = "active",

    THINKING = "thinking",

    PLANNING = "planning",

    EXECUTING = "executing",

    DELEGATING = "delegating",

    COMPLETED = "completed",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum CEOObjectivePriority {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export enum DelegationStrategy {

    ROUND_ROBIN = (
        "round_robin"
    ),

    CAPABILITY_BASED = (
        "capability_based"
    ),

    LOAD_BALANCED = (
        "load_balanced"
    ),

    PRIORITY_WEIGHTED = (
        "priority_weighted"
    ),
}


export enum ExecutiveDecisionType {

    APPROVE = "approve",

    REJECT = "reject",

    ESCALATE = "escalate",

    DELEGATE = "delegate",

    DEFER = "defer",
}


export interface CEOObjective {

    objectiveId: string

    title: string

    description: string

    priority: (
        CEOObjectivePriority
    )

    requestedCapabilities: string[]

    constraints: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string

    dueAt?: string
}


export interface DelegationAssignment {

    assignmentId: string

    objectiveId: string

    assignedAgentId: string

    assignedAgentType: string

    delegationStrategy: (
        DelegationStrategy
    )

    instructions: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ExecutiveDecision
    extends SnapshotSerializable {

    decisionId: string

    objectiveId: string

    decisionType: (
        ExecutiveDecisionType
    )

    rationale: string

    approved: boolean

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface CEOExecutionContext {

    executionId: string

    participant: (
        CommunicationParticipant
    )

    activeObjectives: (
        CEOObjective[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface CEOExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    status: (
        CEOAgentStatus
    )

    objectives: (
        CEOObjective[]
    )

    assignments: (
        DelegationAssignment[]
    )

    decisions: (
        ExecutiveDecision[]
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


export interface CEOAgentMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    delegatedExecutions: number

    approvedDecisions: number

    rejectedDecisions: number

    escalatedDecisions: number

    averageLatencyMs: number
}


export interface CEOAgentConfiguration {

    agentId: string

    agentName: string

    organizationId: string

    tenantId: string

    delegationStrategy: (
        DelegationStrategy
    )

    maximumConcurrentObjectives: number

    enableGuardrails: boolean

    enablePolicyValidation: boolean

    metadata: Record<
        string,
        string
    >
}


export function createCEOObjective(
    title: string,
    description: string,
    priority?: (
        CEOObjectivePriority
    ),
    requestedCapabilities?: string[],
    constraints?: string[],
    metadata?: Record<
        string,
        string
    >,
    dueAt?: string,
): CEOObjective {

    return {
        objectiveId: (
            crypto.randomUUID()
        ),

        title,

        description,

        priority: (
            priority
            ?? CEOObjectivePriority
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


export function createDelegationAssignment(
    objectiveId: string,
    assignedAgentId: string,
    assignedAgentType: string,
    instructions: string,
    delegationStrategy?: (
        DelegationStrategy
    ),
    metadata?: Record<
        string,
        string
    >,
): DelegationAssignment {

    return {
        assignmentId: (
            crypto.randomUUID()
        ),

        objectiveId,

        assignedAgentId,

        assignedAgentType,

        delegationStrategy: (
            delegationStrategy
            ?? DelegationStrategy
            .CAPABILITY_BASED
        ),

        instructions,

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createExecutiveDecision(
    objectiveId: string,
    decisionType: (
        ExecutiveDecisionType
    ),
    rationale: string,
    approved: boolean,
    metadata?: Record<
        string,
        string
    >,
): ExecutiveDecision {

    const timestamp = (
        new Date()
        .toISOString()
    )

    return {
        decisionId: (
            crypto.randomUUID()
        ),

        objectiveId,

        decisionType,

        rationale,

        approved,

        metadata: (
            metadata ?? {}
        ),

        createdAt: timestamp,

        snapshot: () => {

            return {
                decisionId: (
                    decision
                    .decisionId
                ),

                objectiveId,

                decisionType,

                approved,

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt: timestamp,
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

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt: timestamp,
            }
        },
    }

    const decision: (
        ExecutiveDecision
    ) = (
        {} as ExecutiveDecision
    )
}


export function createCEOExecutionContext(
    participant: (
        CommunicationParticipant
    ),
    objectives?: (
        CEOObjective[]
    ),
    metadata?: Record<
        string,
        string
    >,
): CEOExecutionContext {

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