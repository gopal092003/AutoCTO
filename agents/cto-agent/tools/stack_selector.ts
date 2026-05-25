import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    TechnicalObjective,
    TechnicalPriority,
    SystemDomainType,
} from "../types.js"


export enum StackSelectionStatus {

    PENDING = "pending",

    ACTIVE = "active",

    COMPLETED = "completed",

    DEGRADED = "degraded",

    FAILED = "failed",
}


export enum TechnologyCategory {

    BACKEND = "backend",

    FRONTEND = "frontend",

    DATABASE = "database",

    INFRASTRUCTURE = (
        "infrastructure"
    ),

    OBSERVABILITY = (
        "observability"
    ),

    MESSAGING = "messaging",

    SECURITY = "security",

    AI = "ai",
}


export enum StackRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface TechnologyCandidate {

    technologyId: string

    name: string

    category: (
        TechnologyCategory
    )

    version: string

    rationale: string

    advantages: string[]

    disadvantages: string[]

    operationalComplexity: number

    scalabilityScore: number

    maintainabilityScore: number

    securityScore: number

    ecosystemMaturityScore: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface StackTradeoff {

    tradeoffId: string

    dimension: string

    benefit: string

    compromise: string

    impact: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface StackRisk {

    riskId: string

    title: string

    riskLevel: (
        StackRiskLevel
    )

    mitigation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface RecommendedStack
    extends SnapshotSerializable {

    stackId: string

    objectiveId: string

    technologies: (
        TechnologyCandidate[]
    )

    tradeoffs: (
        StackTradeoff[]
    )

    risks: (
        StackRisk[]
    )

    architectureStyle: string

    deploymentStrategy: string

    observabilityStrategy: string

    estimatedOperationalComplexity: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface StackSelectionResult
    extends SnapshotSerializable {

    selectionId: string

    successful: boolean

    recommendedStack?: (
        RecommendedStack
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface StackSelectorMetrics
    extends SnapshotSerializable {

    totalSelections: number

    successfulSelections: number

    failedSelections: number

    averageLatencyMs: number
}


export class StackSelector
    implements SnapshotSerializable {

    public readonly selectorId: string

    public readonly createdAt: string

    public status: (
        StackSelectionStatus
    )

    public totalSelections: number

    public successfulSelections: number

    public failedSelections: number

    public averageLatencyMs: number

    public constructor() {

        this.selectorId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            StackSelectionStatus
            .PENDING
        )

        this.totalSelections = 0

        this.successfulSelections = 0

        this.failedSelections = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            StackSelectionStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            StackSelectionStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            StackSelectionStatus
            .FAILED
        )
    }

    public async selectStack(
        objective: TechnicalObjective,
    ): Promise<
        StackSelectionResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const technologies = (
                this
                .buildTechnologyStack(
                    objective,
                )
            )

            const tradeoffs = (
                this
                .buildTradeoffs(
                    objective,
                    technologies,
                )
            )

            const risks = (
                this
                .buildRisks(
                    objective,
                    technologies,
                )
            )

            const recommendedStack: (
                RecommendedStack
            ) = {

                stackId: (
                    crypto.randomUUID()
                ),

                objectiveId: (
                    objective
                    .objectiveId
                ),

                technologies,

                tradeoffs,

                risks,

                architectureStyle: (
                    this
                    .determineArchitectureStyle(
                        objective,
                    )
                ),

                deploymentStrategy: (
                    this
                    .determineDeploymentStrategy(
                        objective,
                    )
                ),

                observabilityStrategy: (
                    "OpenTelemetry + Prometheus + Grafana + Loki"
                ),

                estimatedOperationalComplexity: (
                    this
                    .calculateOperationalComplexity(
                        technologies,
                    )
                ),

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        stackId: (
                            recommendedStack
                            .stackId
                        ),

                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        technologyCount: (
                            technologies
                            .length
                        ),

                        tradeoffCount: (
                            tradeoffs
                            .length
                        ),

                        riskCount: (
                            risks.length
                        ),

                        architectureStyle: (
                            recommendedStack
                            .architectureStyle
                        ),

                        createdAt: (
                            recommendedStack
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        stackId: (
                            recommendedStack
                            .stackId
                        ),

                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        technologies,

                        tradeoffs,

                        risks,

                        architectureStyle: (
                            recommendedStack
                            .architectureStyle
                        ),

                        deploymentStrategy: (
                            recommendedStack
                            .deploymentStrategy
                        ),

                        observabilityStrategy: (
                            recommendedStack
                            .observabilityStrategy
                        ),

                        estimatedOperationalComplexity: (
                            recommendedStack
                            .estimatedOperationalComplexity
                        ),

                        metadata: {},

                        createdAt: (
                            recommendedStack
                            .createdAt
                        ),
                    }
                },
            }

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalSelections += 1

            this.successfulSelections += 1

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            this.status = (
                StackSelectionStatus
                .COMPLETED
            )

            return {
                selectionId: (
                    crypto.randomUUID()
                ),

                successful: true,

                recommendedStack,

                latencyMs,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        selectionId: (
                            result
                            .selectionId
                        ),

                        successful: true,

                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        technologyCount: (
                            technologies
                            .length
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
                        selectionId: (
                            result
                            .selectionId
                        ),

                        successful: true,

                        recommendedStack: (
                            recommendedStack
                            .serialize()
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
                StackSelectionResult
            ) = (
                {} as StackSelectionResult
            )

        } catch (error) {

            this.failedSelections += 1

            this.fail()

            return {
                selectionId: (
                    crypto.randomUUID()
                ),

                successful: false,

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                metadata: {
                    error:
                        error instanceof Error
                            ? error.message
                            : "Unknown stack selection failure",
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

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        metadata: {
                            error:
                                error instanceof Error
                                    ? error.message
                                    : "Unknown stack selection failure",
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
    ): StackSelectorMetrics {

        return {
            totalSelections: (
                this.totalSelections
            ),

            successfulSelections: (
                this
                .successfulSelections
            ),

            failedSelections: (
                this
                .failedSelections
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalSelections: (
                        this
                        .totalSelections
                    ),

                    successfulSelections: (
                        this
                        .successfulSelections
                    ),

                    failedSelections: (
                        this
                        .failedSelections
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalSelections: (
                        this
                        .totalSelections
                    ),

                    successfulSelections: (
                        this
                        .successfulSelections
                    ),

                    failedSelections: (
                        this
                        .failedSelections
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
            selectorId: (
                this.selectorId
            ),

            status: this.status,

            totalSelections: (
                this.totalSelections
            ),

            successfulSelections: (
                this
                .successfulSelections
            ),

            failedSelections: (
                this
                .failedSelections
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

    private buildTechnologyStack(
        objective: TechnicalObjective,
    ): TechnologyCandidate[] {

        const stack: (
            TechnologyCandidate[]
        ) = []

        stack.push(
            this.createTechnology(
                "TypeScript",
                TechnologyCategory
                .BACKEND,

                "5.x",

                (
                    "Type-safe backend runtime with strong ecosystem maturity"
                ),

                [
                    "Type safety",
                    "Large ecosystem",
                    "Strong tooling",
                ],

                [
                    "Higher runtime memory usage",
                ],

                4,
                8,
                9,
                8,
                10,
            ),
        )

        stack.push(
            this.createTechnology(
                "PostgreSQL",
                TechnologyCategory
                .DATABASE,

                "16",

                (
                    "Reliable transactional database with operational maturity"
                ),

                [
                    "ACID compliance",
                    "Operational stability",
                    "Scalable replication",
                ],

                [
                    "Vertical scaling limitations",
                ],

                5,
                8,
                9,
                9,
                10,
            ),
        )

        stack.push(
            this.createTechnology(
                "Kubernetes",
                TechnologyCategory
                .INFRASTRUCTURE,

                "1.31",

                (
                    "Declarative orchestration platform for scalable infrastructure"
                ),

                [
                    "Horizontal scaling",
                    "Self-healing",
                    "Declarative deployments",
                ],

                [
                    "Operational complexity",
                ],

                8,
                10,
                7,
                8,
                9,
            ),
        )

        stack.push(
            this.createTechnology(
                "OpenTelemetry",
                TechnologyCategory
                .OBSERVABILITY,

                "1.x",

                (
                    "Unified observability instrumentation standard"
                ),

                [
                    "Distributed tracing",
                    "Metrics standardization",
                    "Vendor neutrality",
                ],

                [
                    "Initial instrumentation overhead",
                ],

                4,
                8,
                8,
                8,
                9,
            ),
        )

        if (
            objective.domain
            === SystemDomainType
            .AI
        ) {

            stack.push(
                this.createTechnology(
                    "Python",
                    TechnologyCategory
                    .AI,

                    "3.12",

                    (
                        "Mature AI ecosystem with extensive ML tooling support"
                    ),

                    [
                        "Rich ML ecosystem",
                        "Rapid experimentation",
                    ],

                    [
                        "Runtime performance tradeoffs",
                    ],

                    5,
                    7,
                    8,
                    7,
                    10,
                ),
            )
        }

        if (
            objective.priority
            === TechnicalPriority
            .CRITICAL
        ) {

            stack.push(
                this.createTechnology(
                    "NATS",
                    TechnologyCategory
                    .MESSAGING,

                    "2.x",

                    (
                        "Lightweight resilient event-driven communication layer"
                    ),

                    [
                        "Low latency",
                        "Fault tolerance",
                        "Horizontal scalability",
                    ],

                    [
                        "Operational learning curve",
                    ],

                    5,
                    9,
                    8,
                    8,
                    8,
                ),
            )
        }

        return stack
    }

    private buildTradeoffs(
        objective: (
            TechnicalObjective
        ),
        technologies: (
            TechnologyCandidate[]
        ),
    ): StackTradeoff[] {

        return [
            {
                tradeoffId: (
                    crypto.randomUUID()
                ),

                dimension: (
                    "Operational Complexity"
                ),

                benefit: (
                    "Kubernetes enables resilient scalable orchestration"
                ),

                compromise: (
                    "Higher operational and platform management overhead"
                ),

                impact: (
                    "Requires mature DevOps and observability practices"
                ),

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),
            },

            {
                tradeoffId: (
                    crypto.randomUUID()
                ),

                dimension: (
                    "Developer Productivity"
                ),

                benefit: (
                    "TypeScript accelerates maintainable platform development"
                ),

                compromise: (
                    "Additional transpilation and runtime abstraction"
                ),

                impact: (
                    "Improved long-term maintainability"
                ),

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),
            },

            {
                tradeoffId: (
                    crypto.randomUUID()
                ),

                dimension: (
                    "Scalability"
                ),

                benefit: (
                    "Event-driven messaging improves distributed scalability"
                ),

                compromise: (
                    "Increased distributed systems complexity"
                ),

                impact: (
                    "Requires operational tracing and resilience planning"
                ),

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),
            },
        ]
    }

    private buildRisks(
        objective: (
            TechnicalObjective
        ),
        technologies: (
            TechnologyCandidate[]
        ),
    ): StackRisk[] {

        const risks: (
            StackRisk[]
        ) = []

        if (
            technologies.some(
                (
                    technology,
                ) => {

                    return (
                        technology
                        .name
                        === "Kubernetes"
                    )
                },
            )
        ) {

            risks.push(
                {
                    riskId: (
                        crypto.randomUUID()
                    ),

                    title: (
                        "Infrastructure orchestration complexity"
                    ),

                    riskLevel: (
                        StackRiskLevel
                        .HIGH
                    ),

                    mitigation: (
                        "Enforce infrastructure automation, observability, and staged rollout validation"
                    ),

                    metadata: {},

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                },
            )
        }

        if (
            objective.priority
            === TechnicalPriority
            .CRITICAL
        ) {

            risks.push(
                {
                    riskId: (
                        crypto.randomUUID()
                    ),

                    title: (
                        "Critical production execution exposure"
                    ),

                    riskLevel: (
                        StackRiskLevel
                        .CRITICAL
                    ),

                    mitigation: (
                        "Require rollback readiness, audit logging, and resilience validation"
                    ),

                    metadata: {},

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                },
            )
        }

        return risks
    }

    private determineArchitectureStyle(
        objective: (
            TechnicalObjective
        ),
    ): string {

        switch (
            objective.domain
        ) {

            case (
                SystemDomainType
                .INFRASTRUCTURE
            ):

                return (
                    "Distributed infrastructure orchestration"
                )

            case (
                SystemDomainType
                .DATA
            ):

                return (
                    "Event-driven data platform"
                )

            case (
                SystemDomainType
                .AI
            ):

                return (
                    "Composable AI workflow orchestration"
                )

            default:

                return (
                    "Service-oriented modular platform"
                )
        }
    }

    private determineDeploymentStrategy(
        objective: (
            TechnicalObjective
        ),
    ): string {

        if (
            objective.priority
            === TechnicalPriority
            .CRITICAL
        ) {

            return (
                "Progressive canary deployment with rollback checkpoints"
            )
        }

        return (
            "Rolling deployment with staged validation"
        )
    }

    private calculateOperationalComplexity(
        technologies: (
            TechnologyCandidate[]
        ),
    ): number {

        if (
            technologies.length
            === 0
        ) {

            return 0
        }

        const totalComplexity = (
            technologies.reduce(
                (
                    accumulator,
                    technology,
                ) => {

                    return (
                        accumulator
                        + technology
                            .operationalComplexity
                    )
                },
                0,
            )
        )

        return Number(
            (
                totalComplexity
                / technologies
                    .length
            )
            .toFixed(
                2,
            ),
        )
    }

    private createTechnology(
        name: string,
        category: (
            TechnologyCategory
        ),
        version: string,
        rationale: string,
        advantages: string[],
        disadvantages: string[],
        operationalComplexity: number,
        scalabilityScore: number,
        maintainabilityScore: number,
        securityScore: number,
        ecosystemMaturityScore: number,
    ): TechnologyCandidate {

        return {
            technologyId: (
                crypto.randomUUID()
            ),

            name,

            category,

            version,

            rationale,

            advantages,

            disadvantages,

            operationalComplexity,

            scalabilityScore,

            maintainabilityScore,

            securityScore,

            ecosystemMaturityScore,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }
}


export function createStackSelector(
): StackSelector {

    const selector = (
        new StackSelector()
    )

    selector.activate()

    return selector
}