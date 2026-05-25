import crypto from "node:crypto"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    ExecutionPolicyEffect,
    ExecutionPolicyEngine,
    createExecutionContext,
    createExecutionPolicyEngine,
} from "../../shared/policies/execution_policy.js"

import {
    GuardrailEngine,
    createGuardrailEngine,
} from "../../shared/policies/guardrails.js"

import {
    ReviewComment,
    ReviewDecision,
    ReviewSeverity,
    ReviewStatus,
    ReviewTask,
    createReviewComment,
} from "../types.js"


export enum ReportType {

    EXECUTIVE = "executive",

    SECURITY = "security",

    COMPLIANCE = "compliance",

    RELEASE = "release",

    OPERATIONAL = "operational",

    ARCHITECTURE = "architecture",

    PERFORMANCE = "performance",
}


export enum ReportFormat {

    MARKDOWN = "markdown",

    JSON = "json",

    HTML = "html",

    TEXT = "text",
}


export enum ReportBuilderStatus {

    PENDING = "pending",

    ACTIVE = "active",

    ANALYZING = "analyzing",

    BUILDING = "building",

    VALIDATING = "validating",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum ReportRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface ReportSection {

    sectionId: string

    title: string

    content: string

    order: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReportFinding {

    findingId: string

    severity: (
        ReviewSeverity
    )

    title: string

    summary: string

    remediation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReportGenerationRequest {

    reportType: (
        ReportType
    )

    format: (
        ReportFormat
    )

    title: string

    tasks: (
        ReviewTask[]
    )

    comments: (
        ReviewComment[]
    )

    decisions: (
        ReviewDecision[]
    )

    includeSecuritySummary?: boolean

    includeOperationalSummary?: boolean

    includeComplianceSummary?: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface ReviewReportArtifact
    extends SnapshotSerializable {

    artifactId: string

    reportType: (
        ReportType
    )

    format: (
        ReportFormat
    )

    title: string

    sections: (
        ReportSection[]
    )

    findings: (
        ReportFinding[]
    )

    renderedReport: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReportGenerationResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    artifact?: (
        ReviewReportArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ReportBuilderMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    generatedReports: number

    generatedSections: number

    averageLatencyMs: number
}


export class ReportBuilder
    implements SnapshotSerializable {

    public readonly builderId: string

    public readonly createdAt: string

    public readonly policyEngine: (
        ExecutionPolicyEngine
    )

    public readonly guardrailEngine: (
        GuardrailEngine
    )

    public status: (
        ReportBuilderStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public generatedReports: number

    public generatedSections: number

    public averageLatencyMs: number

    public constructor() {

        this.builderId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.policyEngine = (
            createExecutionPolicyEngine()
        )

        this.guardrailEngine = (
            createGuardrailEngine()
        )

        this.status = (
            ReportBuilderStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.generatedReports = 0

        this.generatedSections = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            ReportBuilderStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            ReportBuilderStatus
            .FAILED
        )
    }

    public async buildReport(
        request: (
            ReportGenerationRequest
        ),
    ): Promise<
        ReportGenerationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                ReportBuilderStatus
                .ANALYZING
            )

            const policyContext = (
                createExecutionContext(
                    crypto.randomUUID(),

                    (
                        request
                        .metadata
                        ?.tenantId
                        ?? "unknown-tenant"
                    ),

                    (
                        request
                        .metadata
                        ?.organizationId
                        ?? "unknown-organization"
                    ),

                    [
                        "report_generation",
                    ],

                    [
                        (
                            `build ${request.reportType} report`
                        ),
                    ],
                )
            )

            const policyDecision = (
                await this
                .policyEngine
                .evaluate(
                    policyContext,
                )
            )

            if (
                policyDecision
                .effect
                === ExecutionPolicyEffect
                .DENY
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Execution policy denied report generation"
                        ),
                    )
                )
            }

            const guardrailResult = (
                await this
                .guardrailEngine
                .evaluate(
                    policyContext,

                    JSON.stringify(
                        request,
                    ),
                )
            )

            if (
                !guardrailResult
                .allowed
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Guardrail validation denied report generation"
                        ),
                    )
                )
            }

            this.status = (
                ReportBuilderStatus
                .BUILDING
            )

            const derivedFindings = (
                this
                .deriveFindings(
                    request.comments,
                    request.decisions,
                )
            )

            const generatedComments = (
                this
                .analyzeReviewCoverage(
                    request,
                )
            )

            const sections = (
                this
                .buildSections(
                    request,
                    derivedFindings,
                    generatedComments,
                )
            )

            const renderedReport = (
                this
                .renderReport(
                    request,
                    sections,
                    derivedFindings,
                )
            )

            this.status = (
                ReportBuilderStatus
                .VALIDATING
            )

            const criticalFindings = (
                derivedFindings.filter(
                    (
                        finding,
                    ) => {

                        return (
                            finding.severity
                            === ReviewSeverity
                            .CRITICAL
                        )
                    },
                )
            )

            const rejectedDecisions = (
                request.decisions.filter(
                    (
                        decision,
                    ) => {

                        return (
                            decision.status
                            === ReviewStatus
                            .REJECTED
                        )
                    },
                )
            )

            if (
                criticalFindings.length > 0
                || rejectedDecisions.length > 0
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Critical review findings prevent report approval"
                        ),
                    )
                )
            }

            const artifact: (
                ReviewReportArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                reportType: (
                    request
                    .reportType
                ),

                format: (
                    request
                    .format
                ),

                title: (
                    request.title
                ),

                sections,

                findings: (
                    derivedFindings
                ),

                renderedReport,

                metadata: (
                    request
                    .metadata
                    ?? {}
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        artifactId: (
                            artifact
                            .artifactId
                        ),

                        reportType: (
                            artifact
                            .reportType
                        ),

                        format: (
                            artifact
                            .format
                        ),

                        sectionCount: (
                            sections.length
                        ),

                        findingCount: (
                            derivedFindings
                            .length
                        ),

                        createdAt: (
                            artifact
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        artifactId: (
                            artifact
                            .artifactId
                        ),

                        reportType: (
                            artifact
                            .reportType
                        ),

                        format: (
                            artifact
                            .format
                        ),

                        title: (
                            artifact
                            .title
                        ),

                        sections,

                        findings: (
                            derivedFindings
                        ),

                        renderedReport,

                        metadata: (
                            artifact
                            .metadata
                        ),

                        createdAt: (
                            artifact
                            .createdAt
                        ),
                    }
                },
            }

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalExecutions += 1

            this.successfulExecutions += 1

            this.generatedReports += 1

            this.generatedSections += (
                sections.length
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
                ReportBuilderStatus
                .COMPLETED
            )

            const result: (
                ReportGenerationResult
            ) = {

                executionId: (
                    crypto.randomUUID()
                ),

                successful: true,

                artifact,

                latencyMs,

                metadata: (
                    request
                    .metadata
                    ?? {}
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        executionId: (
                            result
                            .executionId
                        ),

                        successful: true,

                        sectionCount: (
                            sections.length
                        ),

                        findingCount: (
                            derivedFindings
                            .length
                        ),

                        latencyMs,

                        createdAt: (
                            result
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            result
                            .executionId
                        ),

                        successful: true,

                        artifact: (
                            artifact
                            .serialize()
                        ),

                        latencyMs,

                        metadata: (
                            result
                            .metadata
                        ),

                        createdAt: (
                            result
                            .createdAt
                        ),
                    }
                },
            }

            return result

        } catch (error) {

            this.failedExecutions += 1

            this.fail()

            return (
                this
                .buildFailureResult(
                    startedAt,

                    (
                        error instanceof Error
                            ? error.message
                            : (
                                "Unknown report generation failure"
                            )
                    ),
                )
            )
        }
    }

    public metrics(
    ): ReportBuilderMetrics {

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

            generatedReports: (
                this
                .generatedReports
            ),

            generatedSections: (
                this
                .generatedSections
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

                    generatedReports: (
                        this
                        .generatedReports
                    ),

                    generatedSections: (
                        this
                        .generatedSections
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

                    generatedReports: (
                        this
                        .generatedReports
                    ),

                    generatedSections: (
                        this
                        .generatedSections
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

            status: (
                this.status
            ),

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

            generatedReports: (
                this
                .generatedReports
            ),

            generatedSections: (
                this
                .generatedSections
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

    private deriveFindings(
        comments: (
            ReviewComment[]
        ),
        decisions: (
            ReviewDecision[]
        ),
    ): ReportFinding[] {

        const findings: (
            ReportFinding[]
        ) = []

        for (
            const comment
            of comments
        ) {

            findings.push(
                {
                    findingId: (
                        crypto.randomUUID()
                    ),

                    severity: (
                        comment
                        .severity
                    ),

                    title: (
                        comment
                        .title
                    ),

                    summary: (
                        comment
                        .description
                    ),

                    remediation: (
                        comment
                        .recommendation
                    ),

                    metadata: {},

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                },
            )
        }

        for (
            const decision
            of decisions
        ) {

            if (
                decision.status
                === ReviewStatus
                .ESCALATED
            ) {

                findings.push(
                    {
                        findingId: (
                            crypto.randomUUID()
                        ),

                        severity: (
                            ReviewSeverity
                            .HIGH
                        ),

                        title: (
                            "Escalated review workflow detected"
                        ),

                        summary: (
                            decision
                            .rationale
                        ),

                        remediation: (
                            decision
                            .requiredActions
                            .join(
                                "; ",
                            )
                        ),

                        metadata: {},

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    },
                )
            }
        }

        return findings
    }

    private analyzeReviewCoverage(
        request: (
            ReportGenerationRequest
        ),
    ): ReviewComment[] {

        const comments: (
            ReviewComment[]
        ) = []

        if (
            request.tasks.length === 0
        ) {

            comments.push(
                createReviewComment(
                    ReviewSeverity
                    .HIGH,

                    (
                        "Missing review tasks"
                    ),

                    (
                        "No deterministic review tasks were supplied for report generation."
                    ),

                    (
                        "Provide validated review tasks before generating release evidence."
                    ),
                ),
            )
        }

        if (
            request.decisions.length === 0
        ) {

            comments.push(
                createReviewComment(
                    ReviewSeverity
                    .MEDIUM,

                    (
                        "Missing review decisions"
                    ),

                    (
                        "No review decisions were provided during report generation."
                    ),

                    (
                        "Ensure deterministic review decisions are recorded."
                    ),
                ),
            )
        }

        return comments
    }

    private buildSections(
        request: (
            ReportGenerationRequest
        ),
        findings: (
            ReportFinding[]
        ),
        generatedComments: (
            ReviewComment[]
        ),
    ): ReportSection[] {

        const sections: (
            ReportSection[]
        ) = []

        sections.push(
            this.createSection(
                (
                    "Executive Summary"
                ),

                [
                    (
                        `# ${request.title}`
                    ),
                    "",
                    (
                        `Report type: ${request.reportType}`
                    ),
                    (
                        `Task count: ${request.tasks.length}`
                    ),
                    (
                        `Finding count: ${findings.length}`
                    ),
                    (
                        `Decision count: ${request.decisions.length}`
                    ),
                ]
                .join(
                    "\n",
                ),

                1,
            ),
        )

        sections.push(
            this.createSection(
                (
                    "Review Scope"
                ),

                request.tasks
                .map(
                    (
                        task,
                    ) => {

                        return (
                            `- ${task.title} (${task.reviewType})`
                        )
                    },
                )
                .join(
                    "\n",
                ),

                2,
            ),
        )

        if (
            request
            .includeSecuritySummary
        ) {

            sections.push(
                this.createSection(
                    (
                        "Security Summary"
                    ),

                    [
                        (
                            "## Security Validation"
                        ),
                        "",
                        (
                            "- Validate deterministic authentication enforcement."
                        ),
                        (
                            "- Validate authorization boundaries."
                        ),
                        (
                            "- Preserve auditability and traceability."
                        ),
                    ]
                    .join(
                        "\n",
                    ),

                    3,
                ),
            )
        }

        if (
            request
            .includeOperationalSummary
        ) {

            sections.push(
                this.createSection(
                    (
                        "Operational Summary"
                    ),

                    [
                        (
                            "## Operational Validation"
                        ),
                        "",
                        (
                            "- Validate deployment rollback readiness."
                        ),
                        (
                            "- Validate observability instrumentation."
                        ),
                        (
                            "- Validate deterministic runtime recovery guidance."
                        ),
                    ]
                    .join(
                        "\n",
                    ),

                    4,
                ),
            )
        }

        if (
            request
            .includeComplianceSummary
        ) {

            sections.push(
                this.createSection(
                    (
                        "Compliance Summary"
                    ),

                    [
                        (
                            "## Compliance Validation"
                        ),
                        "",
                        (
                            "- Validate governance enforcement."
                        ),
                        (
                            "- Validate audit evidence traceability."
                        ),
                        (
                            "- Validate tenant isolation guarantees."
                        ),
                    ]
                    .join(
                        "\n",
                    ),

                    5,
                ),
            )
        }

        sections.push(
            this.createSection(
                (
                    "Findings"
                ),

                findings.length > 0
                    ? findings
                        .map(
                            (
                                finding,
                            ) => {

                                return (
                                    `- [${finding.severity}] ${finding.title}: ${finding.summary}`
                                )
                            },
                        )
                        .join(
                            "\n",
                        )
                    : (
                        "No deterministic findings detected."
                    ),

                6,
            ),
        )

        sections.push(
            this.createSection(
                (
                    "Audit Notes"
                ),

                generatedComments.length > 0
                    ? generatedComments
                        .map(
                            (
                                comment,
                            ) => {

                                return (
                                    `- [${comment.severity}] ${comment.title}`
                                )
                            },
                        )
                        .join(
                            "\n",
                        )
                    : (
                        "Operational audit validation completed successfully."
                    ),

                7,
            ),
        )

        return sections
    }

    private renderReport(
        request: (
            ReportGenerationRequest
        ),
        sections: (
            ReportSection[]
        ),
        findings: (
            ReportFinding[]
        ),
    ): string {

        switch (
            request.format
        ) {

            case (
                ReportFormat
                .JSON
            ):

                return JSON.stringify(
                    {
                        title: (
                            request.title
                        ),

                        reportType: (
                            request
                            .reportType
                        ),

                        sections,

                        findings,
                    },

                    null,

                    2,
                )

            case (
                ReportFormat
                .HTML
            ):

                return [
                    "<html>",
                    "<body>",
                    (
                        `<h1>${request.title}</h1>`
                    ),
                    ...sections.map(
                        (
                            section,
                        ) => {

                            return (
                                `<section><h2>${section.title}</h2><pre>${section.content}</pre></section>`
                            )
                        },
                    ),
                    "</body>",
                    "</html>",
                ]
                .join(
                    "\n",
                )

            case (
                ReportFormat
                .TEXT
            ):

                return sections
                    .map(
                        (
                            section,
                        ) => {

                            return (
                                `${section.title}\n${section.content}`
                            )
                        },
                    )
                    .join(
                        "\n\n",
                    )

            default:

                return [
                    (
                        `# ${request.title}`
                    ),
                    "",
                    ...sections.map(
                        (
                            section,
                        ) => {

                            return (
                                section.content
                            )
                        },
                    ),
                ]
                .join(
                    "\n\n",
                )
        }
    }

    private createSection(
        title: string,
        content: string,
        order: number,
    ): ReportSection {

        return {
            sectionId: (
                crypto.randomUUID()
            ),

            title,

            content,

            order,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    private buildFailureResult(
        startedAt: number,
        message: string,
    ): ReportGenerationResult {

        return {
            executionId: (
                crypto.randomUUID()
            ),

            successful: false,

            latencyMs: (
                performance.now()
                - startedAt
            ),

            metadata: {
                error: message,
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful: false,

                    error: message,

                    latencyMs: (
                        performance.now()
                        - startedAt
                    ),
                }
            },

            serialize: () => {

                return {
                    successful: false,

                    error: message,

                    latencyMs: (
                        performance.now()
                        - startedAt
                    ),
                }
            },
        }
    }
}


export function createReportBuilder(
): ReportBuilder {

    const builder = (
        new ReportBuilder()
    )

    builder.activate()

    return builder