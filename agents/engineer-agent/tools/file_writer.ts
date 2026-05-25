import crypto from "node:crypto"
import path from "node:path"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    EngineeringTask,
    ImplementationArtifact,
    createImplementationArtifact,
} from "../types.js"


export enum FileWriterStatus {

    PENDING = "pending",

    ACTIVE = "active",

    WRITING = "writing",

    VALIDATING = "validating",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum FileMutationType {

    CREATE = "create",

    UPDATE = "update",

    DELETE = "delete",

    APPEND = "append",
}


export enum FileWriterRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface FileMutation {

    mutationId: string

    filePath: string

    mutationType: (
        FileMutationType
    )

    contentLength: number

    checksum: string

    reversible: boolean

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface FileWriterIssue {

    issueId: string

    title: string

    severity: (
        FileWriterRiskLevel
    )

    description: string

    mitigation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface FileWriteRequest {

    task: EngineeringTask

    workspaceRoot: string

    relativePath: string

    content: string

    language: string

    mutationType: (
        FileMutationType
    )

    executable?: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface FileWriteResult
    extends SnapshotSerializable {

    writeId: string

    successful: boolean

    artifact?: (
        ImplementationArtifact
    )

    mutation?: (
        FileMutation
    )

    issues: (
        FileWriterIssue[]
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface FileWriterMetrics
    extends SnapshotSerializable {

    totalWrites: number

    successfulWrites: number

    failedWrites: number

    totalBytesWritten: number

    averageLatencyMs: number
}


export class WorkspaceFileWriter
    implements SnapshotSerializable {

    public readonly writerId: string

    public readonly createdAt: string

    public status: (
        FileWriterStatus
    )

    public totalWrites: number

    public successfulWrites: number

    public failedWrites: number

    public totalBytesWritten: number

    public averageLatencyMs: number

    public constructor() {

        this.writerId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            FileWriterStatus
            .PENDING
        )

        this.totalWrites = 0

        this.successfulWrites = 0

        this.failedWrites = 0

        this.totalBytesWritten = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            FileWriterStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            FileWriterStatus
            .FAILED
        )
    }

    public async writeFile(
        request: FileWriteRequest,
    ): Promise<
        FileWriteResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                FileWriterStatus
                .WRITING
            )

            const resolvedPath = (
                this
                .resolveWorkspacePath(
                    request.workspaceRoot,
                    request.relativePath,
                )
            )

            const issues = (
                this
                .validateWriteRequest(
                    request,
                    resolvedPath,
                )
            )

            const checksum = (
                this
                .calculateChecksum(
                    request.content,
                )
            )

            const mutation: (
                FileMutation
            ) = {

                mutationId: (
                    crypto.randomUUID()
                ),

                filePath: (
                    resolvedPath
                ),

                mutationType: (
                    request
                    .mutationType
                ),

                contentLength: (
                    request
                    .content
                    .length
                ),

                checksum,

                reversible: (
                    request
                    .mutationType
                    !== FileMutationType
                    .DELETE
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
            }

            const artifact = (
                createImplementationArtifact(
                    request.task
                    .taskId,

                    "source_file",

                    resolvedPath,

                    request.language,

                    (
                        `${request.mutationType} ${request.relativePath}`
                    ),

                    checksum,

                    {
                        mutationType: (
                            request
                            .mutationType
                        ),

                        executable: String(
                            request
                            .executable
                            ?? false,
                        ),
                    },
                )
            )

            const successful = (
                issues.length
                === 0
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalWrites += 1

            this.totalBytesWritten += (
                request
                .content
                .length
            )

            if (
                successful
            ) {

                this
                    .successfulWrites += 1

                this.status = (
                    FileWriterStatus
                    .COMPLETED
                )

            } else {

                this
                    .failedWrites += 1

                this.status = (
                    FileWriterStatus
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
                FileWriteResult
            ) = {

                writeId: (
                    crypto.randomUUID()
                ),

                successful,

                artifact,

                mutation,

                issues,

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
                        writeId: (
                            result
                            .writeId
                        ),

                        successful,

                        relativePath: (
                            request
                            .relativePath
                        ),

                        mutationType: (
                            request
                            .mutationType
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
                        writeId: (
                            result
                            .writeId
                        ),

                        successful,

                        artifact: (
                            artifact
                            .serialize()
                        ),

                        mutation,

                        issues,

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

            this.failedWrites += 1

            this.fail()

            return {
                writeId: (
                    crypto.randomUUID()
                ),

                successful: false,

                issues: [
                    this.createIssue(
                        (
                            "Unexpected workspace write failure"
                        ),

                        FileWriterRiskLevel
                        .CRITICAL,

                        (
                            error instanceof Error
                                ? error.message
                                : (
                                    "Unknown file write failure"
                                )
                        ),

                        (
                            "Inspect workspace constraints and retry deterministically"
                        ),
                    ),
                ],

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                metadata: {},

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

                        metadata: {},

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
    ): FileWriterMetrics {

        return {
            totalWrites: (
                this.totalWrites
            ),

            successfulWrites: (
                this
                .successfulWrites
            ),

            failedWrites: (
                this
                .failedWrites
            ),

            totalBytesWritten: (
                this
                .totalBytesWritten
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalWrites: (
                        this
                        .totalWrites
                    ),

                    successfulWrites: (
                        this
                        .successfulWrites
                    ),

                    failedWrites: (
                        this
                        .failedWrites
                    ),

                    totalBytesWritten: (
                        this
                        .totalBytesWritten
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalWrites: (
                        this
                        .totalWrites
                    ),

                    successfulWrites: (
                        this
                        .successfulWrites
                    ),

                    failedWrites: (
                        this
                        .failedWrites
                    ),

                    totalBytesWritten: (
                        this
                        .totalBytesWritten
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
            writerId: (
                this.writerId
            ),

            status: (
                this.status
            ),

            totalWrites: (
                this
                .totalWrites
            ),

            successfulWrites: (
                this
                .successfulWrites
            ),

            failedWrites: (
                this
                .failedWrites
            ),

            totalBytesWritten: (
                this
                .totalBytesWritten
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

    private resolveWorkspacePath(
        workspaceRoot: string,
        relativePath: string,
    ): string {

        const normalizedRoot = (
            path.posix.normalize(
                workspaceRoot,
            )
        )

        const normalizedRelative = (
            path.posix.normalize(
                relativePath,
            )
        )

        const resolved = (
            path.posix.join(
                normalizedRoot,
                normalizedRelative,
            )
        )

        if (
            resolved.includes(
                "..",
            )
        ) {

            throw new Error(
                (
                    "Unsafe workspace traversal attempt detected"
                ),
            )
        }

        return resolved
    }

    private validateWriteRequest(
        request: FileWriteRequest,
        resolvedPath: string,
    ): FileWriterIssue[] {

        const issues: (
            FileWriterIssue[]
        ) = []

        if (
            request.content
            .trim()
            .length === 0
            && request
                .mutationType
                !== FileMutationType
                .DELETE
        ) {

            issues.push(
                this.createIssue(
                    (
                        "Empty file content detected"
                    ),

                    FileWriterRiskLevel
                    .MEDIUM,

                    (
                        "Attempted to write an empty non-delete artifact"
                    ),

                    (
                        "Validate content generation before write execution"
                    ),
                ),
            )
        }

        if (
            resolvedPath.includes(
                "/etc/",
            )
            || resolvedPath.includes(
                "/root/",
            )
            || resolvedPath.includes(
                "/proc/",
            )
            || resolvedPath.includes(
                "/sys/",
            )
        ) {

            issues.push(
                this.createIssue(
                    (
                        "Restricted filesystem mutation attempt"
                    ),

                    FileWriterRiskLevel
                    .CRITICAL,

                    (
                        `Restricted path detected: ${resolvedPath}`
                    ),

                    (
                        "Restrict mutations to workspace-owned directories"
                    ),
                ),
            )
        }

        if (
            request.content.includes(
                "BEGIN PRIVATE KEY",
            )
        ) {

            issues.push(
                this.createIssue(
                    (
                        "Potential secret exposure detected"
                    ),

                    FileWriterRiskLevel
                    .CRITICAL,

                    (
                        "Generated content may contain private key material"
                    ),

                    (
                        "Remove secrets before artifact persistence"
                    ),
                ),
            )
        }

        return issues
    }

    private calculateChecksum(
        content: string,
    ): string {

        return crypto
            .createHash(
                "sha256",
            )
            .update(
                content,
            )
            .digest(
                "hex",
            )
    }

    private createIssue(
        title: string,
        severity: (
            FileWriterRiskLevel
        ),
        description: string,
        mitigation: string,
    ): FileWriterIssue {

        return {
            issueId: (
                crypto.randomUUID()
            ),

            title,

            severity,

            description,

            mitigation,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }
}


export function createWorkspaceFileWriter(
): WorkspaceFileWriter {

    const writer = (
        new WorkspaceFileWriter()
    )

    writer.activate()

    return writer
}