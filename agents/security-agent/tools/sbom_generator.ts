import crypto from "node:crypto"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    SecurityArtifact,
    SecurityArtifactType,
    SecuritySeverity,
    SecurityTask,
    createSecurityArtifact,
    createSecurityFinding,
    SecurityFinding,
} from "../types.js"


export enum SbomGeneratorStatus {

    PENDING = "pending",

    ACTIVE = "active",

    GENERATING = "generating",

    VALIDATING = "validating",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum SbomFormat {

    CYCLONEDX = "cyclonedx",

    SPDX = "spdx",

    AUTOCTO_JSON = (
        "autocto_json"
    ),
}


export enum SbomComponentType {

    APPLICATION = "application",

    LIBRARY = "library",

    CONTAINER = "container",

    OPERATING_SYSTEM = (
        "operating_system"
    ),

    FRAMEWORK = "framework",

    TOOL = "tool",
}


export enum SbomRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface SbomComponent {

    componentId: string

    name: string

    version: string

    type: (
        SbomComponentType
    )

    ecosystem: string

    supplier?: string

    license?: string

    checksum?: string

    purl?: string

    dependencies: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SbomIssue {

    issueId: string

    severity: (
        SbomRiskLevel
    )

    title: string

    description: string

    affectedComponent?: string

    remediation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SbomGenerationRequest {

    task: SecurityTask

    projectName: string

    projectVersion: string

    format: (
        SbomFormat
    )

    components: (
        SbomComponent[]
    )

    metadata?: Record<
        string,
        string
    >
}


export interface SbomDocument
    extends SnapshotSerializable {

    documentId: string

    format: (
        SbomFormat
    )

    projectName: string

    projectVersion: string

    components: (
        SbomComponent[]
    )

    generatedBy: string

    generatedAt: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SbomGenerationArtifact
    extends SnapshotSerializable {

    artifactId: string

    sbom: (
        SbomDocument
    )

    findings: (
        SecurityFinding[]
    )

    issues: (
        SbomIssue[]
    )

    securityArtifact: (
        SecurityArtifact
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SbomGenerationResult
    extends SnapshotSerializable {

    generationId: string

    successful: boolean

    artifact?: (
        SbomGenerationArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SbomGeneratorMetrics
    extends SnapshotSerializable {

    totalGenerations: number

    successfulGenerations: number

    failedGenerations: number

    generatedComponents: number

    averageLatencyMs: number
}


export class SbomGenerator
    implements SnapshotSerializable {

    public readonly generatorId: string

    public readonly createdAt: string

    public status: (
        SbomGeneratorStatus
    )

    public totalGenerations: number

    public successfulGenerations: number

    public failedGenerations: number

    public generatedComponents: number

    public averageLatencyMs: number

    public constructor() {

        this.generatorId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            SbomGeneratorStatus
            .PENDING
        )

        this.totalGenerations = 0

        this.successfulGenerations = 0

        this.failedGenerations = 0

        this.generatedComponents = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            SbomGeneratorStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            SbomGeneratorStatus
            .FAILED
        )
    }

    public async generateSbom(
        request: (
            SbomGenerationRequest
        ),
    ): Promise<
        SbomGenerationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                SbomGeneratorStatus
                .GENERATING
            )

            const issues = (
                this
                .validateComponents(
                    request
                    .components,
                )
            )

            const findings: (
                SecurityFinding[]
            ) = []

            for (
                const issue
                of issues
            ) {

                findings.push(
                    createSecurityFinding(
                        request.task
                        .taskId,

                        this
                        .mapSeverity(
                            issue
                            .severity,
                        ),

                        issue.title,

                        issue.description,

                        issue
                            .affectedComponent
                            ? [
                                issue
                                .affectedComponent,
                            ]
                            : [],

                        issue
                        .remediation,
                    ),
                )
            }

            const sbom: (
                SbomDocument
            ) = {

                documentId: (
                    crypto.randomUUID()
                ),

                format: (
                    request
                    .format
                ),

                projectName: (
                    request
                    .projectName
                ),

                projectVersion: (
                    request
                    .projectVersion
                ),

                components: (
                    request
                    .components
                ),

                generatedBy: (
                    "AutoCTO Security Agent"
                ),

                generatedAt: (
                    new Date()
                    .toISOString()
                ),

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
                        documentId: (
                            sbom
                            .documentId
                        ),

                        format: (
                            request
                            .format
                        ),

                        componentCount: (
                            request
                            .components
                            .length
                        ),

                        generatedAt: (
                            sbom
                            .generatedAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        documentId: (
                            sbom
                            .documentId
                        ),

                        format: (
                            request
                            .format
                        ),

                        projectName: (
                            request
                            .projectName
                        ),

                        projectVersion: (
                            request
                            .projectVersion
                        ),

                        components: (
                            request
                            .components
                        ),

                        generatedBy: (
                            sbom
                            .generatedBy
                        ),

                        generatedAt: (
                            sbom
                            .generatedAt
                        ),

                        metadata: (
                            sbom
                            .metadata
                        ),

                        createdAt: (
                            sbom
                            .createdAt
                        ),
                    }
                },
            }

            const checksum = (
                this
                .calculateChecksum(
                    JSON.stringify(
                        sbom
                        .serialize(),
                    ),
                )
            )

            const securityArtifact = (
                createSecurityArtifact(
                    request.task
                    .taskId,

                    SecurityArtifactType
                    .COMPLIANCE_EVIDENCE,

                    (
                        `SBOM ${request.projectName}`
                    ),

                    (
                        `Generated ${request.format} SBOM for ${request.projectName}`
                    ),

                    checksum,

                    {
                        format: (
                            request
                            .format
                        ),

                        componentCount: String(
                            request
                            .components
                            .length,
                        ),
                    },
                )
            )

            const successful = (
                issues.length
                === 0
            )

            const artifact: (
                SbomGenerationArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                sbom,

                findings,

                issues,

                securityArtifact,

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

                        componentCount: (
                            request
                            .components
                            .length
                        ),

                        findingCount: (
                            findings
                            .length
                        ),

                        issueCount: (
                            issues.length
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

                        sbom: (
                            sbom
                            .serialize()
                        ),

                        findings: (
                            findings
                            .map(
                                (
                                    finding,
                                ) => {

                                    return (
                                        finding
                                        .serialize()
                                    )
                                },
                            )
                        ),

                        issues,

                        securityArtifact: (
                            securityArtifact
                            .serialize()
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

            this.totalGenerations += 1

            this.generatedComponents += (
                request
                .components
                .length
            )

            if (
                successful
            ) {

                this
                    .successfulGenerations += 1

                this.status = (
                    SbomGeneratorStatus
                    .COMPLETED
                )

            } else {

                this
                    .failedGenerations += 1

                this.status = (
                    SbomGeneratorStatus
                    .DEGRADED
                )
            }

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            const result: (
                SbomGenerationResult
            ) = {

                generationId: (
                    crypto.randomUUID()
                ),

                successful,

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
                        generationId: (
                            result
                            .generationId
                        ),

                        successful,

                        componentCount: (
                            request
                            .components
                            .length
                        ),

                        issueCount: (
                            issues.length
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
                        generationId: (
                            result
                            .generationId
                        ),

                        successful,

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

            this.failedGenerations += 1

            this.fail()

            return {
                generationId: (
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
                            : (
                                "Unknown SBOM generation failure"
                            ),
                },

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        successful: false,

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
                                    : (
                                        "Unknown SBOM generation failure"
                                    ),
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

    public createComponent(
        name: string,
        version: string,
        type: (
            SbomComponentType
        ),
        ecosystem: string,
        dependencies?: string[],
    ): SbomComponent {

        return {
            componentId: (
                crypto.randomUUID()
            ),

            name,

            version,

            type,

            ecosystem,

            dependencies: (
                dependencies
                ?? []
            ),

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    public metrics(
    ): SbomGeneratorMetrics {

        return {
            totalGenerations: (
                this
                .totalGenerations
            ),

            successfulGenerations: (
                this
                .successfulGenerations
            ),

            failedGenerations: (
                this
                .failedGenerations
            ),

            generatedComponents: (
                this
                .generatedComponents
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalGenerations: (
                        this
                        .totalGenerations
                    ),

                    successfulGenerations: (
                        this
                        .successfulGenerations
                    ),

                    failedGenerations: (
                        this
                        .failedGenerations
                    ),

                    generatedComponents: (
                        this
                        .generatedComponents
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalGenerations: (
                        this
                        .totalGenerations
                    ),

                    successfulGenerations: (
                        this
                        .successfulGenerations
                    ),

                    failedGenerations: (
                        this
                        .failedGenerations
                    ),

                    generatedComponents: (
                        this
                        .generatedComponents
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

            totalGenerations: (
                this
                .totalGenerations
            ),

            successfulGenerations: (
                this
                .successfulGenerations
            ),

            failedGenerations: (
                this
                .failedGenerations
            ),

            generatedComponents: (
                this
                .generatedComponents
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

    private validateComponents(
        components: (
            SbomComponent[]
        ),
    ): SbomIssue[] {

        const issues: (
            SbomIssue[]
        ) = []

        for (
            const component
            of components
        ) {

            if (
                component.version
                .includes(
                    "latest",
                )
                || component.version
                .includes(
                    "*",
                )
            ) {

                issues.push(
                    this.createIssue(
                        SbomRiskLevel
                        .MEDIUM,

                        (
                            "Unpinned component version detected"
                        ),

                        (
                            `Component ${component.name} uses a non-deterministic version`
                        ),

                        component.name,

                        (
                            "Pin component versions to immutable deterministic releases"
                        ),
                    ),
                )
            }

            if (
                !component.license
            ) {

                issues.push(
                    this.createIssue(
                        SbomRiskLevel
                        .LOW,

                        (
                            "Missing component license metadata"
                        ),

                        (
                            `Component ${component.name} is missing license attribution`
                        ),

                        component.name,

                        (
                            "Provide deterministic license metadata for compliance validation"
                        ),
                    ),
                )
            }

            if (
                component.dependencies
                .length > 50
            ) {

                issues.push(
                    this.createIssue(
                        SbomRiskLevel
                        .HIGH,

                        (
                            "Excessive dependency fan-out detected"
                        ),

                        (
                            `Component ${component.name} exceeds deterministic dependency boundaries`
                        ),

                        component.name,

                        (
                            "Reduce dependency surface area and validate transitive risk"
                        ),
                    ),
                )
            }
        }

        return issues
    }

    private createIssue(
        severity: (
            SbomRiskLevel
        ),
        title: string,
        description: string,
        affectedComponent: string,
        remediation: string,
    ): SbomIssue {

        return {
            issueId: (
                crypto.randomUUID()
            ),

            severity,

            title,

            description,

            affectedComponent,

            remediation,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    private calculateChecksum(
        value: string,
    ): string {

        return crypto
            .createHash(
                "sha256",
            )
            .update(
                value,
            )
            .digest(
                "hex",
            )
    }

    private mapSeverity(
        severity: (
            SbomRiskLevel
        ),
    ): SecuritySeverity {

        switch (
            severity
        ) {

            case (
                SbomRiskLevel
                .LOW
            ):

                return (
                    SecuritySeverity
                    .LOW
                )

            case (
                SbomRiskLevel
                .MEDIUM
            ):

                return (
                    SecuritySeverity
                    .MEDIUM
                )

            case (
                SbomRiskLevel
                .HIGH
            ):

                return (
                    SecuritySeverity
                    .HIGH
                )

            default:

                return (
                    SecuritySeverity
                    .CRITICAL
                )
        }
    }
}


export function createSbomGenerator(
): SbomGenerator {

    const generator = (
        new SbomGenerator()
    )

    generator.activate()

    return generator
}