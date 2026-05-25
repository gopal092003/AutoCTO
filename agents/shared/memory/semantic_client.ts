import {
    InMemoryAdapter,
    MemoryOperationResult,
    MemoryQuery,
    MemoryScope,
    createMemoryRecord,
} from "./adapter.js"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum SemanticMemoryStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum SemanticEmbeddingStrategy {

    HASH = "hash",

    TOKEN = "token",

    VECTOR = "vector",

    HYBRID = "hybrid",
}


export interface SemanticMemoryDocument {

    documentId: string

    tenantId: string

    organizationId: string

    namespace: string

    title: string

    content: string

    embedding: number[]

    tags: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string

    updatedAt: string
}


export interface SemanticSearchRequest {

    query: string

    namespace?: string

    tenantId?: string

    organizationId?: string

    tags?: string[]

    limit?: number
}


export interface SemanticSearchMatch {

    documentId: string

    title: string

    content: string

    similarityScore: number

    metadata: Record<
        string,
        string
    >
}


export interface SemanticSearchResult
    extends SnapshotSerializable {

    successful: boolean

    query: string

    totalMatches: number

    matches: (
        SemanticSearchMatch[]
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface SemanticMemoryMetrics
    extends SnapshotSerializable {

    totalDocuments: number

    totalSearches: number

    totalWrites: number

    failedOperations: number

    averageSimilarityScore: number
}


export class SemanticMemoryClient
    implements SnapshotSerializable {

    public readonly clientId: string

    public readonly adapter: (
        InMemoryAdapter
    )

    public readonly namespace: string

    public readonly embeddingStrategy: (
        SemanticEmbeddingStrategy
    )

    public readonly createdAt: string

    public status: (
        SemanticMemoryStatus
    )

    public totalSearches: number

    public totalWrites: number

    public failedOperations: number

    public averageSimilarityScore: number

    public constructor(
        adapter: (
            InMemoryAdapter
        ),
        embeddingStrategy: (
            SemanticEmbeddingStrategy
        ) = (
            SemanticEmbeddingStrategy
            .HASH
        ),
        namespace?: string,
    ) {

        this.clientId = (
            crypto.randomUUID()
        )

        this.adapter = adapter

        this.embeddingStrategy = (
            embeddingStrategy
        )

        this.namespace = (
            namespace
            ?? "semantic-memory"
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            SemanticMemoryStatus
            .PENDING
        )

        this.totalSearches = 0

        this.totalWrites = 0

        this.failedOperations = 0

        this.averageSimilarityScore = 0
    }

    public activate(): void {

        this.status = (
            SemanticMemoryStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            SemanticMemoryStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            SemanticMemoryStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            SemanticMemoryStatus
            .DISABLED
        )
    }

    public async storeDocument(
        document: (
            SemanticMemoryDocument
        ),
    ): Promise<
        MemoryOperationResult
    > {

        try {

            this.totalWrites += 1

            const memoryRecord = (
                createMemoryRecord(
                    this.namespace,
                    MemoryScope
                    .TENANT,
                    document.documentId,
                    (
                        document
                        as unknown as JsonObject
                    ),
                    document.tags,
                    {
                        tenantId: (
                            document
                            .tenantId
                        ),

                        organizationId: (
                            document
                            .organizationId
                        ),

                        title: (
                            document
                            .title
                        ),
                    },
                )
            )

            return (
                await this.adapter
                    .set(
                        memoryRecord,
                    )
            )

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            throw error
        }
    }

    public async getDocument(
        documentId: string,
    ): Promise<
        SemanticMemoryDocument
        | null
    > {

        const record = (
            await this.adapter
                .get(
                    this.namespace,
                    documentId,
                )
        )

        if (record === null) {

            return null
        }

        return (
            record.value
            as SemanticMemoryDocument
        )
    }

    public async search(
        request: (
            SemanticSearchRequest
        ),
    ): Promise<
        SemanticSearchResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalSearches += 1

        const queryEmbedding = (
            this.generateEmbedding(
                request.query,
            )
        )

        const memoryQuery: (
            MemoryQuery
        ) = {

            namespace: (
                request
                .namespace
                ?? this.namespace
            ),

            scope: (
                MemoryScope
                .TENANT
            ),

            tags: (
                request.tags
            ),

            limit: (
                request.limit
                ?? 10
            ),
        }

        const records = (
            await this.adapter
                .query(
                    memoryQuery,
                )
        )

        const matchingDocuments = (
            records
            .map(
                (
                    record,
                ) => {

                    return (
                        record.value
                        as SemanticMemoryDocument
                    )
                },
            )
            .filter(
                (
                    document,
                ) => {

                    if (
                        request
                        .tenantId
                        !== undefined
                        && document
                        .tenantId
                        !== request
                        .tenantId
                    ) {

                        return false
                    }

                    if (
                        request
                        .organizationId
                        !== undefined
                        && document
                        .organizationId
                        !== request
                        .organizationId
                    ) {

                        return false
                    }

                    return true
                },
            )
            .map(
                (
                    document,
                ) => {

                    const similarityScore = (
                        this
                        .calculateSimilarity(
                            queryEmbedding,
                            document
                            .embedding,
                        )
                    )

                    return {
                        documentId: (
                            document
                            .documentId
                        ),

                        title: (
                            document
                            .title
                        ),

                        content: (
                            document
                            .content
                        ),

                        similarityScore,

                        metadata: (
                            document
                            .metadata
                        ),
                    }
                },
            )
            .sort(
                (
                    left,
                    right,
                ) => {

                    return (
                        right
                        .similarityScore
                        - left
                        .similarityScore
                    )
                },
            )
        )

        const averageSimilarityScore = (
            matchingDocuments
            .length > 0
                ? (
                    matchingDocuments
                    .reduce(
                        (
                            accumulator,
                            match,
                        ) => {

                            return (
                                accumulator
                                + match
                                .similarityScore
                            )
                        },
                        0,
                    )
                    / matchingDocuments
                    .length
                )
                : 0
        )

        this.averageSimilarityScore = (
            averageSimilarityScore
        )

        const latencyMs = (
            performance.now()
            - startedAt
        )

        return {
            successful: true,

            query: (
                request.query
            ),

            totalMatches: (
                matchingDocuments
                .length
            ),

            matches: (
                matchingDocuments
            ),

            latencyMs,

            metadata: {
                namespace: (
                    request
                    .namespace
                    ?? this.namespace
                ),

                embeddingStrategy: (
                    this
                    .embeddingStrategy
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful: true,

                    query: (
                        request.query
                    ),

                    totalMatches: (
                        matchingDocuments
                        .length
                    ),

                    latencyMs,

                    metadata: {
                        namespace: (
                            request
                            .namespace
                            ?? this
                            .namespace
                        ),

                        embeddingStrategy: (
                            this
                            .embeddingStrategy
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
                    successful: true,

                    query: (
                        request.query
                    ),

                    totalMatches: (
                        matchingDocuments
                        .length
                    ),

                    matches: (
                        matchingDocuments
                    ),

                    latencyMs,

                    metadata: {
                        namespace: (
                            request
                            .namespace
                            ?? this
                            .namespace
                        ),

                        embeddingStrategy: (
                            this
                            .embeddingStrategy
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

    public async deleteDocument(
        documentId: string,
    ): Promise<
        MemoryOperationResult
    > {

        return (
            await this.adapter
                .delete(
                    this.namespace,
                    documentId,
                )
        )
    }

    public metrics(
    ): SemanticMemoryMetrics {

        const adapterMetrics = (
            this.adapter
            .metrics()
        )

        return {
            totalDocuments: (
                adapterMetrics
                .totalRecords
            ),

            totalSearches: (
                this.totalSearches
            ),

            totalWrites: (
                this.totalWrites
            ),

            failedOperations: (
                this
                .failedOperations
            ),

            averageSimilarityScore: (
                this
                .averageSimilarityScore
            ),

            snapshot: () => {

                return {
                    totalDocuments: (
                        adapterMetrics
                        .totalRecords
                    ),

                    totalSearches: (
                        this
                        .totalSearches
                    ),

                    totalWrites: (
                        this
                        .totalWrites
                    ),

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    averageSimilarityScore: (
                        this
                        .averageSimilarityScore
                    ),
                }
            },

            serialize: () => {

                return {
                    totalDocuments: (
                        adapterMetrics
                        .totalRecords
                    ),

                    totalSearches: (
                        this
                        .totalSearches
                    ),

                    totalWrites: (
                        this
                        .totalWrites
                    ),

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    averageSimilarityScore: (
                        this
                        .averageSimilarityScore
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            clientId: (
                this.clientId
            ),

            namespace: (
                this.namespace
            ),

            embeddingStrategy: (
                this
                .embeddingStrategy
            ),

            status: this.status,

            totalSearches: (
                this.totalSearches
            ),

            totalWrites: (
                this.totalWrites
            ),

            failedOperations: (
                this
                .failedOperations
            ),

            averageSimilarityScore: (
                this
                .averageSimilarityScore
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

    private generateEmbedding(
        content: string,
    ): number[] {

        const normalizedContent = (
            content
            .toLowerCase()
            .trim()
        )

        return normalizedContent
            .split("")
            .map(
                (
                    character,
                ) => {

                    return (
                        character
                        .charCodeAt(0)
                        / 255
                    )
                },
            )
            .slice(
                0,
                256,
            )
    }

    private calculateSimilarity(
        left: number[],
        right: number[],
    ): number {

        const minimumLength = Math.min(
            left.length,
            right.length,
        )

        if (minimumLength === 0) {

            return 0
        }

        let dotProduct = 0

        let leftMagnitude = 0

        let rightMagnitude = 0

        for (
            let index = 0;
            index < minimumLength;
            index += 1
        ) {

            dotProduct += (
                left[index]
                * right[index]
            )

            leftMagnitude += (
                left[index]
                * left[index]
            )

            rightMagnitude += (
                right[index]
                * right[index]
            )
        }

        if (
            leftMagnitude === 0
            || rightMagnitude === 0
        ) {

            return 0
        }

        return (
            dotProduct
            / (
                Math.sqrt(
                    leftMagnitude,
                )
                * Math.sqrt(
                    rightMagnitude,
                )
            )
        )
    }
}


export function createSemanticMemoryDocument(
    tenantId: string,
    organizationId: string,
    namespace: string,
    title: string,
    content: string,
    tags?: string[],
    metadata?: Record<
        string,
        string
    >,
): SemanticMemoryDocument {

    const embedding = content
        .toLowerCase()
        .split("")
        .map(
            (
                character,
            ) => {

                return (
                    character
                    .charCodeAt(0)
                    / 255
                )
            },
        )
        .slice(
            0,
            256,
        )

    const timestamp = (
        new Date()
        .toISOString()
    )

    return {
        documentId: (
            crypto.randomUUID()
        ),

        tenantId,

        organizationId,

        namespace,

        title,

        content,

        embedding,

        tags: tags ?? [],

        metadata: (
            metadata ?? {}
        ),

        createdAt: timestamp,

        updatedAt: timestamp,
    }
}


export function createSemanticMemoryClient(
    adapter: (
        InMemoryAdapter
    ),
    embeddingStrategy?: (
        SemanticEmbeddingStrategy
    ),
    namespace?: string,
): SemanticMemoryClient {

    const client = (
        new SemanticMemoryClient(
            adapter,
            embeddingStrategy,
            namespace,
        )
    )

    client.activate()

    return client
}