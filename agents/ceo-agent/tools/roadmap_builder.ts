import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    CEOObjective,
    CEOObjectivePriority,
} from "../types.js"


export enum RoadmapStatus {

    PENDING = "pending",

    ACTIVE = "active",

    GENERATED = "generated",

    DEGRADED = "degraded",

    FAILED = "failed",
}


export enum RoadmapPhaseType {

    FOUNDATION = "foundation",

    INFRASTRUCTURE = (
        "infrastructure"
    ),

    PLATFORM = "platform",

    APPLICATION = (
        "application"
    ),

    OPTIMIZATION = (
        "optimization"
    ),

    GOVERNANCE = (
        "governance"
    ),

    SCALE = "scale",
}


export enum RoadmapMilestoneStatus {

    PLANNED = "planned",

    IN_PROGRESS = (
        "in_progress"
    ),

    BLOCKED = "blocked",

    COMPLETED = "completed",

    FAILED = "failed",
}


export interface RoadmapDependency {

    dependencyId: string

    dependsOnMilestoneId: string

    dependencyType: string

    rationale: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface RoadmapMilestone
    extends SnapshotSerializable {

    milestoneId: string

    title: string

    description: string

    phaseType: (
        RoadmapPhaseType
    )

    status: (
        RoadmapMilestoneStatus
    )

    priority: (
        CEOObjectivePriority
    )

    estimatedDurationDays: number

    dependencies: (
        RoadmapDependency[]
    )

    assignedCapabilities: string[]

    successCriteria: string[]

    risks: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string

    targetDate?: string
}


export interface RoadmapPhase
    extends SnapshotSerializable {

    phaseId: string

    phaseType: (
        RoadmapPhaseType
    )

    title: string

    description: string

    milestones: (
        RoadmapMilestone[]
    )

    estimatedDurationDays: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface StrategicRoadmap
    extends SnapshotSerializable {

    roadmapId: string

    roadmapName: string

    roadmapDescription: string

    phases: (
        RoadmapPhase[]
    )

    objectives: (
        CEOObjective[]
    )

    totalMilestones: number

    estimatedDurationDays: number

    risks: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface RoadmapGenerationResult
    extends SnapshotSerializable {

    generationId: string

    successful: boolean

    roadmap?: (
        StrategicRoadmap
    )

    totalObjectives: number

    totalMilestones: number

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface RoadmapBuilderMetrics
    extends SnapshotSerializable {

    totalRoadmapsGenerated: number

    totalMilestonesGenerated: number

    averageRoadmapDurationDays: number

    averageLatencyMs: number
}


export class RoadmapBuilder
    implements SnapshotSerializable {

    public readonly builderId: string

    public readonly createdAt: string

    public status: (
        RoadmapStatus
    )

    public totalRoadmapsGenerated: number

    public totalMilestonesGenerated: number

    public averageRoadmapDurationDays: number

    public averageLatencyMs: number

    public constructor() {

        this.builderId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            RoadmapStatus
            .PENDING
        )

        this.totalRoadmapsGenerated = 0

        this.totalMilestonesGenerated = 0

        this.averageRoadmapDurationDays = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            RoadmapStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            RoadmapStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            RoadmapStatus
            .FAILED
        )
    }

    public async buildRoadmap(
        roadmapName: string,
        roadmapDescription: string,
        objectives: CEOObjective[],
    ): Promise<
        RoadmapGenerationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const groupedObjectives = (
                this
                .groupObjectivesByPhase(
                    objectives,
                )
            )

            const phases = (
                Array.from(
                    groupedObjectives
                    .entries(),
                )
                .map(
                    (
                        [
                            phaseType,
                            phaseObjectives,
                        ],
                    ) => {

                        return (
                            this
                            .buildPhase(
                                phaseType,
                                phaseObjectives,
                            )
                        )
                    },
                )
            )

            const totalMilestones = (
                phases.reduce(
                    (
                        accumulator,
                        phase,
                    ) => {

                        return (
                            accumulator
                            + phase
                                .milestones
                                .length
                        )
                    },
                    0,
                )
            )

            const estimatedDurationDays = (
                phases.reduce(
                    (
                        accumulator,
                        phase,
                    ) => {

                        return (
                            accumulator
                            + phase
                                .estimatedDurationDays
                        )
                    },
                    0,
                )
            )

            const roadmapRisks = (
                this
                .aggregateRisks(
                    phases,
                )
            )

            const roadmap: (
                StrategicRoadmap
            ) = {

                roadmapId: (
                    crypto.randomUUID()
                ),

                roadmapName,

                roadmapDescription,

                phases,

                objectives,

                totalMilestones,

                estimatedDurationDays,

                risks: roadmapRisks,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        roadmapId: (
                            roadmap
                            .roadmapId
                        ),

                        roadmapName,

                        phaseCount: (
                            phases
                            .length
                        ),

                        totalMilestones,

                        estimatedDurationDays,

                        riskCount: (
                            roadmapRisks
                            .length
                        ),

                        createdAt: (
                            roadmap
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        roadmapId: (
                            roadmap
                            .roadmapId
                        ),

                        roadmapName,

                        roadmapDescription,

                        phases: (
                            phases.map(
                                (
                                    phase,
                                ) => {

                                    return (
                                        phase
                                        .serialize()
                                    )
                                },
                            )
                        ),

                        objectives,

                        totalMilestones,

                        estimatedDurationDays,

                        risks: (
                            roadmapRisks
                        ),

                        metadata: {},

                        createdAt: (
                            roadmap
                            .createdAt
                        ),
                    }
                },
            }

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalRoadmapsGenerated += 1

            this.totalMilestonesGenerated += (
                totalMilestones
            )

            this.averageRoadmapDurationDays = (
                (
                    this
                    .averageRoadmapDurationDays
                    + estimatedDurationDays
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
                RoadmapStatus
                .GENERATED
            )

            return {
                generationId: (
                    crypto.randomUUID()
                ),

                successful: true,

                roadmap,

                totalObjectives: (
                    objectives.length
                ),

                totalMilestones,

                latencyMs,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        generationId: (
                            result
                            .generationId
                        ),

                        successful: true,

                        roadmapId: (
                            roadmap
                            .roadmapId
                        ),

                        totalObjectives: (
                            objectives
                            .length
                        ),

                        totalMilestones,

                        latencyMs,

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        generationId: (
                            result
                            .generationId
                        ),

                        successful: true,

                        roadmap: (
                            roadmap
                            .serialize()
                        ),

                        totalObjectives: (
                            objectives
                            .length
                        ),

                        totalMilestones,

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
                RoadmapGenerationResult
            ) = (
                {} as RoadmapGenerationResult
            )

        } catch (error) {

            this.fail()

            return {
                generationId: (
                    crypto.randomUUID()
                ),

                successful: false,

                totalObjectives: (
                    objectives.length
                ),

                totalMilestones: 0,

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                metadata: {
                    error:
                        error instanceof Error
                            ? error.message
                            : "Unknown roadmap generation failure",
                },

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        successful: false,

                        totalObjectives: (
                            objectives
                            .length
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

                        totalObjectives: (
                            objectives
                            .length
                        ),

                        totalMilestones: 0,

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        metadata: {
                            error:
                                error instanceof Error
                                    ? error.message
                                    : "Unknown roadmap generation failure",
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
    ): RoadmapBuilderMetrics {

        return {
            totalRoadmapsGenerated: (
                this
                .totalRoadmapsGenerated
            ),

            totalMilestonesGenerated: (
                this
                .totalMilestonesGenerated
            ),

            averageRoadmapDurationDays: (
                this
                .averageRoadmapDurationDays
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalRoadmapsGenerated: (
                        this
                        .totalRoadmapsGenerated
                    ),

                    totalMilestonesGenerated: (
                        this
                        .totalMilestonesGenerated
                    ),

                    averageRoadmapDurationDays: (
                        this
                        .averageRoadmapDurationDays
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalRoadmapsGenerated: (
                        this
                        .totalRoadmapsGenerated
                    ),

                    totalMilestonesGenerated: (
                        this
                        .totalMilestonesGenerated
                    ),

                    averageRoadmapDurationDays: (
                        this
                        .averageRoadmapDurationDays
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
            builderId: (
                this.builderId
            ),

            status: this.status,

            totalRoadmapsGenerated: (
                this
                .totalRoadmapsGenerated
            ),

            totalMilestonesGenerated: (
                this
                .totalMilestonesGenerated
            ),

            averageRoadmapDurationDays: (
                this
                .averageRoadmapDurationDays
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

    private groupObjectivesByPhase(
        objectives: CEOObjective[],
    ): Map<
        RoadmapPhaseType,
        CEOObjective[]
    > {

        const grouped = (
            new Map<
                RoadmapPhaseType,
                CEOObjective[]
            >()
        )

        for (
            const objective
            of objectives
        ) {

            const phaseType = (
                this
                .determinePhaseType(
                    objective,
                )
            )

            const phaseObjectives = (
                grouped.get(
                    phaseType,
                )
                ?? []
            )

            phaseObjectives.push(
                objective,
            )

            grouped.set(
                phaseType,
                phaseObjectives,
            )
        }

        return grouped
    }

    private determinePhaseType(
        objective: CEOObjective,
    ): RoadmapPhaseType {

        const description = (
            `${objective.title} ${objective.description}`
            .toLowerCase()
        )

        if (
            description.includes(
                "infra",
            )
            || description.includes(
                "kubernetes",
            )
            || description.includes(
                "deployment",
            )
        ) {

            return (
                RoadmapPhaseType
                .INFRASTRUCTURE
            )
        }

        if (
            description.includes(
                "governance",
            )
            || description.includes(
                "policy",
            )
            || description.includes(
                "compliance",
            )
        ) {

            return (
                RoadmapPhaseType
                .GOVERNANCE
            )
        }

        if (
            description.includes(
                "optimize",
            )
            || description.includes(
                "performance",
            )
            || description.includes(
                "latency",
            )
        ) {

            return (
                RoadmapPhaseType
                .OPTIMIZATION
            )
        }

        if (
            description.includes(
                "platform",
            )
            || description.includes(
                "sdk",
            )
            || description.includes(
                "framework",
            )
        ) {

            return (
                RoadmapPhaseType
                .PLATFORM
            )
        }

        return (
            RoadmapPhaseType
            .APPLICATION
        )
    }

    private buildPhase(
        phaseType: (
            RoadmapPhaseType
        ),
        objectives: CEOObjective[],
    ): RoadmapPhase {

        const milestones = (
            objectives.map(
                (
                    objective,
                    index,
                ) => {

                    return (
                        this
                        .buildMilestone(
                            phaseType,
                            objective,
                            index,
                        )
                    )
                },
            )
        )

        const estimatedDurationDays = (
            milestones.reduce(
                (
                    accumulator,
                    milestone,
                ) => {

                    return (
                        accumulator
                        + milestone
                            .estimatedDurationDays
                    )
                },
                0,
            )
        )

        const phase: (
            RoadmapPhase
        ) = {

            phaseId: (
                crypto.randomUUID()
            ),

            phaseType,

            title: (
                this
                .buildPhaseTitle(
                    phaseType,
                )
            ),

            description: (
                this
                .buildPhaseDescription(
                    phaseType,
                )
            ),

            milestones,

            estimatedDurationDays,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    phaseId: (
                        phase
                        .phaseId
                    ),

                    phaseType,

                    milestoneCount: (
                        milestones
                        .length
                    ),

                    estimatedDurationDays,

                    createdAt: (
                        phase
                        .createdAt
                    ),
                }
            },

            serialize: () => {

                return {
                    phaseId: (
                        phase
                        .phaseId
                    ),

                    phaseType,

                    title: (
                        phase.title
                    ),

                    description: (
                        phase
                        .description
                    ),

                    milestones: (
                        milestones.map(
                            (
                                milestone,
                            ) => {

                                return (
                                    milestone
                                    .serialize()
                                )
                            },
                        )
                    ),

                    estimatedDurationDays,

                    metadata: {},

                    createdAt: (
                        phase
                        .createdAt
                    ),
                }
            },
        }

        return phase
    }

    private buildMilestone(
        phaseType: (
            RoadmapPhaseType
        ),
        objective: CEOObjective,
        index: number,
    ): RoadmapMilestone {

        const dependencies = (
            index === 0
                ? []
                : [
                    {
                        dependencyId: (
                            crypto.randomUUID()
                        ),

                        dependsOnMilestoneId: (
                            `milestone-${index}`
                        ),

                        dependencyType: (
                            "blocking"
                        ),

                        rationale: (
                            "Sequential roadmap dependency"
                        ),

                        metadata: {},

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    },
                ]
        )

        const milestone: (
            RoadmapMilestone
        ) = {

            milestoneId: (
                crypto.randomUUID()
            ),

            title: (
                objective.title
            ),

            description: (
                objective.description
            ),

            phaseType,

            status: (
                RoadmapMilestoneStatus
                .PLANNED
            ),

            priority: (
                objective.priority
            ),

            estimatedDurationDays: (
                this
                .estimateMilestoneDuration(
                    objective,
                )
            ),

            dependencies,

            assignedCapabilities: (
                objective
                .requestedCapabilities
            ),

            successCriteria: (
                this
                .buildSuccessCriteria(
                    objective,
                )
            ),

            risks: (
                this
                .buildMilestoneRisks(
                    objective,
                )
            ),

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),

            targetDate: (
                objective
                .dueAt
            ),

            snapshot: () => {

                return {
                    milestoneId: (
                        milestone
                        .milestoneId
                    ),

                    title: (
                        objective
                        .title
                    ),

                    phaseType,

                    priority: (
                        objective
                        .priority
                    ),

                    estimatedDurationDays: (
                        milestone
                        .estimatedDurationDays
                    ),

                    dependencyCount: (
                        dependencies
                        .length
                    ),

                    createdAt: (
                        milestone
                        .createdAt
                    ),
                }
            },

            serialize: () => {

                return {
                    milestoneId: (
                        milestone
                        .milestoneId
                    ),

                    title: (
                        objective
                        .title
                    ),

                    description: (
                        objective
                        .description
                    ),

                    phaseType,

                    status: (
                        RoadmapMilestoneStatus
                        .PLANNED
                    ),

                    priority: (
                        objective
                        .priority
                    ),

                    estimatedDurationDays: (
                        milestone
                        .estimatedDurationDays
                    ),

                    dependencies,

                    assignedCapabilities: (
                        objective
                        .requestedCapabilities
                    ),

                    successCriteria: (
                        milestone
                        .successCriteria
                    ),

                    risks: (
                        milestone
                        .risks
                    ),

                    metadata: {},

                    createdAt: (
                        milestone
                        .createdAt
                    ),

                    targetDate: (
                        objective
                        .dueAt
                    ),
                }
            },
        }

        return milestone
    }

    private estimateMilestoneDuration(
        objective: CEOObjective,
    ): number {

        const capabilityCount = (
            objective
            .requestedCapabilities
            .length
        )

        const constraintCount = (
            objective
            .constraints
            .length
        )

        let baseDuration = 7

        baseDuration += (
            capabilityCount * 2
        )

        baseDuration += (
            constraintCount
        )

        switch (
            objective.priority
        ) {

            case (
                CEOObjectivePriority
                .CRITICAL
            ):

                return (
                    Math.max(
                        3,
                        baseDuration
                        - 4,
                    )
                )

            case (
                CEOObjectivePriority
                .HIGH
            ):

                return (
                    Math.max(
                        5,
                        baseDuration
                        - 2,
                    )
                )

            default:

                return baseDuration
        }
    }

    private buildSuccessCriteria(
        objective: CEOObjective,
    ): string[] {

        return [
            (
                `Objective "${objective.title}" completed successfully`
            ),

            (
                "All requested capabilities validated"
            ),

            (
                "No critical policy violations detected"
            ),

            (
                "Execution audit trail recorded"
            ),
        ]
    }

    private buildMilestoneRisks(
        objective: CEOObjective,
    ): string[] {

        const risks: string[] = []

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
                    "Production execution risk",
                )
            }

            if (
                constraint
                .toLowerCase()
                .includes(
                    "migration",
                )
            ) {

                risks.push(
                    "Migration rollback complexity",
                )
            }
        }

        if (
            objective
            .requestedCapabilities
            .length > 4
        ) {

            risks.push(
                "High coordination complexity",
            )
        }

        return risks
    }

    private aggregateRisks(
        phases: RoadmapPhase[],
    ): string[] {

        return Array.from(
            new Set(
                phases.flatMap(
                    (
                        phase,
                    ) => {

                        return (
                            phase
                            .milestones
                            .flatMap(
                                (
                                    milestone,
                                ) => {

                                    return (
                                        milestone
                                        .risks
                                    )
                                },
                            )
                        )
                    },
                ),
            ),
        )
    }

    private buildPhaseTitle(
        phaseType: (
            RoadmapPhaseType
        ),
    ): string {

        switch (
            phaseType
        ) {

            case (
                RoadmapPhaseType
                .FOUNDATION
            ):

                return (
                    "Foundation Phase"
                )

            case (
                RoadmapPhaseType
                .INFRASTRUCTURE
            ):

                return (
                    "Infrastructure Phase"
                )

            case (
                RoadmapPhaseType
                .PLATFORM
            ):

                return (
                    "Platform Phase"
                )

            case (
                RoadmapPhaseType
                .OPTIMIZATION
            ):

                return (
                    "Optimization Phase"
                )

            case (
                RoadmapPhaseType
                .GOVERNANCE
            ):

                return (
                    "Governance Phase"
                )

            case (
                RoadmapPhaseType
                .SCALE
            ):

                return (
                    "Scale Phase"
                )

            default:

                return (
                    "Application Phase"
                )
        }
    }

    private buildPhaseDescription(
        phaseType: (
            RoadmapPhaseType
        ),
    ): string {

        switch (
            phaseType
        ) {

            case (
                RoadmapPhaseType
                .FOUNDATION
            ):

                return (
                    "Establish core operational and architectural foundations"
                )

            case (
                RoadmapPhaseType
                .INFRASTRUCTURE
            ):

                return (
                    "Deploy and stabilize infrastructure capabilities"
                )

            case (
                RoadmapPhaseType
                .PLATFORM
            ):

                return (
                    "Develop shared platform and orchestration services"
                )

            case (
                RoadmapPhaseType
                .OPTIMIZATION
            ):

                return (
                    "Optimize operational efficiency and scalability"
                )

            case (
                RoadmapPhaseType
                .GOVERNANCE
            ):

                return (
                    "Strengthen governance, compliance, and policy enforcement"
                )

            case (
                RoadmapPhaseType
                .SCALE
            ):

                return (
                    "Expand scalability and enterprise readiness"
                )

            default:

                return (
                    "Deliver application and business-facing functionality"
                )
        }
    }
}


export function createRoadmapBuilder(
): RoadmapBuilder {

    const builder = (
        new RoadmapBuilder()
    )

    builder.activate()

    return builder
}