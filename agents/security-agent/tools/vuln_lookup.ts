import crypto from "node:crypto"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    SecurityFinding,
    SecuritySeverity,
    SecurityTask,
    createSecurityFinding,
} from "../types.js"


export enum VulnerabilityLookupStatus {

    PENDING = "pending",

    ACTIVE = "active",

    QUERYING = "querying",

    VALIDATING = "validating",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum VulnerabilitySource {

    NVD = "nvd",

    GITHUB_ADVISORY = (
        "github_advisory"
    ),

    OSV = "osv",

    INTERNAL_INTELLIGENCE = (
        "internal_intelligence"
    ),
}


export enum VulnerabilitySeverity {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export enum VulnerabilityStatus {

    OPEN = "open",

    PATCHED = "patched",

    MITIGATED = "mitigated",

    REJECTED = "rejected",

    UNKNOWN = "unknown",
}


export interface VulnerabilityPackage {

    ecosystem: string

    name: string

    version: string

    metadata: Record<
        string,
        string
    >
}


export interface VulnerabilityRecord
    extends SnapshotSerializable {

    vulnerabilityId: string

    source: (
        VulnerabilitySource
    )

    externalId: string

    package: (
        VulnerabilityPackage
    )

    severity: (
        VulnerabilitySeverity
    )

    status: (
        VulnerabilityStatus
    )

    summary: string

    remediation: string

    references: string[]

    cvssScore: number

    exploitAvailable: boolean

    publishedAt: string

    createdAt: string
}


export interface VulnerabilityLookupIssue {

    issueId: string

    severity: (
        VulnerabilitySeverity
    )

    title: string

    description: string

