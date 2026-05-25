import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    CEOObjective,
    CEOObjectivePriority,
} from "../types.js"


export enum MilestoneDecompositionStatus {

    PENDING = "pending",

    ACTIVE = "active",

    COMPLETED = "completed",

    DEGRADED = "degraded",

    FAILED = "failed",
}


export enum DecompositionComplexity {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export enum MilestoneTaskType {

    ANALYSIS = "analysis",

    DESIGN = "design",

    IMPLEMENTATION = (
        "implementation"
    ),

    VALIDATION = "validation",

    DEPLOYMENT = "deployment",

    GOVERNANCE = "governance",

    OBSERVABILITY = (
        "observability"
    ),

    ROLLBACK = "rollback",
}


export enum MilestoneTaskStatus {

    PLANNED = "planned",

    READY = "ready",

    BLOCKED = "blocked",

    IN_PROGRESS = (
        "in_progress"
    ),

    COMPLETED = "completed",

    FAILED = "failed",
}


export interface MilestoneTaskDependency {

    dependencyId: string

    taskId: string

    dependsOnTaskId: string

    dependencyType: string

    rationale: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface MilestoneTask
    extends SnapshotSerializable {

    taskId: string

    title: string

    description: string

    taskType: (
        MilestoneTaskType
    )

    status: (
        MilestoneTaskStatus
    )

    complexity: (
        DecompositionComplexity
    )

    priority: (
        CEOObjectivePriority
    )

    estimatedDurationHours: number

    dependencies: (
        MilestoneTaskDependency[]
    )

    requiredCapabilities: string[]

    validationCriteria: string[]

    rollbackActions: string[]

    risks: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface MilestoneBreakdown
    extends SnapshotSerializable {

    breakdownId: string

    objectiveId: string

    totalTasks: number

    complexity: (
        DecompositionComplexity
    )

    tasks: (
        MilestoneTask[]
    )

    executionOrder: string[]

    estimatedDurationHours: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface MilestoneDecompositionResult
    extends SnapshotSerializable {

    decompositionId: string

    successful: boolean

    breakdown?: (
        MilestoneBreakdown
    )

    totalTasks: number

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface MilestoneDecomposerMetrics
    extends SnapshotSerializable {

    totalDecompositions: number

    totalTasksGenerated: number

    averageTasksPerObjective: number

    averageLatencyMs: number
}


export class MilestoneDecomposer
    implements SnapshotSerializable {

    public readonly decomposerId: string

    public readonly createdAt: string

    public status: (
        MilestoneDecompositionStatus
    )

    public totalDecompositions: number

    public totalTasksGenerated: number

    public averageTasksPerObjective: number

    public averageLatencyMs: number

    public constructor() {

        this.decomposerId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            MilestoneDecompositionStatus
            .PENDING
        )

        this.totalDecompositions = 0

        this.totalTasksGenerated = 0

        this.averageTasksPerObjective = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            MilestoneDecompositionStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            MilestoneDecompositionStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            MilestoneDecompositionStatus
            .FAILED
        )
    }

    public async decomposeObjective(
        objective: CEOObjective,
    ): Promise<
        MilestoneDecompositionResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const tasks = (
                this
                .generateTasks(
                    objective,
                )
            )

            const executionOrder = (
                this
                .buildExecutionOrder(
                    tasks,
                )
            )

            const estimatedDurationHours = (
                tasks.reduce(
                    (
                        accumulator,
                        task,
                    ) => {

                        return (
                            accumulator
                            + task
                                .estimatedDurationHours
                        )
                    },
                    0,
                )
            )

            const complexity = (
                this
                .determineComplexity(
                    objective,
                    tasks,
                )
            )

            const breakdown: (
                MilestoneBreakdown
            ) = {

                breakdownId: (
                    crypto.randomUUID()
                ),

                objectiveId: (
                    objective
                    .objectiveId
                ),

                totalTasks: (
                    tasks.length
                ),

                complexity,

                tasks,

                executionOrder,

                estimatedDurationHours,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        breakdownId: (
                            breakdown
                            .breakdownId
                        ),

                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        totalTasks: (
                            tasks.length
                        ),

                        complexity,

                        estimatedDurationHours,

                        createdAt: (
                            breakdown
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        breakdownId: (
                            breakdown
                            .breakdownId
                        ),

                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        totalTasks: (
                            tasks.length
                        ),

                        complexity,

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

                        executionOrder,

                        estimatedDurationHours,

                        metadata: {},

                        createdAt: (
                            breakdown
                            .createdAt
                        ),
                    }
                },
            }

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalDecompositions += 1

            this.totalTasksGenerated += (
                tasks.length
            )

            this.averageTasksPerObjective = (
                (
                    this
                    .averageTasksPerObjective
                    + tasks.length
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

            this.status = (
                MilestoneDecompositionStatus
                .COMPLETED
            )

            return {
                decompositionId: (
                    crypto.randomUUID()
                ),

                successful: true,

                breakdown,

                totalTasks: (
                    tasks.length
                ),

                latencyMs,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        decompositionId: (
                            result
                            .decompositionId
                        ),

                        successful: true,

                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        totalTasks: (
                            tasks.length
                        ),

                        complexity,

                        latencyMs,

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        decompositionId: (
                            result
                            .decompositionId
                        ),

                        successful: true,

                        breakdown: (
                            breakdown
                            .serialize()
                        ),

                        totalTasks: (
                            tasks.length
                        ),

                        latencyMs,

                        metadata: {},

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            }

            const result: (
                MilestoneDecompositionResult
            ) = (
                {} as MilestoneDecompositionResult
            )

        } catch (error) {

            this.fail()

            return {
                decompositionId: (
                    crypto.randomUUID()
                ),

                successful: false,

                totalTasks: 0,

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                metadata: {
                    error:
                        error instanceof Error
                            ? error.message
                            : "Unknown decomposition failure",
                },

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        successful: false,

                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        successful: false,

                        totalTasks: 0,

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        metadata: {
                            error:
                                error instanceof Error
                                    ? error.message
                                    : "Unknown decomposition failure",
                        },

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
    ): MilestoneDecomposerMetrics {

        return {
            totalDecompositions: (
                this
                .totalDecompositions
            ),

            totalTasksGenerated: (
                this
                .totalTasksGenerated
            ),

            averageTasksPerObjective: (
                this
                .averageTasksPerObjective
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalDecompositions: (
                        this
                        .totalDecompositions
                    ),

                    totalTasksGenerated: (
                        this
                        .totalTasksGenerated
                    ),

                    averageTasksPerObjective: (
                        this
                        .averageTasksPerObjective
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalDecompositions: (
                        this
                        .totalDecompositions
                    ),

                    totalTasksGenerated: (
                        this
                        .totalTasksGenerated
                    ),

                    averageTasksPerObjective: (
                        this
                        .averageTasksPerObjective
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
            decomposerId: (
                this.decomposerId
            ),

            status: this.status,

            totalDecompositions: (
                this
                .totalDecompositions
            ),

            totalTasksGenerated: (
                this
                .totalTasksGenerated
            ),

            averageTasksPerObjective: (
                this
                .averageTasksPerObjective
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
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

    private generateTasks(
        objective: CEOObjective,
    ): MilestoneTask[] {

        const tasks: (
            MilestoneTask[]
        ) = []

        tasks.push(
            this.createTask(
                objective,
                "Objective Analysis",
                (
                    "Analyze objective scope, dependencies, and execution requirements"
                ),
                MilestoneTaskType
                .ANALYSIS,
                [],
            ),
        )

        tasks.push(
            this.createTask(
                objective,
                "Execution Design",
                (
                    "Design execution sequence, delegation flow, and validation checkpoints"
                ),
                MilestoneTaskType
                .DESIGN,
                [
                    tasks[0]
                    .taskId,
                ],
            ),
        )

        tasks.push(
            this.createTask(
                objective,
                "Implementation Execution",
                (
                    "Execute implementation and operational tasks"
                ),
                MilestoneTaskType
                .IMPLEMENTATION,
                [
                    tasks[1]
                    .taskId,
                ],
            ),
        )

        tasks.push(
            this.createTask(
                objective,
                "Validation and Verification",
                (
                    "Validate execution outcomes, guardrails, and policy compliance"
                ),
                MilestoneTaskType
                .VALIDATION,
                [
                    tasks[2]
                    .taskId,
                ],
            ),
        )

        if (
            this.requiresDeployment(
                objective,
            )
        ) {

            tasks.push(
                this.createTask(
                    objective,
                    "Deployment Coordination",
                    (
                        "Coordinate staged deployment and operational rollout"
                    ),
                    MilestoneTaskType
                    .DEPLOYMENT,
                    [
                        tasks[3]
                        .taskId,
                    ],
                ),
            )
        }

        if (
            this.requiresGovernance(
                objective,
            )
        ) {

            tasks.push(
                this.createTask(
                    objective,
                    "Governance Validation",
                    (
                        "Validate governance, auditability, and compliance controls"
                    ),
                    MilestoneTaskType
                    .GOVERNANCE,
                    [
                        tasks[
                            tasks
                            .length
                            - 1
                        ]
                        .taskId,
                    ],
                ),
            )
        }

        tasks.push(
            this.createTask(
                objective,
                "Observability and Monitoring",
                (
                    "Enable monitoring, tracing, and operational observability"
                ),
                MilestoneTaskType
                .OBSERVABILITY,
                [
                    tasks[
                        tasks
                        .length
                        - 1
                    ]
                    .taskId,
                ],
            ),
        )

        if (
            this.requiresRollback(
                objective,
            )
        ) {

            tasks.push(
                this.createTask(
                    objective,
                    "Rollback Readiness",
                    (
                        "Prepare rollback procedures and execution recovery paths"
                    ),
                    MilestoneTaskType
                    .ROLLBACK,
                    [
                        tasks[
                            tasks
                            .length
                            - 1
                        ]
                        .taskId,
                    ],
                ),
            )
        }

        return tasks
    }

    private createTask(
        objective: CEOObjective,
        title: string,
        description: string,
        taskType: (
            MilestoneTaskType
        ),
        dependencyTaskIds: string[],
    ): MilestoneTask {

        const taskId = (
            crypto.randomUUID()
        )

        const dependencies = (
            dependencyTaskIds.map(
                (
                    dependsOnTaskId,
                ) => {

                    return {
                        dependencyId: (
                            crypto.randomUUID()
                        ),

                        taskId,

                        dependsOnTaskId,

                        dependencyType: (
                            "blocking"
                        ),

                        rationale: (
                            "Sequential execution dependency"
                        ),

                        metadata: {},

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            )
        )

        const task: (
            MilestoneTask
        ) = {

            taskId,

            title,

            description,

            taskType,

            status: (
                dependencyTaskIds
                .length === 0
                    ? (
                        MilestoneTaskStatus
                        .READY
                    )
                    : (
                        MilestoneTaskStatus
                        .PLANNED
                    )
            ),

            complexity: (
                this
                .determineTaskComplexity(
                    objective,
                    taskType,
                )
            ),

            priority: (
                objective.priority
            ),

            estimatedDurationHours: (
                this
                .estimateTaskDuration(
                    objective,
                    taskType,
                )
            ),

            dependencies,

            requiredCapabilities: (
                objective
                .requestedCapabilities
            ),

            validationCriteria: (
                this
                .buildValidationCriteria(
                    taskType,
                )
            ),

            rollbackActions: (
                this
                .buildRollbackActions(
                    taskType,
                )
            ),

            risks: (
                this
                .buildTaskRisks(
                    objective,
                    taskType,
                )
            ),

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    taskId,

                    title,

                    taskType,

                    status: (
                        task.status
                    ),

                    complexity: (
                        task
                        .complexity
                    ),

                    estimatedDurationHours: (
                        task
                        .estimatedDurationHours
                    ),

                    dependencyCount: (
                        dependencies
                        .length
                    ),

                    createdAt: (
                        task
                        .createdAt
                    ),
                }
            },

            serialize: () => {

                return {
                    taskId,

                    title,

                    description,

                    taskType,

                    status: (
                        task.status
                    ),

                    complexity: (
                        task
                        .complexity
                    ),

                    priority: (
                        objective
                        .priority
                    ),

                    estimatedDurationHours: (
                        task
                        .estimatedDurationHours
                    ),

                    dependencies,

                    requiredCapabilities: (
                        objective
                        .requestedCapabilities
                    ),

                    validationCriteria: (
                        task
                        .validationCriteria
                    ),

                    rollbackActions: (
                        task
                        .rollbackActions
                    ),

                    risks: (
                        task.risks
                    ),

                    metadata: {},

                    createdAt: (
                        task
                        .createdAt
                    ),
                }
            },
        }

        return task
    }

    private determineComplexity(
        objective: CEOObjective,
        tasks: MilestoneTask[],
    ): DecompositionComplexity {

        const totalCapabilities = (
            objective
            .requestedCapabilities
            .length
        )

        const totalConstraints = (
            objective
            .constraints
            .length
        )

        const totalTasks = (
            tasks.length
        )

        if (
            objective.priority
            === CEOObjectivePriority
            .CRITICAL
            || totalTasks >= 8
            || totalCapabilities >= 6
        ) {

            return (
                DecompositionComplexity
                .CRITICAL
            )
        }

        if (
            totalTasks >= 6
            || totalConstraints >= 5
        ) {

            return (
                DecompositionComplexity
                .HIGH
            )
        }

        if (
            totalTasks >= 4
            || totalCapabilities >= 3
        ) {

            return (
                DecompositionComplexity
                .MEDIUM
            )
        }

        return (
            DecompositionComplexity
            .LOW
        )
    }

    private determineTaskComplexity(
        objective: CEOObjective,
        taskType: (
            MilestoneTaskType
        ),
    ): DecompositionComplexity {

        if (
            objective.priority
            === CEOObjectivePriority
            .CRITICAL
        ) {

            return (
                DecompositionComplexity
                .CRITICAL
            )
        }

        if (
            taskType
            === MilestoneTaskType
            .DEPLOYMENT
            || taskType
                === MilestoneTaskType
                .ROLLBACK
        ) {

            return (
                DecompositionComplexity
                .HIGH
            )
        }

        return (
            DecompositionComplexity
            .MEDIUM
        )
    }

    private estimateTaskDuration(
        objective: CEOObjective,
        taskType: (
            MilestoneTaskType
        ),
    ): number {

        const capabilityFactor = (
            Math.max(
                1,
                objective
                .requestedCapabilities
                .length,
            )
        )

        switch (
            taskType
        ) {

            case (
                MilestoneTaskType
                .ANALYSIS
            ):

                return (
                    2 * capabilityFactor
                )

            case (
                MilestoneTaskType
                .DESIGN
            ):

                return (
                    4 * capabilityFactor
                )

            case (
                MilestoneTaskType
                .IMPLEMENTATION
            ):

                return (
                    8 * capabilityFactor
                )

            case (
                MilestoneTaskType
                .VALIDATION
            ):

                return (
                    3 * capabilityFactor
                )

            case (
                MilestoneTaskType
                .DEPLOYMENT
            ):

                return (
                    5 * capabilityFactor
                )

            case (
                MilestoneTaskType
                .ROLLBACK
            ):

                return (
                    3 * capabilityFactor
                )

            default:

                return (
                    2 * capabilityFactor
                )
        }
    }

    private buildExecutionOrder(
        tasks: MilestoneTask[],
    ): string[] {

        return tasks.map(
            (
                task,
            ) => {

                return (
                    task.taskId
                )
            },
        )
    }

    private buildValidationCriteria(
        taskType: (
            MilestoneTaskType
        ),
    ): string[] {

        switch (
            taskType
        ) {

            case (
                MilestoneTaskType
                .IMPLEMENTATION
            ):

                return [
                    (
                        "Implementation completed successfully"
                    ),

                    (
                        "No policy violations detected"
                    ),

                    (
                        "Execution audit logs captured"
                    ),
                ]

            case (
                MilestoneTaskType
                .DEPLOYMENT
            ):

                return [
                    (
                        "Deployment health checks passing"
                    ),

                    (
                        "Rollback strategy verified"
                    ),

                    (
                        "Observability enabled"
                    ),
                ]

            case (
                MilestoneTaskType
                .VALIDATION
            ):

                return [
                    (
                        "Validation checkpoints completed"
                    ),

                    (
                        "Guardrail evaluation successful"
                    ),
                ]

            default:

                return [
                    (
                        "Task completed successfully"
                    ),
                ]
        }
    }

    private buildRollbackActions(
        taskType: (
            MilestoneTaskType
        ),
    ): string[] {

        switch (
            taskType
        ) {

            case (
                MilestoneTaskType
                .DEPLOYMENT
            ):

                return [
                    (
                        "Rollback deployment artifacts"
                    ),

                    (
                        "Restore previous stable configuration"
                    ),
                ]

            case (
                MilestoneTaskType
                .IMPLEMENTATION
            ):

                return [
                    (
                        "Revert implementation changes"
                    ),

                    (
                        "Restore execution baseline"
                    ),
                ]

            default:

                return [
                    (
                        "Pause downstream execution"
                    ),
                ]
        }
    }

    private buildTaskRisks(
        objective: CEOObjective,
        taskType: (
            MilestoneTaskType
        ),
    ): string[] {

        const risks: string[] = []

        if (
            taskType
            === MilestoneTaskType
            .DEPLOYMENT
        ) {

            risks.push(
                "Deployment instability risk",
            )
        }

        if (
            taskType
            === MilestoneTaskType
            .ROLLBACK
        ) {

            risks.push(
                "Rollback execution complexity",
            )
        }

        for (
            const constraint
            of objective
            .constraints
        ) {

            if (
                constraint
                .toLowerCase()
                .includes(
                    "production",
                )
            ) {

                risks.push(
                    "Production execution exposure",
                )
            }
        }

        return risks
    }

    private requiresDeployment(
        objective: CEOObjective,
    ): boolean {

        const content = (
            `${objective.title} ${objective.description}`
            .toLowerCase()
        )

        return (
            content.includes(
                "deploy",
            )
            || content.includes(
                "release",
            )
            || content.includes(
                "infrastructure",
            )
        )
    }

    private requiresGovernance(
        objective: CEOObjective,
    ): boolean {

        const content = (
            `${objective.title} ${objective.description}`
            .toLowerCase()
        )

        return (
            content.includes(
                "policy",
            )
            || content.includes(
                "compliance",
            )
            || content.includes(
                "governance",
            )
        )
    }

    private requiresRollback(
        objective: CEOObjective,
    ): boolean {

        return (
            objective.constraints
            .some(
                (
                    constraint,
                ) => {

                    const normalized = (
                        constraint
                        .toLowerCase()
                    )

                    return (
                        normalized
                        .includes(
                            "production",
                        )
                        || normalized
                            .includes(
                                "migration",
                            )
                        || normalized
                            .includes(
                                "stateful",
                            )
                    )
                },
            )
        )
    }
}


export function createMilestoneDecomposer(
): MilestoneDecomposer {

    const decomposer = (
        new MilestoneDecomposer()
    )

    decomposer.activate()

    return decomposer
}