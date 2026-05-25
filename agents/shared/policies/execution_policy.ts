import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum ExecutionPolicyStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum ExecutionPolicyEffect {

    ALLOW = "allow",

    DENY = "deny",

    REQUIRE_APPROVAL = (
        "require_approval"
    ),

    AUDIT = "audit",
}


export enum ResourceConstraintType {

    CPU = "cpu",

    MEMORY = "memory",

    STORAGE = "storage",

    NETWORK = "network",

    EXECUTION_TIME = (
        "execution_time"
    ),

    TOOL_INVOCATIONS = (
        "tool_invocations"
    ),
}


export enum ExecutionRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface ResourceConstraint {

    constraintId: string

    constraintType: (
        ResourceConstraintType
    )

    maximumValue: number

    unit: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ExecutionPolicyRule {

    ruleId: string

    ruleName: string

    description: string

    effect: (
        ExecutionPolicyEffect
    )

    riskLevel: (
        ExecutionRiskLevel
    )

    allowedTools: string[]

    blockedTools: string[]

    allowedCommands: string[]

    blockedCommands: string[]

    resourceConstraints: (
        ResourceConstraint[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string

    updatedAt: string
}


export interface ExecutionPolicyDecision
    extends SnapshotSerializable {

    decisionId: string

    executionId: string

    allowed: boolean

    effect: (
        ExecutionPolicyEffect
    )

    matchedRules: (
        ExecutionPolicyRule[]
    )

    violations: string[]

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ExecutionContext {

    executionId: string

    tenantId: string

    organizationId: string

    requestedTools: string[]

    requestedCommands: string[]

    estimatedCpuUsage: number

    estimatedMemoryMb: number

    estimatedExecutionTimeMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ExecutionPolicyMetrics
    extends SnapshotSerializable {

    totalEvaluations: number

    allowedExecutions: number

    deniedExecutions: number

    approvalRequiredExecutions: number

    auditedExecutions: number

    activeRules: number
}


export class ExecutionPolicyEngine
    implements SnapshotSerializable {

    public readonly engineId: string

    public readonly rules: Map<
        string,
        ExecutionPolicyRule
    >

    public readonly createdAt: string

    public status: (
        ExecutionPolicyStatus
    )

    public totalEvaluations: number

    public allowedExecutions: number

    public deniedExecutions: number

    public approvalRequiredExecutions: number

    public auditedExecutions: number

    public constructor() {

        this.engineId = (
            crypto.randomUUID()
        )

        this.rules = new Map()

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            ExecutionPolicyStatus
            .PENDING
        )

        this.totalEvaluations = 0

        this.allowedExecutions = 0

        this.deniedExecutions = 0

        this.approvalRequiredExecutions = 0

        this.auditedExecutions = 0
    }

    public activate(): void {

        this.status = (
            ExecutionPolicyStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            ExecutionPolicyStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            ExecutionPolicyStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            ExecutionPolicyStatus
            .DISABLED
        )
    }

    public registerRule(
        rule: (
            ExecutionPolicyRule
        ),
    ): void {

        this.rules.set(
            rule.ruleId,
            rule,
        )
    }

    public removeRule(
        ruleId: string,
    ): boolean {

        return this.rules.delete(
            ruleId,
        )
    }

    public async evaluate(
        context: (
            ExecutionContext
        ),
    ): Promise<
        ExecutionPolicyDecision
    > {

        const startedAt = (
            performance.now()
        )

        this.totalEvaluations += 1

        const matchedRules: (
            ExecutionPolicyRule[]
        ) = []

        const violations: string[] = []

        let finalEffect = (
            ExecutionPolicyEffect
            .ALLOW
        )

        let allowed = true

        for (
            const rule
            of this.rules.values()
        ) {

            const evaluationResult = (
                this.evaluateRule(
                    rule,
                    context,
                )
            )

            if (
                evaluationResult
                .matched
            ) {

                matchedRules.push(
                    rule,
                )

                violations.push(
                    ...evaluationResult
                    .violations,
                )

                if (
                    rule.effect
                    === ExecutionPolicyEffect
                    .DENY
                ) {

                    finalEffect = (
                        ExecutionPolicyEffect
                        .DENY
                    )

                    allowed = false
                }

                else if (
                    rule.effect
                    === ExecutionPolicyEffect
                    .REQUIRE_APPROVAL
                    && finalEffect
                    !== ExecutionPolicyEffect
                    .DENY
                ) {

                    finalEffect = (
                        ExecutionPolicyEffect
                        .REQUIRE_APPROVAL
                    )
                }

                else if (
                    rule.effect
                    === ExecutionPolicyEffect
                    .AUDIT
                    && finalEffect
                    === ExecutionPolicyEffect
                    .ALLOW
                ) {

                    finalEffect = (
                        ExecutionPolicyEffect
                        .AUDIT
                    )
                }
            }
        }

        if (allowed) {

            this.allowedExecutions += 1
        }

        else {

            this.deniedExecutions += 1
        }

        if (
            finalEffect
            === ExecutionPolicyEffect
            .REQUIRE_APPROVAL
        ) {

            this
                .approvalRequiredExecutions += 1
        }

        if (
            finalEffect
            === ExecutionPolicyEffect
            .AUDIT
        ) {

            this
                .auditedExecutions += 1
        }

        return {
            decisionId: (
                crypto.randomUUID()
            ),

            executionId: (
                context.executionId
            ),

            allowed,

            effect: finalEffect,

            matchedRules,

            violations,

            latencyMs: (
                performance.now()
                - startedAt
            ),

            metadata: {
                tenantId: (
                    context
                    .tenantId
                ),

                organizationId: (
                    context
                    .organizationId
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    decisionId: (
                        decision
                        .decisionId
                    ),

                    executionId: (
                        context
                        .executionId
                    ),

                    allowed,

                    effect: (
                        finalEffect
                    ),

                    matchedRules: (
                        matchedRules
                        .length
                    ),

                    violations: (
                        violations
                        .length
                    ),

                    latencyMs: (
                        performance.now()
                        - startedAt
                    ),

                    metadata: {
                        tenantId: (
                            context
                            .tenantId
                        ),

                        organizationId: (
                            context
                            .organizationId
                        ),
                    },

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },

            serialize: () => {

                return {
                    decisionId: (
                        decision
                        .decisionId
                    ),

                    executionId: (
                        context
                        .executionId
                    ),

                    allowed,

                    effect: (
                        finalEffect
                    ),

                    matchedRules,

                    violations,

                    latencyMs: (
                        performance.now()
                        - startedAt
                    ),

                    metadata: {
                        tenantId: (
                            context
                            .tenantId
                        ),

                        organizationId: (
                            context
                            .organizationId
                        ),
                    },

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },
        }

        const decision: (
            ExecutionPolicyDecision
        ) = (
            {} as ExecutionPolicyDecision
        )
    }

    public metrics(
    ): ExecutionPolicyMetrics {

        return {
            totalEvaluations: (
                this.totalEvaluations
            ),

            allowedExecutions: (
                this
                .allowedExecutions
            ),

            deniedExecutions: (
                this
                .deniedExecutions
            ),

            approvalRequiredExecutions: (
                this
                .approvalRequiredExecutions
            ),

            auditedExecutions: (
                this
                .auditedExecutions
            ),

            activeRules: (
                this.rules
                .size
            ),

            snapshot: () => {

                return {
                    totalEvaluations: (
                        this
                        .totalEvaluations
                    ),

                    allowedExecutions: (
                        this
                        .allowedExecutions
                    ),

                    deniedExecutions: (
                        this
                        .deniedExecutions
                    ),

                    approvalRequiredExecutions: (
                        this
                        .approvalRequiredExecutions
                    ),

                    auditedExecutions: (
                        this
                        .auditedExecutions
                    ),

                    activeRules: (
                        this
                        .rules
                        .size
                    ),
                }
            },

            serialize: () => {

                return {
                    totalEvaluations: (
                        this
                        .totalEvaluations
                    ),

                    allowedExecutions: (
                        this
                        .allowedExecutions
                    ),

                    deniedExecutions: (
                        this
                        .deniedExecutions
                    ),

                    approvalRequiredExecutions: (
                        this
                        .approvalRequiredExecutions
                    ),

                    auditedExecutions: (
                        this
                        .auditedExecutions
                    ),

                    activeRules: (
                        this
                        .rules
                        .size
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

            totalEvaluations: (
                this.totalEvaluations
            ),

            allowedExecutions: (
                this
                .allowedExecutions
            ),

            deniedExecutions: (
                this
                .deniedExecutions
            ),

            approvalRequiredExecutions: (
                this
                .approvalRequiredExecutions
            ),

            auditedExecutions: (
                this
                .auditedExecutions
            ),

            activeRules: (
                this.rules
                .size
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

    private evaluateRule(
        rule: (
            ExecutionPolicyRule
        ),
        context: (
            ExecutionContext
        ),
    ): {
        matched: boolean

        violations: string[]
    } {

        const violations: string[] = []

        for (
            const tool
            of context
            .requestedTools
        ) {

            if (
                rule.blockedTools
                .includes(
                    tool,
                )
            ) {

                violations.push(
                    `Blocked tool requested: ${tool}`,
                )
            }

            if (
                rule.allowedTools
                .length > 0
                && !rule
                    .allowedTools
                    .includes(
                        tool,
                    )
            ) {

                violations.push(
                    `Tool not allowlisted: ${tool}`,
                )
            }
        }

        for (
            const command
            of context
            .requestedCommands
        ) {

            if (
                rule.blockedCommands
                .includes(
                    command,
                )
            ) {

                violations.push(
                    `Blocked command requested: ${command}`,
                )
            }

            if (
                rule.allowedCommands
                .length > 0
                && !rule
                    .allowedCommands
                    .includes(
                        command,
                    )
            ) {

                violations.push(
                    `Command not allowlisted: ${command}`,
                )
            }
        }

        for (
            const constraint
            of rule
            .resourceConstraints
        ) {

            const violated = (
                this
                .evaluateConstraint(
                    constraint,
                    context,
                )
            )

            if (
                violated !== null
            ) {

                violations.push(
                    violated,
                )
            }
        }

        return {
            matched: (
                violations.length
                > 0
            ),

            violations,
        }
    }

    private evaluateConstraint(
        constraint: (
            ResourceConstraint
        ),
        context: (
            ExecutionContext
        ),
    ): string | null {

        switch (
            constraint
            .constraintType
        ) {

            case (
                ResourceConstraintType
                .CPU
            ):

                return (
                    context
                    .estimatedCpuUsage
                    > constraint
                        .maximumValue
                )
                    ? (
                        `CPU limit exceeded: ${context.estimatedCpuUsage}`
                    )
                    : null

            case (
                ResourceConstraintType
                .MEMORY
            ):

                return (
                    context
                    .estimatedMemoryMb
                    > constraint
                        .maximumValue
                )
                    ? (
                        `Memory limit exceeded: ${context.estimatedMemoryMb}MB`
                    )
                    : null

            case (
                ResourceConstraintType
                .EXECUTION_TIME
            ):

                return (
                    context
                    .estimatedExecutionTimeMs
                    > constraint
                        .maximumValue
                )
                    ? (
                        `Execution time exceeded: ${context.estimatedExecutionTimeMs}ms`
                    )
                    : null

            default:

                return null
        }
    }
}


export function createResourceConstraint(
    constraintType: (
        ResourceConstraintType
    ),
    maximumValue: number,
    unit: string,
    metadata?: Record<
        string,
        string
    >,
): ResourceConstraint {

    return {
        constraintId: (
            crypto.randomUUID()
        ),

        constraintType,

        maximumValue,

        unit,

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createExecutionPolicyRule(
    ruleName: string,
    description: string,
    effect: (
        ExecutionPolicyEffect
    ),
    riskLevel: (
        ExecutionRiskLevel
    ),
    metadata?: Record<
        string,
        string
    >,
): ExecutionPolicyRule {

    const timestamp = (
        new Date()
        .toISOString()
    )

    return {
        ruleId: (
            crypto.randomUUID()
        ),

        ruleName,

        description,

        effect,

        riskLevel,

        allowedTools: [],

        blockedTools: [],

        allowedCommands: [],

        blockedCommands: [],

        resourceConstraints: [],

        metadata: (
            metadata ?? {}
        ),

        createdAt: timestamp,

        updatedAt: timestamp,
    }
}


export function createExecutionContext(
    executionId: string,
    tenantId: string,
    organizationId: string,
    requestedTools?: string[],
    requestedCommands?: string[],
    metadata?: Record<
        string,
        string
    >,
): ExecutionContext {

    return {
        executionId,

        tenantId,

        organizationId,

        requestedTools: (
            requestedTools
            ?? []
        ),

        requestedCommands: (
            requestedCommands
            ?? []
        ),

        estimatedCpuUsage: 0,

        estimatedMemoryMb: 0,

        estimatedExecutionTimeMs: 0,

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createExecutionPolicyEngine(
): ExecutionPolicyEngine {

    const engine = (
        new ExecutionPolicyEngine()
    )

    engine.activate()

    return engine
}