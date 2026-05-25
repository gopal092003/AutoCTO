import crypto from "node:crypto"
import path from "node:path"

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


export enum ScannerStatus {

    PENDING = "pending",

    ACTIVE = "active",

    SCANNING = "scanning",

    VALIDATING = "validating",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum ScannerEngineType {

    SEMGREP = "semgrep",

    SECRET_SCANNER = (
        "secret_scanner"
    ),

    DEPENDENCY_AUDITOR = (
        "dependency_auditor"
    ),

    POLICY_SCANNER = (
        "policy_scanner"
    ),

    INFRASTRUCTURE_SCANNER = (
        "infrastructure_scanner"
    ),
}


export enum ScanTargetType {

    SOURCE_CODE = "source_code",

    REPOSITORY = "repository",

    DEPENDENCY_MANIFEST = (
        "dependency_manifest"
    ),

    CONTAINER = "container",

    INFRASTRUCTURE = (
        "infrastructure"
    ),

    CONFIGURATION = (
        "configuration"
    ),
}


export enum ScannerRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface ScanTarget {

    targetId: string

    targetType: (
        ScanTargetType
    )

    path: string

    recursive: boolean

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ScanIssue {

    issueId: string

    severity: (
        ScannerRiskLevel
    )

    title: string

    description: string

    affectedPath: string

    remediation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ScanRequest {

    task: SecurityTask

    engine: (
        ScannerEngineType
    )

    targets: (
        ScanTarget[]
    )

    metadata?: Record<
        string,
        string
    >
}


export interface ScanArtifact
    extends SnapshotSerializable {

    artifactId: string

    engine: (
        ScannerEngineType
    )

    scannedTargets: (
        ScanTarget[]
    )

    issues: (
        ScanIssue[]
    )

    findings: (
        SecurityFinding[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ScanResult
    extends SnapshotSerializable {

    scanId: string

    successful: boolean

    artifact?: (
        ScanArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ScannerMetrics
    extends SnapshotSerializable {

    totalScans: number

    successfulScans: number

    failedScans: number

    findingsDetected: number

    averageLatencyMs: number
}


export class SecurityScannerTools
    implements SnapshotSerializable {

    public readonly scannerId: string

    public readonly createdAt: string

    public status: (
        ScannerStatus
    )

    public totalScans: number

    public successfulScans: number

    public failedScans: number

    public findingsDetected: number

    public averageLatencyMs: number

    public constructor() {

        this.scannerId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            ScannerStatus
            .PENDING
        )

        this.totalScans = 0

        this.successfulScans = 0

        this.failedScans = 0

        this.findingsDetected = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            ScannerStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            ScannerStatus
            .FAILED
        )
    }

    public async executeScan(
        request: ScanRequest,
    ): Promise<
        ScanResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                ScannerStatus
                .SCANNING
            )

            const issues: (
                ScanIssue[]
            ) = []

            const findings: (
                SecurityFinding[]
            ) = []

            for (
                const target
                of request.targets
            ) {

                issues.push(
                    ...this
                        .scanTarget(
                            request,
                            target,
                        ),
                )
            }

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
                            issue.severity,
                        ),

                        issue.title,

                        issue.description,

                        [
                            issue
                            .affectedPath,
                        ],

                        issue
                        .remediation,
                    ),
                )
            }

            const successful = (
                issues.length
                === 0
            )

