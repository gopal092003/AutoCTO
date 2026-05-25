import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum ReasoningStatus {

    PENDING = "pending",

    ACTIVE = "active",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum ReasoningStepType {

    OBSERVATION = "observation",

    HYPOTHESIS = "hypothesis",

    VALIDATION = "validation",

    DECISION = "decision",

    TOOL_INVOCATION = (
        "tool_invocation"
    ),

    REFLECTION = "reflection",
}


export enum ConfidenceLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface ReasoningStep {

    stepId: string

    stepType: (
        ReasoningStepType
    )

    title: string

    content: string

    confidenceLevel: (
        ConfidenceLevel
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReasoningTrace
    extends SnapshotSerializable {

    traceId: string

    executionId: string

    successful: boolean

    status: ReasoningStatus

    steps: ReasoningStep[]

    totalSteps: number

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReasoningMetrics
    extends SnapshotSerializable {

    totalTraces: number

    successfulTraces: number

    failedTraces: number

    totalSteps: number

    averageStepsPerTrace: number

    averageLatencyMs: number
}


export class ChainOfThoughtEngine
    implements SnapshotSerializable {

    public readonly engineId: string

    public readonly createdAt: string

    public status: (
        ReasoningStatus
    )

    public totalTraces: number

    public successfulTraces: number

    public failedTraces: number

    public totalSteps: number

    public averageStepsPerTrace: number

    public averageLatencyMs: number

    public readonly traces: (
        ReasoningTrace[]
    )

    public constructor() {

        this.engineId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            ReasoningStatus
            .PENDING
        )

        this.totalTraces = 0

        this.successfulTraces = 0

        this.failedTraces = 0

        this.totalSteps = 0

        this.averageStepsPerTrace = 0

        this.averageLatencyMs = 0

        this.traces = []
    }

    public activate(): void {

        this.status = (
            ReasoningStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            ReasoningStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            ReasoningStatus
            .FAILED
        )
    }

    public async executeTrace(
        executionId: string,
        executor: (
            context: (
                ReasoningExecutionContext
            ),
        ) => Promise<boolean>,
        metadata?: Record<
            string,
            string
        >,
    ): Promise<
        ReasoningTrace
    > {

        const startedAt = (
            performance.now()
        )

        const steps: (
            ReasoningStep[]
        ) = []

        const context: (
            ReasoningExecutionContext
        ) = {

            addStep: (
                stepType,
                title,
                content,
                confidenceLevel,
                stepMetadata,
            ) => {

                const step = (
                    createReasoningStep(
                        stepType,
                        title,
                        content,
                        confidenceLevel,
                        stepMetadata,
                    )
                )

                steps.push(
                    step,
                )

                this.totalSteps += 1

                return step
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

            this.totalTraces += 1

            if (successful) {

                this.successfulTraces += 1
            }

            else {

                this.failedTraces += 1
            }

            this.averageStepsPerTrace = (
                (
                    this
                    .averageStepsPerTrace
                    + steps.length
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

            const trace: (
                ReasoningTrace
            ) = {

                traceId: (
                    crypto.randomUUID()
                ),

                executionId,

                successful,

                status: successful
                    ? (
                        ReasoningStatus
                        .COMPLETED
                    )
                    : (
                        ReasoningStatus
                        .FAILED
                    ),

                steps,

                totalSteps: (
                    steps.length
                ),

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
                        traceId: (
                            trace
                            .traceId
                        ),

                        executionId,

                        successful,

                        status: (
                            successful
                                ? (
                                    ReasoningStatus
                                    .COMPLETED
                                )
                                : (
                                    ReasoningStatus
                                    .FAILED
                                )
                        ),

                        totalSteps: (
                            steps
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
                        traceId: (
                            trace
                            .traceId
                        ),

                        executionId,

                        successful,

                        status: (
                            successful
                                ? (
                                    ReasoningStatus
                                    .COMPLETED
                                )
                                : (
                                    ReasoningStatus
                                    .FAILED
                                )
                        ),

                        steps,

                        totalSteps: (
                            steps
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
            }

            this.traces.push(
                trace,
            )

            return trace

        } catch (error) {

            this.failedTraces += 1

            this.fail()

            const trace: (
                ReasoningTrace
            ) = {

                traceId: (
                    crypto.randomUUID()
                ),

                executionId,

                successful: false,

                status: (
                    ReasoningStatus
                    .FAILED
                ),

                steps: [
                    ...steps,

                    createReasoningStep(
                        ReasoningStepType
                        .REFLECTION,
                        "Execution Failure",
                        (
                            error instanceof Error
                                ? error.message
                                : "Unknown reasoning failure"
                        ),
                        ConfidenceLevel
                        .LOW,
                    ),
                ],

                totalSteps: (
                    steps.length + 1
                ),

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
                            ReasoningStatus
                            .FAILED
                        ),

                        totalSteps: (
                            steps.length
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
                            ReasoningStatus
                            .FAILED
                        ),

                        steps: [
                            ...steps,

                            createReasoningStep(
                                ReasoningStepType
                                .REFLECTION,
                                "Execution Failure",
                                (
                                    error instanceof Error
                                        ? error.message
                                        : "Unknown reasoning failure"
                                ),
                                ConfidenceLevel
                                .LOW,
                            ),
                        ],

                        totalSteps: (
                            steps.length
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
            }

            this.traces.push(
                trace,
            )

            return trace
        }
    }

    public metrics(
    ): ReasoningMetrics {

        return {
            totalTraces: (
                this.totalTraces
            ),

            successfulTraces: (
                this
                .successfulTraces
            ),

            failedTraces: (
                this
                .failedTraces
            ),

            totalSteps: (
                this.totalSteps
            ),

            averageStepsPerTrace: (
                this
                .averageStepsPerTrace
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalTraces: (
                        this
                        .totalTraces
                    ),

                    successfulTraces: (
                        this
                        .successfulTraces
                    ),

                    failedTraces: (
                        this
                        .failedTraces
                    ),

                    totalSteps: (
                        this
                        .totalSteps
                    ),

                    averageStepsPerTrace: (
                        this
                        .averageStepsPerTrace
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalTraces: (
                        this
                        .totalTraces
                    ),

                    successfulTraces: (
                        this
                        .successfulTraces
                    ),

                    failedTraces: (
                        this
                        .failedTraces
                    ),

                    totalSteps: (
                        this
                        .totalSteps
                    ),

                    averageStepsPerTrace: (
                        this
                        .averageStepsPerTrace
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

            totalTraces: (
                this.totalTraces
            ),

            successfulTraces: (
                this
                .successfulTraces
            ),

            failedTraces: (
                this
                .failedTraces
            ),

            totalSteps: (
                this.totalSteps
            ),

            averageStepsPerTrace: (
                this
                .averageStepsPerTrace
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            traces: (
                this.traces.map(
                    (
                        trace,
                    ) => {

                        return (
                            trace.snapshot()
                        )
                    },
                )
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


export interface ReasoningExecutionContext {

    addStep(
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
}


export function createReasoningStep(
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
): ReasoningStep {

    return {
        stepId: (
            crypto.randomUUID()
        ),

        stepType,

        title,

        content,

        confidenceLevel,

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createChainOfThoughtEngine(
): ChainOfThoughtEngine {

    const engine = (
        new ChainOfThoughtEngine()
    )

    engine.activate()

    return engine
}