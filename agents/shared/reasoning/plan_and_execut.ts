import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    ChainOfThoughtEngine,
    ConfidenceLevel,
    ReasoningStep,
    ReasoningStepType,
    createChainOfThoughtEngine,
} from "./chain_of_thought.js"


export enum PlanExecutionStatus {

    PENDING = "pending",

    PLANNING = "planning",

    EXECUTING = "executing",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum PlanStepStatus {

    PENDING = "pending",

    READY = "ready",

    RUNNING = "running",

    COMPLETED = "completed",

    FAILED = "failed",

    BLOCKED = "blocked",
}


export enum PlanStepType {

    ANALYSIS = "analysis",

    TOOL_EXECUTION = (
        "tool_execution"
    ),

    MEMORY_OPERATION = (
        "memory_operation"
    ),

    FILE_OPERATION = (
        "file_operation"
    ),

    VALIDATION = "validation",

    RESPONSE_GENERATION = (
        "response_generation"
    ),
}


export interface ExecutionDependency {

    dependencyId: string

    stepId: string

    required: boolean
}


export interface ExecutionPlanStep {

    stepId: string

    title: string

    description: string

    stepType: (
        PlanStepType
    )

    status: (
        PlanStepStatus
    )

    dependencies: (
        ExecutionDependency[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string

    updatedAt: string
}


export interface ExecutionPlan
    extends SnapshotSerializable {

    planId: string

    executionId: string

    title: string

    description: string

    status: (
        PlanExecutionStatus
    )

    steps: (
        ExecutionPlanStep[]
    )

    totalSteps: number

    completedSteps: number

    failedSteps: number

    metadata: Record<
        string,
        string
    >

    createdAt: string

    updatedAt: string
}


export interface PlanExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    status: (
        PlanExecutionStatus
    )

    completedSteps: number

    failedSteps: number

    reasoningSteps: (
        ReasoningStep[]
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface PlanExecutionContext {

    addReasoningStep(
        stepType: (
            ReasoningStepType
        ),
        title: string,
        content: string,
        confidenceLevel: (
            ConfidenceLevel
        ),
        metadata?: Record<
            string,
            string
        >,
    ): ReasoningStep

    updateStepStatus(
        stepId: string,
        status: (
            PlanStepStatus
        ),
    ): void

    getPlan(): ExecutionPlan
}


export interface PlanExecutionMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    degradedExecutions: number

    totalPlans: number

    totalSteps: number

    averageStepsPerPlan: number

    averageLatencyMs: number
}


export class PlanAndExecuteEngine
    implements SnapshotSerializable {

    public readonly engineId: string

    public readonly reasoningEngine: (
        ChainOfThoughtEngine
    )

    public readonly createdAt: string

    public status: (
        PlanExecutionStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public degradedExecutions: number

    public totalPlans: number

    public totalSteps: number

    public averageStepsPerPlan: number

    public averageLatencyMs: number

    public readonly plans: (
        ExecutionPlan[]
    )

    public constructor() {

        this.engineId = (
            crypto.randomUUID()
        )

        this.reasoningEngine = (
            createChainOfThoughtEngine()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            PlanExecutionStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.degradedExecutions = 0

        this.totalPlans = 0

        this.totalSteps = 0

        this.averageStepsPerPlan = 0

        this.averageLatencyMs = 0

        this.plans = []
    }

    public activate(): void {

        this.status = (
            PlanExecutionStatus
            .PLANNING
        )
    }

    public degrade(): void {

        this.status = (
            PlanExecutionStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            PlanExecutionStatus
            .FAILED
        )
    }

    public createPlan(
        executionId: string,
        title: string,
        description: string,
        steps: (
            ExecutionPlanStep[]
        ),
        metadata?: Record<
            string,
            string
        >,
    ): ExecutionPlan {

        const timestamp = (
            new Date()
            .toISOString()
        )

        const plan: (
            ExecutionPlan
        ) = {

            planId: (
                crypto.randomUUID()
            ),

            executionId,

            title,

            description,

            status: (
                PlanExecutionStatus
                .PLANNING
            ),

            steps,

            totalSteps: (
                steps.length
            ),

            completedSteps: 0,

            failedSteps: 0,

            metadata: (
                metadata ?? {}
            ),

            createdAt: timestamp,

            updatedAt: timestamp,

            snapshot: () => {

                return {
                    planId: (
                        plan.planId
                    ),

                    executionId,

                    title,

                    description,

                    status: (
                        plan.status
                    ),

                    totalSteps: (
                        plan
                        .totalSteps
                    ),

                    completedSteps: (
                        plan
                        .completedSteps
                    ),

                    failedSteps: (
                        plan
                        .failedSteps
                    ),

                    metadata: (
                        plan
                        .metadata
                    ),

                    createdAt: (
                        plan
                        .createdAt
                    ),

                    updatedAt: (
                        plan
                        .updatedAt
                    ),
                }
            },

            serialize: () => {

                return {
                    planId: (
                        plan.planId
                    ),

                    executionId,

                    title,

                    description,

                    status: (
                        plan.status
                    ),

                    steps: (
                        plan.steps
                    ),

                    totalSteps: (
                        plan
                        .totalSteps
                    ),

                    completedSteps: (
                        plan
                        .completedSteps
                    ),

                    failedSteps: (
                        plan
                        .failedSteps
                    ),

                    metadata: (
                        plan
                        .metadata
                    ),

                    createdAt: (
                        plan
                        .createdAt
                    ),

                    updatedAt: (
                        plan
                        .updatedAt
                    ),
                }
            },
        }

        this.totalPlans += 1

        this.totalSteps += (
            steps.length
        )

        this.averageStepsPerPlan = (
            (
                this
                .averageStepsPerPlan
                + steps.length
            )
            / 2
        )

        this.plans.push(
            plan,
        )

        return plan
    }

    public async executePlan(
        plan: ExecutionPlan,
        executor: (
            context: (
                PlanExecutionContext
            ),
        ) => Promise<boolean>,
        metadata?: Record<
            string,
            string
        >,
    ): Promise<
        PlanExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        this.status = (
            PlanExecutionStatus
            .EXECUTING
        )

        plan.status = (
            PlanExecutionStatus
            .EXECUTING
        )

        const reasoningSteps: (
            ReasoningStep[]
        ) = []

        const context: (
            PlanExecutionContext
        ) = {

            addReasoningStep: (
                stepType,
                title,
                content,
                confidenceLevel,
                stepMetadata,
            ) => {

                const step = {
                    stepId: (
                        crypto.randomUUID()
                    ),

                    stepType,

                    title,

                    content,

                    confidenceLevel,

                    metadata: (
                        stepMetadata
                        ?? {}
                    ),

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }

                reasoningSteps.push(
                    step,
                )

                return step
            },

            updateStepStatus: (
                stepId,
                status,
            ) => {

                const step = (
                    plan.steps.find(
                        (
                            candidate,
                        ) => {

                            return (
                                candidate
                                .stepId
                                === stepId
                            )
                        },
                    )
                )

                if (
                    step !== undefined
                ) {

                    step.status = (
                        status
                    )

                    step.updatedAt = (
                        new Date()
                        .toISOString()
                    )

                    plan.completedSteps = (
                        plan.steps
                        .filter(
                            (
                                candidate,
                            ) => {

                                return (
                                    candidate
                                    .status
                                    === PlanStepStatus
                                    .COMPLETED
                                )
                            },
                        )
                        .length
                    )

                    plan.failedSteps = (
                        plan.steps
                        .filter(
                            (
                                candidate,
                            ) => {

                                return (
                                    candidate
                                    .status
                                    === PlanStepStatus
                                    .FAILED
                                )
                            },
                        )
                        .length
                    )
                }
            },

            getPlan: () => {

                return plan
            },
        }

        try {

            const successful = (
                await executor(
                    context,
                )
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalExecutions += 1

            if (successful) {

                this.successfulExecutions += 1

                this.status = (
                    PlanExecutionStatus
                    .COMPLETED
                )

                plan.status = (
                    PlanExecutionStatus
                    .COMPLETED
                )
            }

            else {

                this.failedExecutions += 1

                this.status = (
                    PlanExecutionStatus
                    .FAILED
                )

                plan.status = (
                    PlanExecutionStatus
                    .FAILED
                )
            }

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            plan.updatedAt = (
                new Date()
                .toISOString()
            )

            return {
                executionId: (
                    plan
                    .executionId
                ),

                successful,

                status: successful
                    ? (
                        PlanExecutionStatus
                        .COMPLETED
                    )
                    : (
                        PlanExecutionStatus
                        .FAILED
                    ),

                completedSteps: (
                    plan
                    .completedSteps
                ),

                failedSteps: (
                    plan
                    .failedSteps
                ),

                reasoningSteps,

                latencyMs,

                metadata: (
                    metadata ?? {}
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        executionId: (
                            plan
                            .executionId
                        ),

                        successful,

                        status: successful
                            ? (
                                PlanExecutionStatus
                                .COMPLETED
                            )
                            : (
                                PlanExecutionStatus
                                .FAILED
                            ),

                        completedSteps: (
                            plan
                            .completedSteps
                        ),

                        failedSteps: (
                            plan
                            .failedSteps
                        ),

                        latencyMs,

                        metadata: (
                            metadata
                            ?? {}
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            plan
                            .executionId
                        ),

                        successful,

                        status: successful
                            ? (
                                PlanExecutionStatus
                                .COMPLETED
                            )
                            : (
                                PlanExecutionStatus
                                .FAILED
                            ),

                        completedSteps: (
                            plan
                            .completedSteps
                        ),

                        failedSteps: (
                            plan
                            .failedSteps
                        ),

                        reasoningSteps,

                        latencyMs,

                        metadata: (
                            metadata
                            ?? {}
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            }

        } catch (error) {

            this.totalExecutions += 1

            this.failedExecutions += 1

            this.fail()

            plan.status = (
                PlanExecutionStatus
                .FAILED
            )

            plan.updatedAt = (
                new Date()
                .toISOString()
            )

            return {
                executionId: (
                    plan
                    .executionId
                ),

                successful: false,

                status: (
                    PlanExecutionStatus
                    .FAILED
                ),

                completedSteps: (
                    plan
                    .completedSteps
                ),

                failedSteps: (
                    plan
                    .failedSteps
                    + 1
                ),

                reasoningSteps: [
                    ...reasoningSteps,

                    {
                        stepId: (
                            crypto.randomUUID()
                        ),

                        stepType: (
                            ReasoningStepType
                            .REFLECTION
                        ),

                        title: (
                            "Plan Execution Failure"
                        ),

                        content: (
                            error instanceof Error
                                ? error.message
                                : "Unknown plan execution failure"
                        ),

                        confidenceLevel: (
                            ConfidenceLevel
                            .LOW
                        ),

                        metadata: {},

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    },
                ],

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                metadata: (
                    metadata ?? {}
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        executionId: (
                            plan
                            .executionId
                        ),

                        successful: false,

                        status: (
                            PlanExecutionStatus
                            .FAILED
                        ),

                        completedSteps: (
                            plan
                            .completedSteps
                        ),

                        failedSteps: (
                            plan
                            .failedSteps
                            + 1
                        ),

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        metadata: (
                            metadata
                            ?? {}
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            plan
                            .executionId
                        ),

                        successful: false,

                        status: (
                            PlanExecutionStatus
                            .FAILED
                        ),

                        completedSteps: (
                            plan
                            .completedSteps
                        ),

                        failedSteps: (
                            plan
                            .failedSteps
                            + 1
                        ),

                        reasoningSteps: [
                            ...reasoningSteps,

                            {
                                stepId: (
                                    crypto.randomUUID()
                                ),

                                stepType: (
                                    ReasoningStepType
                                    .REFLECTION
                                ),

                                title: (
                                    "Plan Execution Failure"
                                ),

                                content: (
                                    error instanceof Error
                                        ? error.message
                                        : "Unknown plan execution failure"
                                ),

                                confidenceLevel: (
                                    ConfidenceLevel
                                    .LOW
                                ),

                                metadata: {},

                                createdAt: (
                                    new Date()
                                    .toISOString()
                                ),
                            },
                        ],

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        metadata: (
                            metadata
                            ?? {}
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            }
        }
    }

    public metrics(
    ): PlanExecutionMetrics {

        return {
            totalExecutions: (
                this.totalExecutions
            ),

            successfulExecutions: (
                this
                .successfulExecutions
            ),

            failedExecutions: (
                this
                .failedExecutions
            ),

            degradedExecutions: (
                this
                .degradedExecutions
            ),

            totalPlans: (
                this.totalPlans
            ),

            totalSteps: (
                this.totalSteps
            ),

            averageStepsPerPlan: (
                this
                .averageStepsPerPlan
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalExecutions: (
                        this
                        .totalExecutions
                    ),

                    successfulExecutions: (
                        this
                        .successfulExecutions
                    ),

                    failedExecutions: (
                        this
                        .failedExecutions
                    ),

                    degradedExecutions: (
                        this
                        .degradedExecutions
                    ),

                    totalPlans: (
                        this
                        .totalPlans
                    ),

                    totalSteps: (
                        this
                        .totalSteps
                    ),

                    averageStepsPerPlan: (
                        this
                        .averageStepsPerPlan
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalExecutions: (
                        this
                        .totalExecutions
                    ),

                    successfulExecutions: (
                        this
                        .successfulExecutions
                    ),

                    failedExecutions: (
                        this
                        .failedExecutions
                    ),

                    degradedExecutions: (
                        this
                        .degradedExecutions
                    ),

                    totalPlans: (
                        this
                        .totalPlans
                    ),

                    totalSteps: (
                        this
                        .totalSteps
                    ),

                    averageStepsPerPlan: (
                        this
                        .averageStepsPerPlan
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            engineId: (
                this.engineId
            ),

            status: this.status,

            totalExecutions: (
                this.totalExecutions
            ),

            successfulExecutions: (
                this
                .successfulExecutions
            ),

            failedExecutions: (
                this
                .failedExecutions
            ),

            degradedExecutions: (
                this
                .degradedExecutions
            ),

            totalPlans: (
                this.totalPlans
            ),

            totalSteps: (
                this.totalSteps
            ),

            averageStepsPerPlan: (
                this
                .averageStepsPerPlan
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            plans: (
                this.plans.map(
                    (
                        plan,
                    ) => {

                        return (
                            plan.snapshot()
                        )
                    },
                )
            ),

            reasoningEngine: (
                this
                .reasoningEngine
                .snapshot()
            ),

            metrics: (
                this.metrics()
                .snapshot()
            ),

            createdAt: (
                this.createdAt
            ),
        }
    }

    public serialize(): JsonObject {

        return this.snapshot()
    }
}


export function createExecutionDependency(
    stepId: string,
    required?: boolean,
): ExecutionDependency {

    return {
        dependencyId: (
            crypto.randomUUID()
        ),

        stepId,

        required: (
            required ?? true
        ),
    }
}


export function createExecutionPlanStep(
    title: string,
    description: string,
    stepType: (
        PlanStepType
    ),
    dependencies?: (
        ExecutionDependency[]
    ),
    metadata?: Record<
        string,
        string
    >,
): ExecutionPlanStep {

    const timestamp = (
        new Date()
        .toISOString()
    )

    return {
        stepId: (
            crypto.randomUUID()
        ),

        title,

        description,

        stepType,

        status: (
            PlanStepStatus
            .PENDING
        ),

        dependencies: (
            dependencies ?? []
        ),

        metadata: (
            metadata ?? {}
        ),

        createdAt: timestamp,

        updatedAt: timestamp,
    }
}


export function createPlanAndExecuteEngine(
): PlanAndExecuteEngine {

    const engine = (
        new PlanAndExecuteEngine()
    )

    engine.activate()

    return engine
}