            const artifact: (
                ScanArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                engine: (
                    request
                    .engine
                ),

                scannedTargets: (
                    request
                    .targets
                ),

                issues,

                findings,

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

                        engine: (
                            request
                            .engine
                        ),

                        targetCount: (
                            request
                            .targets
                            .length
                        ),

                        issueCount: (
                            issues.length
                        ),

                        findingCount: (
                            findings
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

                        engine: (
                            request
                            .engine
                        ),

                        scannedTargets: (
                            request
                            .targets
                        ),

                        issues,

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

            this.totalScans += 1

            this.findingsDetected += (
                findings.length
            )

            if (
                successful
            ) {

                this
                    .successfulScans += 1

                this.status = (
                    ScannerStatus
                    .COMPLETED
                )

            } else {

                this
                    .failedScans += 1

                this.status = (
                    ScannerStatus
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
                ScanResult
            ) = {

                scanId: (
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
                        scanId: (
                            result
                            .scanId
                        ),

                        successful,

                        findingCount: (
                            findings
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
                        scanId: (
                            result
                            .scanId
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

            this.failedScans += 1

            this.fail()

            return {
                scanId: (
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
                                "Unknown scanner execution failure"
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
                                        "Unknown scanner execution failure"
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

    public createScanTarget(
        targetType: (
            ScanTargetType
        ),
        targetPath: string,
        recursive?: boolean,
    ): ScanTarget {

        return {
            targetId: (
                crypto.randomUUID()
            ),

            targetType,

            path: (
                this
                .sanitizeTargetPath(
                    targetPath,
                )
            ),

            recursive: (
                recursive
                ?? true
            ),

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    public metrics(
    ): ScannerMetrics {

        return {
            totalScans: (
                this
                .totalScans
            ),

            successfulScans: (
                this
                .successfulScans
            ),

            failedScans: (
                this
                .failedScans
            ),

            findingsDetected: (
                this
                .findingsDetected
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalScans: (
                        this
                        .totalScans
                    ),

                    successfulScans: (
                        this
                        .successfulScans
                    ),

                    failedScans: (
                        this
                        .failedScans
                    ),

                    findingsDetected: (
                        this
                        .findingsDetected
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalScans: (
                        this
                        .totalScans
                    ),

                    successfulScans: (
                        this
                        .successfulScans
                    ),

                    failedScans: (
                        this
                        .failedScans
                    ),

                    findingsDetected: (
                        this
                        .findingsDetected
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
            scannerId: (
                this.scannerId
            ),

            status: (
                this.status
            ),

            totalScans: (
                this
                .totalScans
            ),

            successfulScans: (
                this
                .successfulScans
            ),

            failedScans: (
                this
                .failedScans
            ),

            findingsDetected: (
                this
                .findingsDetected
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

    private scanTarget(
        request: ScanRequest,
        target: ScanTarget,
    ): ScanIssue[] {

        const issues: (
            ScanIssue[]
        ) = []

        if (
            target.path.includes(
                "..",
            )
        ) {

            issues.push(
                this.createIssue(
                    ScannerRiskLevel
                    .CRITICAL,

                    (
                        "Unsafe path traversal detected"
                    ),

                    (
                        "Target path contains traversal patterns"
                    ),

                    target.path,

                    (
                        "Restrict scans to deterministic workspace-owned paths"
                    ),
                ),
            )
        }

        if (
            target.path.includes(
                ".env",
            )
        ) {

            issues.push(
                this.createIssue(
                    ScannerRiskLevel
                    .HIGH,

                    (
                        "Sensitive environment artifact detected"
                    ),

                    (
                        "Environment configuration file detected in scan scope"
                    ),

                    target.path,

                    (
                        "Validate secret handling and restrict exposure"
                    ),
                ),
            )
        }

        if (
            request.engine
            === ScannerEngineType
            .DEPENDENCY_AUDITOR
            && (
                target.path.includes(
                    "package.json",
                )
                || target.path.includes(
                    "requirements.txt",
                )
            )
        ) {

            issues.push(
                this.createIssue(
                    ScannerRiskLevel
                    .MEDIUM,

                    (
                        "Dependency audit requires provenance validation"
                    ),

                    (
                        "Dependency manifest detected requiring integrity validation"
                    ),

                    target.path,

                    (
                        "Validate dependency provenance and pin immutable versions"
                    ),
                ),
            )
        }

        if (
            request.engine
            === ScannerEngineType
            .SEMGREP
            && target.path.includes(
                "exec(",
            )
        ) {

            issues.push(
                this.createIssue(
                    ScannerRiskLevel
                    .CRITICAL,

                    (
                        "Unsafe subprocess execution pattern detected"
                    ),

                    (
                        "Potential command execution pattern detected"
                    ),

                    target.path,

                    (
                        "Restrict execution to validated deterministic subprocess boundaries"
                    ),
                ),
            )
        }

        return issues
    }

    private sanitizeTargetPath(
        targetPath: string,
    ): string {

        const normalized = (
            path.posix.normalize(
                targetPath,
            )
        )

        if (
            normalized.includes(
                "..",
            )
        ) {

            throw new Error(
                (
                    "Unsafe scan target traversal detected"
                ),
            )
        }

        return normalized
    }

    private createIssue(
        severity: (
            ScannerRiskLevel
        ),
        title: string,
        description: string,
        affectedPath: string,
        remediation: string,
    ): ScanIssue {

        return {
            issueId: (
                crypto.randomUUID()
            ),

            severity,

            title,

            description,

            affectedPath,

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
            ScannerRiskLevel
        ),
    ): SecuritySeverity {

        switch (
            severity
        ) {

            case (
                ScannerRiskLevel
                .LOW
            ):

                return (
                    SecuritySeverity
                    .LOW
                )

            case (
                ScannerRiskLevel
                .MEDIUM
            ):

                return (
                    SecuritySeverity
                    .MEDIUM
                )

            case (
                ScannerRiskLevel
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


export function createSecurityScannerTools(
): SecurityScannerTools {

    const scanner = (
        new SecurityScannerTools()
    )

    scanner.activate()

    return scanner
}