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


export enum EngineerAgentStatus {

    PENDING = "pending",

    ACTIVE = "active",

    PLANNING = "planning",

    IMPLEMENTING = (
        "implementing"
    ),

    TESTING = "testing",

    VALIDATING = "validating",

    DEPLOYING = "deploying",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum EngineeringPriority {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export enum EngineeringTaskType {

    FEATURE = "feature",

    BUGFIX = "bugfix",

    REFACTOR = "refactor",

    API = "api",

    INFRASTRUCTURE = (
        "infrastructure"
    ),

    TESTING = "testing",

    DOCUMENTATION = (
        "documentation"
    ),

    SECURITY = "security",

    OBSERVABILITY = (
        "observability"
    ),

    AUTOMATION = (
        "automation"
    ),
}


export enum ImplementationDecisionType {

    APPROVE = "approve",

    REJECT = "reject",

    ESCALATE = "escalate",

    RETRY = "retry",

    DEFER = "defer",
}


export interface EngineeringTask {

    taskId: string

    title: string

    description: string

    type: (
        EngineeringTaskType
    )

    priority: (
        EngineeringPriority
    )

    requestedCapabilities: string[]

    constraints: string[]

    acceptanceCriteria: string[]

    targetFiles: string[]

    dependencies: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string

    dueAt?: string
}


export interface ImplementationArtifact
    extends SnapshotSerializable {

    artifactId: string

    taskId: string

    artifactType: string

    filePath: string

    language: string

    summary: string

    checksum: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TestExecutionResult
    extends SnapshotSerializable {

    testRunId: string

    taskId: string

    successful: boolean

    totalTests: number

    passedTests: number

    failedTests: number

    coveragePercentage: number

    executionLog: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ImplementationDecision
    extends SnapshotSerializable {

    decisionId: string

    taskId: string

    decisionType: (
        ImplementationDecisionType
    )

    rationale: string

    approved: boolean

    impactedFiles: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface EngineeringExecutionContext {

    executionId: string

    participant: (
        CommunicationParticipant
    )

    activeTasks: (
        EngineeringTask[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface EngineeringExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    status: (
        EngineerAgentStatus
    )

    tasks: (
        EngineeringTask[]
    )

    implementationArtifacts: (
        ImplementationArtifact[]
    )

    testResults: (
        TestExecutionResult[]
    )

    implementationDecisions: (
        ImplementationDecision[]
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


export interface EngineerAgentMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    generatedArtifacts: number

    executedTests: number

    approvedImplementations: number

    escalatedImplementations: number

    averageLatencyMs: number
}


export interface EngineerAgentConfiguration {

    agentId: string

    agentName: string

    organizationId: string

    tenantId: string

    enableTesting: boolean

    enableValidation: boolean

    enableDeployment: boolean

    enableGuardrails: boolean

    enablePolicyValidation: boolean

    maximumConcurrentTasks: number

    workspaceRoot: string

    metadata: Record<
        string,
        string
    >
}


export function createEngineeringTask(
    title: string,
    description: string,
    type: (
        EngineeringTaskType
    ),
    priority?: (
        EngineeringPriority
    ),
    requestedCapabilities?: string[],
    constraints?: string[],
    acceptanceCriteria?: string[],
    targetFiles?: string[],
    dependencies?: string[],
    metadata?: Record<
        string,
        string
    >,
    dueAt?: string,
): EngineeringTask {

    return {
        taskId: (
            crypto.randomUUID()
        ),

        title,

        description,

        type,

        priority: (
            priority
            ?? EngineeringPriority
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

        targetFiles: (
            targetFiles
            ?? []
        ),

        dependencies: (
            dependencies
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


export function createImplementationArtifact(
    taskId: string,
    artifactType: string,
    filePath: string,
    language: string,
    summary: string,
    checksum: string,
    metadata?: Record<
        string,
        string
    >,
): ImplementationArtifact {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const artifact: (
        ImplementationArtifact
    ) = {

        artifactId: (
            crypto.randomUUID()
        ),

        taskId,

        artifactType,

        filePath,

        language,

        summary,

        checksum,

        metadata: (
            metadata ?? {}
        ),

        createdAt,

        snapshot: () => {

            return {
                artifactId: (
                    artifact
                    .artifactId
                ),

                taskId,

                artifactType,

                filePath,

                language,

                createdAt,
            }
        },

        serialize: () => {

            return {
                artifactId: (
                    artifact
                    .artifactId
                ),

                taskId,

                artifactType,

                filePath,

                language,

                summary,

                checksum,

                metadata: (
                    metadata ?? {}
                ),

                createdAt,
            }
        },
    }

    return artifact
}


export function createTestExecutionResult(
    taskId: string,
    successful: boolean,
    totalTests: number,
    passedTests: number,
    failedTests: number,
    coveragePercentage: number,
    executionLog: string[],
    metadata?: Record<
        string,
        string
    >,
): TestExecutionResult {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const result: (
        TestExecutionResult
    ) = {

        testRunId: (
            crypto.randomUUID()
        ),

        taskId,

        successful,

        totalTests,

        passedTests,

        failedTests,

        coveragePercentage,

        executionLog,

        metadata: (
            metadata ?? {}
        ),

        createdAt,

        snapshot: () => {

            return {
                testRunId: (
                    result
                    .testRunId
                ),

                taskId,

                successful,

                totalTests,

                passedTests,

                failedTests,

                coveragePercentage,

                createdAt,
            }
        },

        serialize: () => {

            return {
                testRunId: (
                    result
                    .testRunId
                ),

                taskId,

                successful,

                totalTests,

                passedTests,

                failedTests,

                coveragePercentage,

                executionLog,

                metadata: (
                    metadata ?? {}
                ),

                createdAt,
            }
        },
    }

    return result
}


export function createImplementationDecision(
    taskId: string,
    decisionType: (
        ImplementationDecisionType
    ),
    rationale: string,
    approved: boolean,
    impactedFiles: string[],
    metadata?: Record<
        string,
        string
    >,
): ImplementationDecision {

    const createdAt = (
        new Date()
        .toISOString()
    )

    const decision: (
        ImplementationDecision
    ) = {

        decisionId: (
            crypto.randomUUID()
        ),

        taskId,

        decisionType,

        rationale,

        approved,

        impactedFiles,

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

                taskId,

                decisionType,

                approved,

                impactedFileCount: (
                    impactedFiles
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

                taskId,

                decisionType,

                rationale,

                approved,

                impactedFiles,

                metadata: (
                    metadata ?? {}
                ),

                createdAt,
            }
        },
    }

    return decision
}


export function createEngineeringExecutionContext(
    participant: (
        CommunicationParticipant
    ),
    tasks?: (
        EngineeringTask[]
    ),
    metadata?: Record<
        string,
        string
    >,
): EngineeringExecutionContext {

    return {
        executionId: (
            crypto.randomUUID()
        ),

        participant,

        activeTasks: (
            tasks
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