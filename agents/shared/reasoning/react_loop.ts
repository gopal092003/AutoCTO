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


export enum ReactLoopStatus {

    PENDING = "pending",

    ACTIVE = "active",

    RUNNING = "running",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum ReactLoopPhase {

    REASON = "reason",

    ACT = "act",

    OBSERVE = "observe",

    REFLECT = "reflect",

    TERMINATE = "terminate",
}


export enum ReactActionType {

    TOOL_EXECUTION = (
        "tool_execution"
    ),

    MEMORY_LOOKUP = (
        "memory_lookup"
    ),

    HTTP_REQUEST = (
        "http_request"
    ),

    FILE_OPERATION = (
        "file_operation"
    ),

    USER_RESPONSE = (
        "user_response"
    ),
}


export interface ReactLoopAction {

    actionId: string

    actionType: (
        ReactActionType
    )

    actionName: string

    payload: JsonObject

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReactLoopObservation {

    observationId: string

    phase: ReactLoopPhase

    summary: string

    details: string

    successful: boolean

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReactLoopExecutionContext {

    addReasoningStep(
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

    registerAction(
        action: (
            ReactLoopAction
        ),
    ): void

    registerObservation(
        observation: (
            ReactLoopObservation
        ),
    ): void

    nextPhase(
        phase: (
            ReactLoopPhase
        ),
    ): void
}


export interface ReactLoopResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    status: ReactLoopStatus

    totalIterations: number

    phases: ReactLoopPhase[]

    actions: (
        ReactLoopAction[]
    )

    observations: (
        ReactLoopObservation[]
    )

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


export interface ReactLoopMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    degradedExecutions: number

    totalActions: number

    totalObservations: number

    averageIterations: number

    averageLatencyMs: number
}


export class ReactLoopEngine
    implements SnapshotSerializable {

    public readonly engineId: string

    public readonly reasoningEngine: (
        ChainOfThoughtEngine
    )

    public readonly maxIterations: number

    public readonly createdAt: string

    public status: (
        ReactLoopStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public degradedExecutions: number

    public totalActions: number

    public totalObservations: number

    public averageIterations: number

    public averageLatencyMs: number

    public constructor(
        maxIterations?: number,
    ) {

        this.engineId = (
            crypto.randomUUID()
        )

        this.reasoningEngine = (
            createChainOfThoughtEngine()
        )

        this.maxIterations = (
            maxIterations
            ?? 10
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            ReactLoopStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.degradedExecutions = 0

        this.totalActions = 0

        this.totalObservations = 0

        this.averageIterations = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            ReactLoopStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            ReactLoopStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            ReactLoopStatus
            .FAILED
        )
    }

    public async execute(
        executionId: string,
        executor: (
            context: (
                ReactLoopExecutionContext
            ),
        ) => Promise<boolean>,
        metadata?: Record<
            string,
            string
        >,
    ): Promise<
        ReactLoopResult
    > {

        const startedAt = (
            performance.now()
        )

        this.status = (
            ReactLoopStatus
            .RUNNING
        )

        const phases: (
            ReactLoopPhase[]
        ) = []

        const actions: (
            ReactLoopAction[]
        ) = []

        const observations: (
            ReactLoopObservation[]
        ) = []

        const reasoningSteps: (
            ReasoningStep[]
        ) = []

        let totalIterations = 0

        const context: (
            ReactLoopExecutionContext
        ) = {

            addReasoningStep: (
                title,
                content,
                confidenceLevel,
                stepMetadata,
            ) => {

                const step = {
                    stepId: (
                        crypto.randomUUID()
                    ),

                    stepType: (
                        ReasoningStepType
                        .REFLECTION
                    ),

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

            registerAction: (
                action,
            ) => {

                actions.push(
                    action,
                )

                this.totalActions += 1
            },

            registerObservation: (
                observation,
            ) => {

                observations.push(
                    observation,
                )

                this.totalObservations += 1
            },

            nextPhase: (
                phase,
            ) => {

                phases.push(
                    phase,
                )

                totalIterations += 1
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
                    ReactLoopStatus
                    .COMPLETED
                )
            }

            else {

                this.failedExecutions += 1

                this.status = (
                    ReactLoopStatus
                    .FAILED
                )
            }

            this.averageIterations = (
                (
                    this
                    .averageIterations
                    + totalIterations
                )
                / 2
            )

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            return {
                executionId,

                successful,

                status: successful
                    ? (
                        ReactLoopStatus
                        .COMPLETED
                    )
                    : (
                        ReactLoopStatus
                        .FAILED
                    ),

                totalIterations,

                phases,

                actions,

                observations,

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
                        executionId,

                        successful,

                        status: successful
                            ? (
                                ReactLoopStatus
                                .COMPLETED
                            )
                            : (
                                ReactLoopStatus
                                .FAILED
                            ),

                        totalIterations,

                        totalActions: (
                            actions.length
                        ),

                        totalObservations: (
                            observations
                            .length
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
                        executionId,

                        successful,

                        status: successful
                            ? (
                                ReactLoopStatus
                                .COMPLETED
                            )
                            : (
                                ReactLoopStatus
                                .FAILED
                            ),

                        totalIterations,

                        phases,

                        actions,

                        observations,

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

            return {
                executionId,

                successful: false,

                status: (
                    ReactLoopStatus
                    .FAILED
                ),

                totalIterations,

                phases,

                actions,

                observations: [
                    ...observations,

                    createReactObservation(
                        ReactLoopPhase
                        .REFLECT,
                        "Execution Failure",
                        (
                            error instanceof Error
                                ? error.message
                                : "Unknown ReAct loop failure"
                        ),
                        false,
                    ),
                ],

                reasoningSteps,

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
                        executionId,

                        successful: false,

                        status: (
                            ReactLoopStatus
                            .FAILED
                        ),

                        totalIterations,

                        totalActions: (
                            actions.length
                        ),

                        totalObservations: (
                            observations
                            .length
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
                        executionId,

                        successful: false,

                        status: (
                            ReactLoopStatus
                            .FAILED
                        ),

                        totalIterations,

                        phases,

                        actions,

                        observations: [
                            ...observations,

                            createReactObservation(
                                ReactLoopPhase
                                .REFLECT,
                                "Execution Failure",
                                (
                                    error instanceof Error
                                        ? error.message
                                        : "Unknown ReAct loop failure"
                                ),
                                false,
                            ),
                        ],

                        reasoningSteps,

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
    ): ReactLoopMetrics {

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

            totalActions: (
                this.totalActions
            ),

            totalObservations: (
                this
                .totalObservations
            ),

            averageIterations: (
                this
                .averageIterations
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

                    totalActions: (
                        this
                        .totalActions
                    ),

                    totalObservations: (
                        this
                        .totalObservations
                    ),

                    averageIterations: (
                        this
                        .averageIterations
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

                    totalActions: (
                        this
                        .totalActions
                    ),

                    totalObservations: (
                        this
                        .totalObservations
                    ),

                    averageIterations: (
                        this
                        .averageIterations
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

            maxIterations: (
                this.maxIterations
            ),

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

            totalActions: (
                this.totalActions
            ),

            totalObservations: (
                this
                .totalObservations
            ),

            averageIterations: (
                this
                .averageIterations
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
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


export function createReactAction(
    actionType: (
        ReactActionType
    ),
    actionName: string,
    payload: JsonObject,
    metadata?: Record<
        string,
        string
    >,
): ReactLoopAction {

    return {
        actionId: (
            crypto.randomUUID()
        ),

        actionType,

        actionName,

        payload,

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createReactObservation(
    phase: ReactLoopPhase,
    summary: string,
    details: string,
    successful: boolean,
    metadata?: Record<
        string,
        string
    >,
): ReactLoopObservation {

    return {
        observationId: (
            crypto.randomUUID()
        ),

        phase,

        summary,

        details,

        successful,

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createReactLoopEngine(
    maxIterations?: number,
): ReactLoopEngine {

    const engine = (
        new ReactLoopEngine(
            maxIterations,
        )
    )

    engine.activate()

    return engine
}