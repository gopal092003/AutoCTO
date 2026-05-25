import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    CEOObjective,
    CEOObjectivePriority,
} from "../types.js"


export enum PriorityRankingStatus {

    PENDING = "pending",

    ACTIVE = "active",

    COMPLETED = "completed",

    DEGRADED = "degraded",

    FAILED = "failed",
}


export enum RankingFactorType {

    BUSINESS_IMPACT = (
        "business_impact"
    ),

    EXECUTION_RISK = (
        "execution_risk"
    ),

    CUSTOMER_IMPACT = (
        "customer_impact"
    ),

    REVENUE_IMPACT = (
        "revenue_impact"
    ),

    OPERATIONAL_URGENCY = (
        "operational_urgency"
    ),

    DEPENDENCY_CRITICALITY = (
        "dependency_criticality"
    ),

    SECURITY_PRIORITY = (
        "security_priority"
    ),

    COMPLIANCE_PRIORITY = (
        "compliance_priority"
    ),
}


export interface PriorityRankingFactor {

    factorId: string

    factorType: (
        RankingFactorType
    )

    weight: number

    score: number

    rationale: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface RankedObjective
    extends SnapshotSerializable {

    objective: CEOObjective

    normalizedScore: number

    weightedScore: number

    rankingPosition: number

    rankingFactors: (
        PriorityRankingFactor[]
    )

    recommendedPriority: (
        CEOObjectivePriority
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface PriorityRankingResult
    extends SnapshotSerializable {

    rankingId: string

    successful: boolean

    rankedObjectives: (
        RankedObjective[]
    )

    totalObjectives: number

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface PriorityRankerMetrics
    extends SnapshotSerializable {

    totalRankings: number

    totalObjectivesRanked: number

    averageObjectivesPerRanking: number

    averageLatencyMs: number
}


export interface PriorityRankerConfiguration {

    enableRiskAdjustment: boolean

    enableComplianceBoost: boolean

    enableRevenueWeighting: boolean

    defaultWeights: Record<
        RankingFactorType,
        number
    >
}


export class PriorityRanker
    implements SnapshotSerializable {

    public readonly rankerId: string

    public readonly configuration: (
        PriorityRankerConfiguration
    )

    public readonly createdAt: string

    public status: (
        PriorityRankingStatus
    )

    public totalRankings: number

    public totalObjectivesRanked: number

    public averageObjectivesPerRanking: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            PriorityRankerConfiguration
        ),
    ) {

        this.rankerId = (
            crypto.randomUUID()
        )

        this.configuration = (
            configuration
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            PriorityRankingStatus
            .PENDING
        )

        this.totalRankings = 0

        this.totalObjectivesRanked = 0

        this.averageObjectivesPerRanking = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            PriorityRankingStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            PriorityRankingStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            PriorityRankingStatus
            .FAILED
        )
    }

    public async rankObjectives(
        objectives: CEOObjective[],
    ): Promise<
        PriorityRankingResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const rankedObjectives = (
                objectives
                .map(
                    (
                        objective,
                    ) => {

                        const rankingFactors = (
                            this
                            .calculateRankingFactors(
                                objective,
                            )
                        )

                        const weightedScore = (
                            rankingFactors
                            .reduce(
                                (
                                    accumulator,
                                    factor,
                                ) => {

                                    return (
                                        accumulator
                                        + (
                                            factor
                                            .weight
                                            * factor
                                            .score
                                        )
                                    )
                                },
                                0,
                            )
                        )

                        return {
                            objective,

                            normalizedScore: 0,

                            weightedScore,

                            rankingPosition: 0,

                            rankingFactors,

                            recommendedPriority: (
                                this
                                .determinePriority(
                                    weightedScore,
                                )
                            ),

                            metadata: {},

                            createdAt: (
                                new Date()
                                .toISOString()
                            ),

                            snapshot: () => {

                                return {
                                    objectiveId: (
                                        objective
                                        .objectiveId
                                    ),

                                    weightedScore,

                                    rankingPosition: 0,

                                    recommendedPriority: (
                                        this
                                        .determinePriority(
                                            weightedScore,
                                        )
                                    ),

                                    factorCount: (
                                        rankingFactors
                                        .length
                                    ),

                                    createdAt: (
                                        new Date()
                                        .toISOString()
                                    ),
                                }
                            },

                            serialize: () => {

                                return {
                                    objective: (
                                        objective
                                    ),

                                    normalizedScore: 0,

                                    weightedScore,

                                    rankingPosition: 0,

                                    rankingFactors,

                                    recommendedPriority: (
                                        this
                                        .determinePriority(
                                            weightedScore,
                                        )
                                    ),

                                    metadata: {},

                                    createdAt: (
                                        new Date()
                                        .toISOString()
                                    ),
                                }
                            },
                        } as RankedObjective
                    },
                )
                .sort(
                    (
                        left,
                        right,
                    ) => {

                        return (
                            right
                            .weightedScore
                            - left
                                .weightedScore
                        )
                    },
                )
            )

            const highestScore = (
                rankedObjectives[0]
                    ?.weightedScore
                ?? 1
            )

            rankedObjectives.forEach(
                (
                    objective,
                    index,
                ) => {

                    objective
                        .rankingPosition = (
                        index + 1
                    )

                    objective
                        .normalizedScore = (
                        Number(
                            (
                                objective
                                .weightedScore
                                / highestScore
                            )
                            .toFixed(
                                4,
                            ),
                        )
                    )
                },
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalRankings += 1

            this.totalObjectivesRanked += (
                objectives.length
            )

            this.averageObjectivesPerRanking = (
                (
                    this
                    .averageObjectivesPerRanking
                    + objectives.length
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
                PriorityRankingStatus
                .COMPLETED
            )

            return {
                rankingId: (
                    crypto.randomUUID()
                ),

                successful: true,

                rankedObjectives,

                totalObjectives: (
                    objectives.length
                ),

                latencyMs,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        rankingId: (
                            result
                            .rankingId
                        ),

                        successful: true,

                        totalObjectives: (
                            objectives
                            .length
                        ),

                        topObjectiveId: (
                            rankedObjectives[0]
                            ?.objective
                            .objectiveId
                            ?? null
                        ),

                        latencyMs,

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        rankingId: (
                            result
                            .rankingId
                        ),

                        successful: true,

                        rankedObjectives: (
                            rankedObjectives
                            .map(
                                (
                                    objective,
                                ) => {

                                    return (
                                        objective
                                        .serialize()
                                    )
                                },
                            )
                        ),

                        totalObjectives: (
                            objectives
                            .length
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
                PriorityRankingResult
            ) = (
                {} as PriorityRankingResult
            )

        } catch (error) {

            this.fail()

            return {
                rankingId: (
                    crypto.randomUUID()
                ),

                successful: false,

                rankedObjectives: [],

                totalObjectives: (
                    objectives.length
                ),

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                metadata: {
                    error:
                        error instanceof Error
                            ? error.message
                            : "Unknown ranking failure",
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

                        rankedObjectives: [],

                        totalObjectives: (
                            objectives
                            .length
                        ),

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        metadata: {
                            error:
                                error instanceof Error
                                    ? error.message
                                    : "Unknown ranking failure",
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
    ): PriorityRankerMetrics {

        return {
            totalRankings: (
                this.totalRankings
            ),

            totalObjectivesRanked: (
                this
                .totalObjectivesRanked
            ),

            averageObjectivesPerRanking: (
                this
                .averageObjectivesPerRanking
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalRankings: (
                        this
                        .totalRankings
                    ),

                    totalObjectivesRanked: (
                        this
                        .totalObjectivesRanked
                    ),

                    averageObjectivesPerRanking: (
                        this
                        .averageObjectivesPerRanking
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalRankings: (
                        this
                        .totalRankings
                    ),

                    totalObjectivesRanked: (
                        this
                        .totalObjectivesRanked
                    ),

                    averageObjectivesPerRanking: (
                        this
                        .averageObjectivesPerRanking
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
            rankerId: (
                this.rankerId
            ),

            status: this.status,

            totalRankings: (
                this.totalRankings
            ),

            totalObjectivesRanked: (
                this
                .totalObjectivesRanked
            ),

            averageObjectivesPerRanking: (
                this
                .averageObjectivesPerRanking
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

    private calculateRankingFactors(
        objective: CEOObjective,
    ): PriorityRankingFactor[] {

        return [
            this
            .createFactor(
                RankingFactorType
                .BUSINESS_IMPACT,

                this
                .configuration
                .defaultWeights[
                    RankingFactorType
                    .BUSINESS_IMPACT
                ],

                this
                .scoreBusinessImpact(
                    objective,
                ),

                "Business impact evaluation",
            ),

            this
            .createFactor(
                RankingFactorType
                .OPERATIONAL_URGENCY,

                this
                .configuration
                .defaultWeights[
                    RankingFactorType
                    .OPERATIONAL_URGENCY
                ],

                this
                .scoreOperationalUrgency(
                    objective,
                ),

                "Operational urgency evaluation",
            ),

            this
            .createFactor(
                RankingFactorType
                .DEPENDENCY_CRITICALITY,

                this
                .configuration
                .defaultWeights[
                    RankingFactorType
                    .DEPENDENCY_CRITICALITY
                ],

                this
                .scoreDependencyCriticality(
                    objective,
                ),

                "Dependency criticality evaluation",
            ),

            this
            .createFactor(
                RankingFactorType
                .EXECUTION_RISK,

                this
                .configuration
                .defaultWeights[
                    RankingFactorType
                    .EXECUTION_RISK
                ],

                this
                .scoreExecutionRisk(
                    objective,
                ),

                "Execution risk evaluation",
            ),
        ]
    }

    private scoreBusinessImpact(
        objective: CEOObjective,
    ): number {

        switch (
            objective.priority
        ) {

            case (
                CEOObjectivePriority
                .CRITICAL
            ):

                return 10

            case (
                CEOObjectivePriority
                .HIGH
            ):

                return 8

            case (
                CEOObjectivePriority
                .MEDIUM
            ):

                return 5

            default:

                return 2
        }
    }

    private scoreOperationalUrgency(
        objective: CEOObjective,
    ): number {

        if (
            objective.dueAt
            === undefined
        ) {

            return 3
        }

        const dueTimestamp = (
            new Date(
                objective.dueAt,
            )
            .getTime()
        )

        const currentTimestamp = (
            Date.now()
        )

        const remainingHours = (
            (
                dueTimestamp
                - currentTimestamp
            )
            / 3600000
        )

        if (
            remainingHours <= 6
        ) {

            return 10
        }

        if (
            remainingHours <= 24
        ) {

            return 8
        }

        if (
            remainingHours <= 72
        ) {

            return 6
        }

        return 3
    }

    private scoreDependencyCriticality(
        objective: CEOObjective,
    ): number {

        const dependencyCount = (
            objective
            .requestedCapabilities
            .length
        )

        if (
            dependencyCount >= 6
        ) {

            return 9
        }

        if (
            dependencyCount >= 4
        ) {

            return 7
        }

        if (
            dependencyCount >= 2
        ) {

            return 5
        }

        return 2
    }

    private scoreExecutionRisk(
        objective: CEOObjective,
    ): number {

        const joinedConstraints = (
            objective
            .constraints
            .join(
                " ",
            )
            .toLowerCase()
        )

        if (
            joinedConstraints
            .includes(
                "production",
            )
        ) {

            return 9
        }

        if (
            joinedConstraints
            .includes(
                "privileged",
            )
        ) {

            return 8
        }

        if (
            joinedConstraints
            .includes(
                "migration",
            )
        ) {

            return 7
        }

        return 4
    }

    private determinePriority(
        weightedScore: number,
    ): CEOObjectivePriority {

        if (
            weightedScore >= 8
        ) {

            return (
                CEOObjectivePriority
                .CRITICAL
            )
        }

        if (
            weightedScore >= 6
        ) {

            return (
                CEOObjectivePriority
                .HIGH
            )
        }

        if (
            weightedScore >= 4
        ) {

            return (
                CEOObjectivePriority
                .MEDIUM
            )
        }

        return (
            CEOObjectivePriority
            .LOW
        )
    }

    private createFactor(
        factorType: (
            RankingFactorType
        ),
        weight: number,
        score: number,
        rationale: string,
    ): PriorityRankingFactor {

        return {
            factorId: (
                crypto.randomUUID()
            ),

            factorType,

            weight,

            score,

            rationale,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }
}


export function createPriorityRanker(
    configuration?: Partial<
        PriorityRankerConfiguration
    >,
): PriorityRanker {

    const ranker = (
        new PriorityRanker(
            {
                enableRiskAdjustment: (
                    configuration
                    ?.enableRiskAdjustment
                    ?? true
                ),

                enableComplianceBoost: (
                    configuration
                    ?.enableComplianceBoost
                    ?? true
                ),

                enableRevenueWeighting: (
                    configuration
                    ?.enableRevenueWeighting
                    ?? true
                ),

                defaultWeights: (
                    configuration
                    ?.defaultWeights
                    ?? {
                        business_impact: 0.35,
                        execution_risk: 0.2,
                        customer_impact: 0.1,
                        revenue_impact: 0.1,
                        operational_urgency: 0.15,
                        dependency_criticality: 0.05,
                        security_priority: 0.03,
                        compliance_priority: 0.02,
                    }
                ),
            },
        )
    )

    ranker.activate()

    return ranker
}