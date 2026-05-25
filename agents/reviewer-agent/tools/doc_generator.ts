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
    ReviewArtifact,
    ReviewComment,
    ReviewSeverity,
    createReviewComment,
} from "../types.js"


export enum DocumentationType {

    README = "readme",

    API_REFERENCE = (
        "api_reference"
    ),

    ARCHITECTURE = (
        "architecture"
    ),

    RUNBOOK = "runbook",

    CHANGELOG = "changelog",

    CONTRIBUTING = (
        "contributing"
    ),
}


export enum DocumentationGenerationStatus {

    PENDING = "pending",

    ACTIVE = "active",

    ANALYZING = "analyzing",

    GENERATING = "generating",

    VALIDATING = "validating",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum DocumentationRisk {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface DocumentationSection {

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


export interface DocumentationGenerationRequest {

    documentationType: (
        DocumentationType
    )

    title: string

    artifacts: (
        ReviewArtifact[]
    )

    comments?: (
        ReviewComment[]
    )

    includeSecuritySection?: boolean

    includeObservabilitySection?: boolean

    includeDeploymentSection?: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface DocumentationArtifact
    extends SnapshotSerializable {

    artifactId: string

    documentationType: (
        DocumentationType
    )

    title: string

    sections: (
        DocumentationSection[]
    )

    generatedContent: string

    comments: (
        ReviewComment[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DocumentationGenerationResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    artifact?: (
        DocumentationArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DocumentationGeneratorMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    generatedDocuments: number

    generatedSections: number

    averageLatencyMs: number
}


export class DocumentationGenerator
    implements SnapshotSerializable {

    public readonly generatorId: string

    public readonly createdAt: string

    public readonly policyEngine: (
        ExecutionPolicyEngine
    )

    public readonly guardrailEngine: (
        GuardrailEngine
    )

    public status: (
        DocumentationGenerationStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public generatedDocuments: number

    public generatedSections: number

    public averageLatencyMs: number

    public constructor() {

        this.generatorId = (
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
            DocumentationGenerationStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.generatedDocuments = 0

        this.generatedSections = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            DocumentationGenerationStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            DocumentationGenerationStatus
            .FAILED
        )
    }

    public async generateDocumentation(
        request: (
            DocumentationGenerationRequest
        ),
    ): Promise<
        DocumentationGenerationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                DocumentationGenerationStatus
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
                        "documentation",
                    ],

                    [
                        (
                            `generate ${request.documentationType}`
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
                            "Execution policy denied documentation generation"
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
                            "Guardrail validation denied documentation generation"
                        ),
                    )
                )
            }

            this.status = (
                DocumentationGenerationStatus
                .GENERATING
            )

            const generatedComments = (
                this
                .analyzeArtifacts(
                    request.artifacts,
                )
            )

            const sections = (
                this
                .buildSections(
                    request,
                    generatedComments,
                )
            )

            const generatedContent = (
                this
                .renderMarkdown(
                    request.title,
                    sections,
                )
            )

            this.status = (
                DocumentationGenerationStatus
                .VALIDATING
            )

            const criticalComments = (
                generatedComments.filter(
                    (
                        comment,
                    ) => {

                        return (
                            comment.severity
                            === ReviewSeverity
                            .CRITICAL
                        )
                    },
                )
            )

            if (
                criticalComments.length > 0
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Critical documentation validation findings detected"
                        ),
                    )
                )
            }

            const artifact: (
                DocumentationArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                documentationType: (
                    request
                    .documentationType
                ),

                title: (
                    request.title
                ),

                sections,

                generatedContent,

                comments: [
                    ...(
                        request
                        .comments
                        ?? []
                    ),

                    ...generatedComments,
                ],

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

                        documentationType: (
                            artifact
                            .documentationType
                        ),

                        sectionCount: (
                            sections.length
                        ),

                        commentCount: (
                            artifact
                            .comments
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

                        documentationType: (
                            artifact
                            .documentationType
                        ),

                        title: (
                            artifact
                            .title
                        ),

                        sections,

                        generatedContent,

                        comments: (
                            artifact
                            .comments
                            .map(
                                (
                                    comment,
                                ) => {

                                    return (
                                        comment
                                        .serialize()
                                    )
                                },
                            )
                        ),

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

            this.generatedDocuments += 1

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
                DocumentationGenerationStatus
                .COMPLETED
            )

            const result: (
                DocumentationGenerationResult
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

                        commentCount: (
                            artifact
                            .comments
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
                                "Unknown documentation generation failure"
                            )
                    ),
                )
            )
        }
    }

    public metrics(
    ): DocumentationGeneratorMetrics {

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

            generatedDocuments: (
                this
                .generatedDocuments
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

                    generatedDocuments: (
                        this
                        .generatedDocuments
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

                    generatedDocuments: (
                        this
                        .generatedDocuments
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
            generatorId: (
                this.generatorId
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

            generatedDocuments: (
                this
                .generatedDocuments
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

    private analyzeArtifacts(
        artifacts: (
            ReviewArtifact[]
        ),
    ): ReviewComment[] {

        const comments: (
            ReviewComment[]
        ) = []

        for (
            const artifact
            of artifacts
        ) {

            if (
                artifact.path.includes(
                    ".env",
                )
            ) {

                comments.push(
                    createReviewComment(
                        ReviewSeverity
                        .HIGH,

                        (
                            "Sensitive configuration exposure risk"
                        ),

                        (
                            "Environment configuration artifact detected during documentation analysis."
                        ),

                        (
                            "Validate secret redaction before documentation publication."
                        ),

                        artifact.path,
                    ),
                )
            }

            if (
                artifact.path.includes(
                    "prod",
                )
            ) {

                comments.push(
                    createReviewComment(
                        ReviewSeverity
                        .MEDIUM,

                        (
                            "Production deployment guidance validation required"
                        ),

                        (
                            "Production infrastructure artifact detected during documentation analysis."
                        ),

                        (
                            "Validate deployment and rollback documentation accuracy."
                        ),

                        artifact.path,
                    ),
                )
            }
        }

        return comments
    }

    private buildSections(
        request: (
            DocumentationGenerationRequest
        ),
        comments: (
            ReviewComment[]
        ),
    ): DocumentationSection[] {

        const sections: (
            DocumentationSection[]
        ) = []

        sections.push(
            this.createSection(
                "Overview",

                [
                    (
                        `# ${request.title}`
                    ),
                    "",
                    (
                        "Deterministic documentation generated by the AutoCTO Reviewer Agent."
                    ),
                    "",
                    (
                        `Documentation type: ${request.documentationType}`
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
                "Artifacts",

                request
                .artifacts
                .map(
                    (
                        artifact,
                    ) => {

                        return (
                            `- ${artifact.name} (${artifact.artifactType})`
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
            .includeSecuritySection
        ) {

            sections.push(
                this.createSection(
                    "Security",

                    [
                        (
                            "## Security Considerations"
                        ),
                        "",
                        (
                            "- Validate secret management boundaries."
                        ),
                        (
                            "- Avoid plaintext credential persistence."
                        ),
                        (
                            "- Preserve deterministic auditability."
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
            .includeDeploymentSection
        ) {

            sections.push(
                this.createSection(
                    "Deployment",

                    [
                        (
                            "## Deployment Guidance"
                        ),
                        "",
                        (
                            "- Validate rollback readiness before deployment."
                        ),
                        (
                            "- Validate observability instrumentation."
                        ),
                        (
                            "- Preserve immutable deployment artifacts."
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
            .includeObservabilitySection
        ) {

            sections.push(
                this.createSection(
                    "Observability",

                    [
                        (
                            "## Observability"
                        ),
                        "",
                        (
                            "- Enable structured logging."
                        ),
                        (
                            "- Preserve distributed tracing support."
                        ),
                        (
                            "- Validate operational metrics ingestion."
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
                "Review Findings",

                comments.length > 0
                    ? comments
                        .map(
                            (
                                comment,
                            ) => {

                                return (
                                    `- [${comment.severity}] ${comment.title}: ${comment.recommendation}`
                                )
                            },
                        )
                        .join(
                            "\n",
                        )
                    : (
                        "No deterministic documentation review findings detected."
                    ),

                6,
            ),
        )

        return sections
    }

    private renderMarkdown(
        title: string,
        sections: (
            DocumentationSection[]
        ),
    ): string {

        return [
            (
                `# ${title}`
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

    private createSection(
        title: string,
        content: string,
        order: number,
    ): DocumentationSection {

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
    ): DocumentationGenerationResult {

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


export function createDocumentationGenerator(
): DocumentationGenerator {

    const generator = (
        new DocumentationGenerator()
    )

    generator.activate()

    return generator
}