    remediation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface VulnerabilityLookupRequest {

    task: SecurityTask

    packages: (
        VulnerabilityPackage[]
    )

    sources?: (
        VulnerabilitySource[]
    )

    includePatched?: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface VulnerabilityLookupArtifact
    extends SnapshotSerializable {

    artifactId: string

    taskId: string

    records: (
        VulnerabilityRecord[]
    )

    findings: (
        SecurityFinding[]
    )

    issues: (
        VulnerabilityLookupIssue[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface VulnerabilityLookupResult
    extends SnapshotSerializable {

    lookupId: string

    successful: boolean

    artifact?: (
        VulnerabilityLookupArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface VulnerabilityLookupMetrics
    extends SnapshotSerializable {

    totalLookups: number

    successfulLookups: number

    failedLookups: number

    vulnerabilitiesDetected: number

    averageLatencyMs: number
}


export class VulnerabilityLookupService
    implements SnapshotSerializable {

    public readonly serviceId: string

    public readonly createdAt: string

    public status: (
        VulnerabilityLookupStatus
    )

    public totalLookups: number

    public successfulLookups: number

    public failedLookups: number

    public vulnerabilitiesDetected: number

    public averageLatencyMs: number

    public constructor() {

        this.serviceId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            VulnerabilityLookupStatus
            .PENDING
        )

        this.totalLookups = 0

        this.successfulLookups = 0

        this.failedLookups = 0

        this.vulnerabilitiesDetected = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            VulnerabilityLookupStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            VulnerabilityLookupStatus
            .FAILED
        )
    }

    public async lookupVulnerabilities(
        request: (
            VulnerabilityLookupRequest
        ),
    ): Promise<
        VulnerabilityLookupResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                VulnerabilityLookupStatus
                .QUERYING
            )

            const records: (
                VulnerabilityRecord[]
            ) = []

            const findings: (
                SecurityFinding[]
            ) = []

            const issues: (
                VulnerabilityLookupIssue[]
            ) = []

            for (
                const targetPackage
                of request.packages
            ) {

                const packageRecords = (
                    this
                    .queryPackage(
                        targetPackage,
                        request,
                    )
                )

                records.push(
                    ...packageRecords,
                )
            }

            for (
                const record
                of records
            ) {

                findings.push(
                    createSecurityFinding(
                        request.task
                        .taskId,

                        this
                        .mapSeverity(
                            record
                            .severity,
                        ),

                        (
                            `Detected vulnerability ${record.externalId}`
                        ),

                        record.summary,

                        [
                            `${record.package.name}@${record.package.version}`,
                        ],

                        record.remediation,
                    ),
                )
            }

            issues.push(
                ...this
                    .validateRecords(
                        records,
                    ),
            )

            const successful = (
                issues.length
                === 0
            )

            const artifact: (
                VulnerabilityLookupArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                taskId: (
                    request.task
                    .taskId
                ),

                records,

                findings,

                issues,

                metadata: (
                    request.metadata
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

                        taskId: (
                            request.task
                            .taskId
                        ),

                        recordCount: (
                            records.length
                        ),

                        findingCount: (
                            findings.length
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

                        taskId: (
                            request.task
                            .taskId
                        ),

                        records: (
                            records.map(
                                (
                                    record,
                                ) => {

                                    return (
                                        record
                                        .serialize()
                                    )
                                },
                            )
                        ),

                        findings: (
                            findings.map(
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

            this.totalLookups += 1

            this.vulnerabilitiesDetected += (
                records.length
            )

            if (
                successful
            ) {

                this
                    .successfulLookups += 1

                this.status = (
                    VulnerabilityLookupStatus
                    .COMPLETED
                )

            } else {

                this
                    .failedLookups += 1

                this.status = (
                    VulnerabilityLookupStatus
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
                VulnerabilityLookupResult
            ) = {

                lookupId: (
                    crypto.randomUUID()
                ),

                successful,

                artifact,

                latencyMs,

                metadata: (
                    request.metadata
                    ?? {}
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        lookupId: (
                            result
                            .lookupId
                        ),

                        successful,

                        vulnerabilityCount: (
                            records.length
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
                        lookupId: (
                            result
                            .lookupId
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

            this.failedLookups += 1

            this.fail()

            return {
                lookupId: (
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
                                "Unknown vulnerability lookup failure"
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
                                        "Unknown vulnerability lookup failure"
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

    public metrics(
    ): VulnerabilityLookupMetrics {

        return {
            totalLookups: (
                this
                .totalLookups
            ),

            successfulLookups: (
                this
                .successfulLookups
            ),

            failedLookups: (
                this
                .failedLookups
            ),

            vulnerabilitiesDetected: (
                this
                .vulnerabilitiesDetected
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalLookups: (
                        this
                        .totalLookups
                    ),

                    successfulLookups: (
                        this
                        .successfulLookups
                    ),

                    failedLookups: (
                        this
                        .failedLookups
                    ),

                    vulnerabilitiesDetected: (
                        this
                        .vulnerabilitiesDetected
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalLookups: (
                        this
                        .totalLookups
                    ),

                    successfulLookups: (
                        this
                        .successfulLookups
                    ),

                    failedLookups: (
                        this
                        .failedLookups
                    ),

                    vulnerabilitiesDetected: (
                        this
                        .vulnerabilitiesDetected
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
            serviceId: (
                this.serviceId
            ),

            status: (
                this.status
            ),

            totalLookups: (
                this
                .totalLookups
            ),

            successfulLookups: (
                this
                .successfulLookups
            ),

            failedLookups: (
                this
                .failedLookups
            ),

            vulnerabilitiesDetected: (
                this
                .vulnerabilitiesDetected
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

    private queryPackage(
        targetPackage: (
            VulnerabilityPackage
        ),
        request: (
            VulnerabilityLookupRequest
        ),
    ): VulnerabilityRecord[] {

        const records: (
            VulnerabilityRecord[]
        ) = []

        const normalizedName = (
            targetPackage
            .name
            .toLowerCase()
        )

        if (
            normalizedName.includes(
                "lodash",
            )
            || normalizedName.includes(
                "requests",
            )
            || normalizedName.includes(
                "minimist",
            )
        ) {

            records.push(
                this.createRecord(
                    targetPackage,

                    (
                        request
                        .sources?.[0]
                        ?? VulnerabilitySource
                        .OSV
                    ),

                    "CVE-2024-0001",

                    VulnerabilitySeverity
                    .HIGH,

                    VulnerabilityStatus
                    .OPEN,

                    (
                        "Detected package with known unsafe prototype pollution or dependency injection risk."
                    ),

                    (
                        "Upgrade dependency to a validated patched immutable version."
                    ),

                    8.8,

                    true,
                ),
            )
        }

        if (
            targetPackage.version
            .includes(
                "latest",
            )
            || targetPackage.version
            .includes(
                "*",
            )
        ) {

            records.push(
                this.createRecord(
                    targetPackage,

                    VulnerabilitySource
                    .INTERNAL_INTELLIGENCE,

                    "AUTOCTO-UNPINNED-001",

                    VulnerabilitySeverity
                    .MEDIUM,

                    VulnerabilityStatus
                    .UNKNOWN,

                    (
                        "Unpinned dependency version detected."
                    ),

                    (
                        "Pin dependency versions to deterministic immutable releases."
                    ),

                    5.5,

                    false,
                ),
            )
        }

        return records
    }

    private validateRecords(
        records: (
            VulnerabilityRecord[]
        ),
    ): VulnerabilityLookupIssue[] {

        const issues: (
            VulnerabilityLookupIssue[]
        ) = []

        for (
            const record
            of records
        ) {

            if (
                record.cvssScore >= 9
            ) {

                issues.push(
                    this.createIssue(
                        VulnerabilitySeverity
                        .CRITICAL,

                        (
                            "Critical vulnerability detected"
                        ),

                        (
                            `Critical vulnerability ${record.externalId} requires immediate remediation`
                        ),

                        (
                            "Block deployment and apply patched dependency version"
                        ),
                    ),
                )
            }

            if (
                record.exploitAvailable
            ) {

                issues.push(
                    this.createIssue(
                        VulnerabilitySeverity
                        .HIGH,

                        (
                            "Public exploit availability detected"
                        ),

                        (
                            `Exploit availability confirmed for ${record.externalId}`
                        ),

                        (
                            "Prioritize emergency remediation and execution isolation"
                        ),
                    ),
                )
            }
        }

        return issues
    }

    private createRecord(
        targetPackage: (
            VulnerabilityPackage
        ),
        source: (
            VulnerabilitySource
        ),
        externalId: string,
        severity: (
            VulnerabilitySeverity
        ),
        status: (
            VulnerabilityStatus
        ),
        summary: string,
        remediation: string,
        cvssScore: number,
        exploitAvailable: boolean,
    ): VulnerabilityRecord {

        const createdAt = (
            new Date()
            .toISOString()
        )

        const vulnerabilityId = (
            crypto.randomUUID()
        )

        return {

            vulnerabilityId,

            source,

            externalId,

            package: (
                targetPackage
            ),

            severity,

            status,

            summary,

            remediation,

            references: [
                (
                    `https://security.autocto.internal/advisories/${externalId}`
                ),
            ],

            cvssScore,

            exploitAvailable,

            publishedAt: (
                new Date()
                .toISOString()
            ),

            createdAt,

            snapshot: () => {

                return {
                    vulnerabilityId,

                    externalId,

                    package: (
                        `${targetPackage.name}@${targetPackage.version}`
                    ),

                    severity,

                    cvssScore,

                    exploitAvailable,

                    createdAt,
                }
            },

            serialize: () => {

                return {
                    vulnerabilityId,

                    source,

                    externalId,

                    package: (
                        targetPackage
                    ),

                    severity,

                    status,

                    summary,

                    remediation,

                    references: [
                        (
                            `https://security.autocto.internal/advisories/${externalId}`
                        ),
                    ],

                    cvssScore,

                    exploitAvailable,

                    publishedAt: (
                        new Date()
                        .toISOString()
                    ),

                    createdAt,
                }
            },
        }
    }

    private createIssue(
        severity: (
            VulnerabilitySeverity
        ),
        title: string,
        description: string,
        remediation: string,
    ): VulnerabilityLookupIssue {

        return {
            issueId: (
                crypto.randomUUID()
            ),

            severity,

            title,

            description,

            remediation,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    private mapSeverity(
        severity: (
            VulnerabilitySeverity
        ),
    ): SecuritySeverity {

        switch (
            severity
        ) {

            case (
                VulnerabilitySeverity
                .LOW
            ):

                return (
                    SecuritySeverity
                    .LOW
                )

            case (
                VulnerabilitySeverity
                .MEDIUM
            ):

                return (
                    SecuritySeverity
                    .MEDIUM
                )

            case (
                VulnerabilitySeverity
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


export function createVulnerabilityLookupService(
): VulnerabilityLookupService {

    const service = (
        new VulnerabilityLookupService()
    )

    service.activate()

    return service
}