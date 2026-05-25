import {
    mkdir,
    readFile,
    readdir,
    rm,
    stat,
    unlink,
    writeFile,
} from "node:fs/promises"

import path from "node:path"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum FileIoStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum FileOperationType {

    READ = "read",

    WRITE = "write",

    DELETE = "delete",

    LIST = "list",

    CREATE_DIRECTORY = (
        "create_directory"
    ),
}


export enum FileEncodingStrategy {

    UTF8 = "utf-8",

    ASCII = "ascii",

    BASE64 = "base64",
}


export interface FileOperationResult
    extends SnapshotSerializable {

    successful: boolean

    operation: (
        FileOperationType
    )

    filePath: string

    latencyMs: number

    bytesProcessed: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface FileMetadata {

    filePath: string

    fileName: string

    extension: string

    sizeBytes: number

    createdAt: string

    updatedAt: string

    isDirectory: boolean
}


export interface FileIoMetrics
    extends SnapshotSerializable {

    totalReads: number

    totalWrites: number

    totalDeletes: number

    totalDirectoryCreations: number

    failedOperations: number

    bytesRead: number

    bytesWritten: number
}


export class FileIoTool
    implements SnapshotSerializable {

    public readonly toolId: string

    public readonly rootDirectory: string

    public readonly createdAt: string

    public status: FileIoStatus

    public totalReads: number

    public totalWrites: number

    public totalDeletes: number

    public totalDirectoryCreations: number

    public failedOperations: number

    public bytesRead: number

    public bytesWritten: number

    public constructor(
        rootDirectory: string,
    ) {

        this.toolId = (
            crypto.randomUUID()
        )

        this.rootDirectory = (
            path.resolve(
                rootDirectory,
            )
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            FileIoStatus
            .PENDING
        )

        this.totalReads = 0

        this.totalWrites = 0

        this.totalDeletes = 0

        this.totalDirectoryCreations = 0

        this.failedOperations = 0

        this.bytesRead = 0

        this.bytesWritten = 0
    }

    public activate(): void {

        this.status = (
            FileIoStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            FileIoStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            FileIoStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            FileIoStatus
            .DISABLED
        )
    }

    public async readTextFile(
        relativePath: string,
        encoding: (
            FileEncodingStrategy
        ) = (
            FileEncodingStrategy
            .UTF8
        ),
    ): Promise<{
        content: string

        result: (
            FileOperationResult
        )
    }> {

        const startedAt = (
            performance.now()
        )

        try {

            const resolvedPath = (
                this.resolvePath(
                    relativePath,
                )
            )

            const content = (
                await readFile(
                    resolvedPath,
                    {
                        encoding,
                    },
                )
            )

            const bytesProcessed = (
                Buffer.byteLength(
                    content,
                )
            )

            this.totalReads += 1

            this.bytesRead += (
                bytesProcessed
            )

            return {
                content,

                result: (
                    this
                    .buildOperationResult(
                        true,
                        FileOperationType
                        .READ,
                        resolvedPath,
                        performance.now()
                        - startedAt,
                        bytesProcessed,
                    )
                ),
            }

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            throw error
        }
    }

    public async writeTextFile(
        relativePath: string,
        content: string,
        encoding: (
            FileEncodingStrategy
        ) = (
            FileEncodingStrategy
            .UTF8
        ),
    ): Promise<
        FileOperationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const resolvedPath = (
                this.resolvePath(
                    relativePath,
                )
            )

            const directoryPath = (
                path.dirname(
                    resolvedPath,
                )
            )

            await mkdir(
                directoryPath,
                {
                    recursive: true,
                },
            )

            await writeFile(
                resolvedPath,
                content,
                {
                    encoding,
                },
            )

            const bytesProcessed = (
                Buffer.byteLength(
                    content,
                )
            )

            this.totalWrites += 1

            this.bytesWritten += (
                bytesProcessed
            )

            return (
                this
                .buildOperationResult(
                    true,
                    FileOperationType
                    .WRITE,
                    resolvedPath,
                    performance.now()
                    - startedAt,
                    bytesProcessed,
                )
            )

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            throw error
        }
    }

    public async deleteFile(
        relativePath: string,
    ): Promise<
        FileOperationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const resolvedPath = (
                this.resolvePath(
                    relativePath,
                )
            )

            await unlink(
                resolvedPath,
            )

            this.totalDeletes += 1

            return (
                this
                .buildOperationResult(
                    true,
                    FileOperationType
                    .DELETE,
                    resolvedPath,
                    performance.now()
                    - startedAt,
                    0,
                )
            )

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            throw error
        }
    }

    public async deleteDirectory(
        relativePath: string,
    ): Promise<
        FileOperationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const resolvedPath = (
                this.resolvePath(
                    relativePath,
                )
            )

            await rm(
                resolvedPath,
                {
                    recursive: true,
                    force: true,
                },
            )

            this.totalDeletes += 1

            return (
                this
                .buildOperationResult(
                    true,
                    FileOperationType
                    .DELETE,
                    resolvedPath,
                    performance.now()
                    - startedAt,
                    0,
                )
            )

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            throw error
        }
    }

    public async createDirectory(
        relativePath: string,
    ): Promise<
        FileOperationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const resolvedPath = (
                this.resolvePath(
                    relativePath,
                )
            )

            await mkdir(
                resolvedPath,
                {
                    recursive: true,
                },
            )

            this.totalDirectoryCreations += 1

            return (
                this
                .buildOperationResult(
                    true,
                    FileOperationType
                    .CREATE_DIRECTORY,
                    resolvedPath,
                    performance.now()
                    - startedAt,
                    0,
                )
            )

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            throw error
        }
    }

    public async listDirectory(
        relativePath: string,
    ): Promise<{
        files: FileMetadata[]

        result: (
            FileOperationResult
        )
    }> {

        const startedAt = (
            performance.now()
        )

        try {

            const resolvedPath = (
                this.resolvePath(
                    relativePath,
                )
            )

            const directoryEntries = (
                await readdir(
                    resolvedPath,
                )
            )

            const files: (
                FileMetadata[]
            ) = []

            for (
                const entry
                of directoryEntries
            ) {

                const fullPath = (
                    path.join(
                        resolvedPath,
                        entry,
                    )
                )

                const entryStats = (
                    await stat(
                        fullPath,
                    )
                )

                files.push(
                    {
                        filePath: (
                            fullPath
                        ),

                        fileName: (
                            entry
                        ),

                        extension: (
                            path.extname(
                                entry,
                            )
                        ),

                        sizeBytes: (
                            entryStats
                            .size
                        ),

                        createdAt: (
                            entryStats
                            .birthtime
                            .toISOString()
                        ),

                        updatedAt: (
                            entryStats
                            .mtime
                            .toISOString()
                        ),

                        isDirectory: (
                            entryStats
                            .isDirectory()
                        ),
                    },
                )
            }

            return {
                files,

                result: (
                    this
                    .buildOperationResult(
                        true,
                        FileOperationType
                        .LIST,
                        resolvedPath,
                        performance.now()
                        - startedAt,
                        files.length,
                    )
                ),
            }

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            throw error
        }
    }

    public metrics(
    ): FileIoMetrics {

        return {
            totalReads: (
                this.totalReads
            ),

            totalWrites: (
                this.totalWrites
            ),

            totalDeletes: (
                this.totalDeletes
            ),

            totalDirectoryCreations: (
                this
                .totalDirectoryCreations
            ),

            failedOperations: (
                this
                .failedOperations
            ),

            bytesRead: (
                this.bytesRead
            ),

            bytesWritten: (
                this.bytesWritten
            ),

            snapshot: () => {

                return {
                    totalReads: (
                        this
                        .totalReads
                    ),

                    totalWrites: (
                        this
                        .totalWrites
                    ),

                    totalDeletes: (
                        this
                        .totalDeletes
                    ),

                    totalDirectoryCreations: (
                        this
                        .totalDirectoryCreations
                    ),

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    bytesRead: (
                        this
                        .bytesRead
                    ),

                    bytesWritten: (
                        this
                        .bytesWritten
                    ),
                }
            },

            serialize: () => {

                return {
                    totalReads: (
                        this
                        .totalReads
                    ),

                    totalWrites: (
                        this
                        .totalWrites
                    ),

                    totalDeletes: (
                        this
                        .totalDeletes
                    ),

                    totalDirectoryCreations: (
                        this
                        .totalDirectoryCreations
                    ),

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    bytesRead: (
                        this
                        .bytesRead
                    ),

                    bytesWritten: (
                        this
                        .bytesWritten
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            toolId: (
                this.toolId
            ),

            rootDirectory: (
                this.rootDirectory
            ),

            status: this.status,

            totalReads: (
                this.totalReads
            ),

            totalWrites: (
                this.totalWrites
            ),

            totalDeletes: (
                this.totalDeletes
            ),

            totalDirectoryCreations: (
                this
                .totalDirectoryCreations
            ),

            failedOperations: (
                this
                .failedOperations
            ),

            bytesRead: (
                this.bytesRead
            ),

            bytesWritten: (
                this.bytesWritten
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

    private resolvePath(
        relativePath: string,
    ): string {

        const resolvedPath = (
            path.resolve(
                this.rootDirectory,
                relativePath,
            )
        )

        if (
            !resolvedPath.startsWith(
                this.rootDirectory,
            )
        ) {

            throw new Error(
                "Path traversal detected",
            )
        }

        return resolvedPath
    }

    private buildOperationResult(
        successful: boolean,
        operation: (
            FileOperationType
        ),
        filePath: string,
        latencyMs: number,
        bytesProcessed: number,
    ): FileOperationResult {

        return {
            successful,

            operation,

            filePath,

            latencyMs,

            bytesProcessed,

            metadata: {
                toolId: (
                    this.toolId
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful,

                    operation,

                    filePath,

                    latencyMs,

                    bytesProcessed,

                    metadata: {
                        toolId: (
                            this
                            .toolId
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
                    successful,

                    operation,

                    filePath,

                    latencyMs,

                    bytesProcessed,

                    metadata: {
                        toolId: (
                            this
                            .toolId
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


export function createFileIoTool(
    rootDirectory: string,
): FileIoTool {

    const tool = (
        new FileIoTool(
            rootDirectory,
        )
    )

    tool.activate()

    return tool
}