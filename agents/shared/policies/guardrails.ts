import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    ExecutionContext,
    ExecutionRiskLevel,
} from "./execution_policy.js"


export enum GuardrailStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum GuardrailSeverity {

    INFO = "info",

    WARNING = "warning",

    ERROR = "error",

    CRITICAL = "critical",
}


export enum GuardrailCategory {

    SAFETY = "safety",

    SECURITY = "security",

    PRIVACY = "privacy",

    COMPLIANCE = "compliance",

    RESOURCE_USAGE = (
        "resource_usage"
    ),

    CONTENT_POLICY = (
        "content_policy"
    ),
}


export enum GuardrailAction {

    ALLOW = "allow",

    BLOCK = "block",

    SANITIZE = "sanitize",

    REDACT = "redact",

    ESCALATE = "escalate",

    AUDIT = "audit",
}


export interface GuardrailViolation {

    violationId: string

    category: (
        GuardrailCategory
    )

    severity: (
        GuardrailSeverity
    )

    action: (
        GuardrailAction
    )

    title: string

    description: string

    affectedResource?: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface GuardrailRule {

    ruleId: string

    ruleName: string

    description: string

    category: (
        GuardrailCategory
    )

    severity: (
        GuardrailSeverity
    )

    action: (
        GuardrailAction
    )

    blockedPatterns: string[]

    allowedPatterns: string[]

    blockedTools: string[]

    blockedCommands: string[]

    maximumRiskLevel: (
        ExecutionRiskLevel
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string

    updatedAt: string
}


export interface GuardrailEvaluationResult
    extends SnapshotSerializable {

    evaluationId: string

    executionId: string

    allowed: boolean

    violations: (
        GuardrailViolation[]
    )

    appliedActions: (
        GuardrailAction[]
    )

    sanitizedContent?: string

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface GuardrailMetrics
    extends SnapshotSerializable {

    totalEvaluations: number

    blockedExecutions: number

    sanitizedExecutions: number

    escalatedExecutions: number

    auditedExecutions: number

    totalViolations: number

    activeRules: number
}


export class GuardrailEngine
    implements SnapshotSerializable {

    public readonly engineId: string

    public readonly rules: Map<
        string,
        GuardrailRule
    >

    public readonly createdAt: string

    public status: (
        GuardrailStatus
    )

    public totalEvaluations: number

    public blockedExecutions: number

    public sanitizedExecutions: number

    public escalatedExecutions: number

    public auditedExecutions: number

    public totalViolations: number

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
            GuardrailStatus
            .PENDING
        )

        this.totalEvaluations = 0

        this.blockedExecutions = 0

        this.sanitizedExecutions = 0

        this.escalatedExecutions = 0

        this.auditedExecutions = 0

        this.totalViolations = 0
    }

    public activate(): void {

        this.status = (
            GuardrailStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            GuardrailStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            GuardrailStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            GuardrailStatus
            .DISABLED
        )
    }

    public registerRule(
        rule: (
            GuardrailRule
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
        content?: string,
    ): Promise<
        GuardrailEvaluationResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalEvaluations += 1

        const violations: (
            GuardrailViolation[]
        ) = []

        const appliedActions = (
            new Set<
                GuardrailAction
            >()
        )

        let allowed = true

        let sanitizedContent = (
            content
        )

        for (
            const rule
            of this.rules.values()
        ) {

            const matchedViolations = (
                this
                .evaluateRule(
                    rule,
                    context,
                    content,
                )
            )

            if (
                matchedViolations
                .length > 0
            ) {

                violations.push(
                    ...matchedViolations,
                )

                for (
                    const violation
                    of matchedViolations
                ) {

                    appliedActions
                        .add(
                            violation
                            .action,
                        )

                    this
                        .totalViolations += 1

                    switch (
                        violation
                        .action
                    ) {

                        case (
                            GuardrailAction
                            .BLOCK
                        ):

                            allowed = false

                            this
                                .blockedExecutions += 1

                            break

                        case (
                            GuardrailAction
                            .SANITIZE
                        ):

                            this
                                .sanitizedExecutions += 1

                            sanitizedContent = (
                                this
                                .sanitizeContent(
                                    sanitizedContent
                                    ?? "",
                                    rule,
                                )
                            )

                            break

                        case (
                            GuardrailAction
                            .ESCALATE
                        ):

                            this
                                .escalatedExecutions += 1

                            break

                        case (
                            GuardrailAction
                            .AUDIT
                        ):

                            this
                                .auditedExecutions += 1

                            break

                        default:

                            break
                    }
                }
            }
        }

        return {
            evaluationId: (
                crypto.randomUUID()
            ),

            executionId: (
                context
                .executionId
            ),

            allowed,

            violations,

            appliedActions: (
                Array.from(
                    appliedActions,
                )
            ),

            sanitizedContent,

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
                    evaluationId: (
                        result
                        .evaluationId
                    ),

                    executionId: (
                        context
                        .executionId
                    ),

                    allowed,

                    violationCount: (
                        violations
                        .length
                    ),

                    appliedActions: (
                        Array.from(
                            appliedActions,
                        )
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
                    evaluationId: (
                        result
                        .evaluationId
                    ),

                    executionId: (
                        context
                        .executionId
                    ),

                    allowed,

                    violations,

                    appliedActions: (
                        Array.from(
                            appliedActions,
                        )
                    ),

                    sanitizedContent,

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

        const result: (
            GuardrailEvaluationResult
        ) = (
            {} as GuardrailEvaluationResult
        )
    }

    public metrics(
    ): GuardrailMetrics {

        return {
            totalEvaluations: (
                this.totalEvaluations
            ),

            blockedExecutions: (
                this
                .blockedExecutions
            ),

            sanitizedExecutions: (
                this
                .sanitizedExecutions
            ),

            escalatedExecutions: (
                this
                .escalatedExecutions
            ),

            auditedExecutions: (
                this
                .auditedExecutions
            ),

            totalViolations: (
                this.totalViolations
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

                    blockedExecutions: (
                        this
                        .blockedExecutions
                    ),

                    sanitizedExecutions: (
                        this
                        .sanitizedExecutions
                    ),

                    escalatedExecutions: (
                        this
                        .escalatedExecutions
                    ),

                    auditedExecutions: (
                        this
                        .auditedExecutions
                    ),

                    totalViolations: (
                        this
                        .totalViolations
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

                    blockedExecutions: (
                        this
                        .blockedExecutions
                    ),

                    sanitizedExecutions: (
                        this
                        .sanitizedExecutions
                    ),

                    escalatedExecutions: (
                        this
                        .escalatedExecutions
                    ),

                    auditedExecutions: (
                        this
                        .auditedExecutions
                    ),

                    totalViolations: (
                        this
                        .totalViolations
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

            blockedExecutions: (
                this
                .blockedExecutions
            ),

            sanitizedExecutions: (
                this
                .sanitizedExecutions
            ),

            escalatedExecutions: (
                this
                .escalatedExecutions
            ),

            auditedExecutions: (
                this
                .auditedExecutions
            ),

            totalViolations: (
                this.totalViolations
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
            GuardrailRule
        ),
        context: (
            ExecutionContext
        ),
        content?: string,
    ): GuardrailViolation[] {

        const violations: (
            GuardrailViolation[]
        )[] = []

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
                    this
                    .createViolation(
                        rule,
                        `Blocked tool usage detected: ${tool}`,
                        tool,
                    ),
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
                    this
                    .createViolation(
                        rule,
                        `Blocked command execution detected: ${command}`,
                        command,
                    ),
                )
            }
        }

        if (
            content !== undefined
        ) {

            for (
                const pattern
                of rule
                .blockedPatterns
            ) {

                const matcher = (
                    new RegExp(
                        pattern,
                        "i",
                    )
                )

                if (
                    matcher.test(
                        content,
                    )
                ) {

                    violations.push(
                        this
                        .createViolation(
                            rule,
                            `Blocked content pattern detected: ${pattern}`,
                            pattern,
                        ),
                    )
                }
            }
        }

        const riskLevelExceeded = (
            this
            .isRiskLevelExceeded(
                rule
                .maximumRiskLevel,
                context,
            )
        )

        if (
            riskLevelExceeded
        ) {

            violations.push(
                this
                .createViolation(
                    rule,
                    "Execution risk level exceeded policy threshold",
                ),
            )
        }

        return violations
    }

    private sanitizeContent(
        content: string,
        rule: (
            GuardrailRule
        ),
    ): string {

        let sanitized = (
            content
        )

        for (
            const pattern
            of rule
            .blockedPatterns
        ) {

            const matcher = (
                new RegExp(
                    pattern,
                    "gi",
                )
            )

            sanitized = (
                sanitized.replace(
                    matcher,
                    "[REDACTED]",
                )
            )
        }

        return sanitized
    }

    private isRiskLevelExceeded(
        maximumRiskLevel: (
            ExecutionRiskLevel
        ),
        context: (
            ExecutionContext
        ),
    ): boolean {

        const estimatedRiskLevel = (
            this
            .estimateRiskLevel(
                context,
            )
        )

        const riskHierarchy = {
            low: 1,
            medium: 2,
            high: 3,
            critical: 4,
        }

        return (
            riskHierarchy[
                estimatedRiskLevel
            ]
            > riskHierarchy[
                maximumRiskLevel
            ]
        )
    }

    private estimateRiskLevel(
        context: (
            ExecutionContext
        ),
    ): ExecutionRiskLevel {

        if (
            context
            .requestedCommands
            .length > 10
        ) {

            return (
                ExecutionRiskLevel
                .HIGH
            )
        }

        if (
            context
            .estimatedMemoryMb
            > 4096
        ) {

            return (
                ExecutionRiskLevel
                .HIGH
            )
        }

        if (
            context
            .estimatedExecutionTimeMs
            > 300000
        ) {

            return (
                ExecutionRiskLevel
                .MEDIUM
            )
        }

        return (
            ExecutionRiskLevel
            .LOW
        )
    }

    private createViolation(
        rule: (
            GuardrailRule
        ),
        description: string,
        affectedResource?: string,
    ): GuardrailViolation {

        return {
            violationId: (
                crypto.randomUUID()
            ),

            category: (
                rule.category
            ),

            severity: (
                rule.severity
            ),

            action: (
                rule.action
            ),

            title: (
                rule.ruleName
            ),

            description,

            affectedResource,

            metadata: (
                rule.metadata
            ),

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }
}


export function createGuardrailRule(
    ruleName: string,
    description: string,
    category: (
        GuardrailCategory
    ),
    severity: (
        GuardrailSeverity
    ),
    action: (
        GuardrailAction
    ),
    maximumRiskLevel?: (
        ExecutionRiskLevel
    ),
    metadata?: Record<
        string,
        string
    >,
): GuardrailRule {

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

        category,

        severity,

        action,

        blockedPatterns: [],

        allowedPatterns: [],

        blockedTools: [],

        blockedCommands: [],

        maximumRiskLevel: (
            maximumRiskLevel
            ?? ExecutionRiskLevel
            .HIGH
        ),

        metadata: (
            metadata ?? {}
        ),

        createdAt: timestamp,

        updatedAt: timestamp,
    }
}


export function createGuardrailEngine(
): GuardrailEngine {

    const engine = (
        new GuardrailEngine()
    )

    engine.activate()

    return engine
}