import {
    JsonObject,
    JsonValue,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum MemoryAdapterStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum MemoryScope {

    SESSION = "session",

    TENANT = "tenant",

    ORGANIZATION = "organization",

    GLOBAL = "global",
}


export enum MemoryConsistencyMode {

    STRONG = "strong",

    EVENTUAL = "eventual",

    CACHED = "cached",
}


export interface MemoryRecord {

    memoryId: string

    namespace: string

    scope: MemoryScope

    key: string

    value: JsonValue

    tags: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string

    updatedAt: string

    expiresAt?: string
}


export interface MemoryQuery {

    namespace?: string

    scope?: MemoryScope

    tags?: string[]

    limit?: number

    offset?: number
}


export interface MemoryOperationResult
    extends SnapshotSerializable {

    successful: boolean

    operation: string

    memoryId?: string

    affectedRecords: number

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface MemoryMetrics
    extends SnapshotSerializable {

    totalRecords: number

    totalReads: number

    totalWrites: number

    totalDeletes: number

    failedOperations: number

    cacheHits: number

    cacheMisses: number
}


export abstract class MemoryAdapter
    implements SnapshotSerializable {

    public readonly adapterId: string

    public readonly adapterName: string

    public readonly consistencyMode: (
        MemoryConsistencyMode
    )

    public readonly createdAt: string

    public status: (
        MemoryAdapterStatus
    )

    public totalReads: number

    public totalWrites: number

    public totalDeletes: number

    public failedOperations: number

    public cacheHits: number

    public cacheMisses: number

    protected constructor(
        adapterName: string,
        consistencyMode: (
            MemoryConsistencyMode
        ),
    ) {

        this.adapterId = (
            crypto.randomUUID()
        )

        this.adapterName = (
            adapterName
        )

        this.consistencyMode = (
            consistencyMode
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            MemoryAdapterStatus
            .PENDING
        )

        this.totalReads = 0

        this.totalWrites = 0

        this.totalDeletes = 0

        this.failedOperations = 0

        this.cacheHits = 0

        this.cacheMisses = 0
    }

    public activate(): void {

        this.status = (
            MemoryAdapterStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            MemoryAdapterStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            MemoryAdapterStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            MemoryAdapterStatus
            .DISABLED
        )
    }

    public abstract get(
        namespace: string,
        key: string,
    ): Promise<
        MemoryRecord | null
    >

    public abstract set(
        record: MemoryRecord,
    ): Promise<
        MemoryOperationResult
    >

    public abstract delete(
        namespace: string,
        key: string,
    ): Promise<
        MemoryOperationResult
    >

    public abstract query(
        query: MemoryQuery,
    ): Promise<
        MemoryRecord[]
    >

    public metrics(): MemoryMetrics {

        return {
            totalRecords: 0,

            totalReads: (
                this.totalReads
            ),

            totalWrites: (
                this.totalWrites
            ),

            totalDeletes: (
                this.totalDeletes
            ),

            failedOperations: (
                this.failedOperations
            ),

            cacheHits: (
                this.cacheHits
            ),

            cacheMisses: (
                this.cacheMisses
            ),

            snapshot: () => {

                return {
                    totalRecords: 0,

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

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    cacheHits: (
                        this
                        .cacheHits
                    ),

                    cacheMisses: (
                        this
                        .cacheMisses
                    ),
                }
            },

            serialize: () => {

                return {
                    totalRecords: 0,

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

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    cacheHits: (
                        this
                        .cacheHits
                    ),

                    cacheMisses: (
                        this
                        .cacheMisses
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            adapterId: (
                this.adapterId
            ),

            adapterName: (
                this.adapterName
            ),

            consistencyMode: (
                this
                .consistencyMode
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

            failedOperations: (
                this
                .failedOperations
            ),

            cacheHits: (
                this.cacheHits
            ),

            cacheMisses: (
                this.cacheMisses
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

    protected buildOperationResult(
        operation: string,
        successful: boolean,
        latencyMs: number,
        affectedRecords: number,
        memoryId?: string,
        metadata?: Record<
            string,
            string
        >,
    ): MemoryOperationResult {

        return {
            successful,

            operation,

            memoryId,

            affectedRecords,

            latencyMs,

            metadata: (
                metadata ?? {}
            ),

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful,

                    operation,

                    memoryId,

                    affectedRecords,

                    latencyMs,

                    metadata: (
                        metadata ?? {}
                    ),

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

                    memoryId,

                    affectedRecords,

                    latencyMs,

                    metadata: (
                        metadata ?? {}
                    ),

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },
        }
    }
}


export class InMemoryAdapter
    extends MemoryAdapter {

    public readonly records: Map<
        string,
        MemoryRecord
    >

    public constructor() {

        super(
            "in-memory-adapter",
            MemoryConsistencyMode
            .STRONG,
        )

        this.records = new Map()

        this.activate()
    }

    public async get(
        namespace: string,
        key: string,
    ): Promise<
        MemoryRecord | null
    > {

        const startedAt = (
            performance.now()
        )

        this.totalReads += 1

        const compositeKey = (
            `${namespace}:${key}`
        )

        const record = (
            this.records.get(
                compositeKey,
            ) ?? null
        )

        if (record !== null) {

            this.cacheHits += 1
        }

        else {

            this.cacheMisses += 1
        }

        const latencyMs = (
            performance.now()
            - startedAt
        )

        void latencyMs

        return record
    }

    public async set(
        record: MemoryRecord,
    ): Promise<
        MemoryOperationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.totalWrites += 1

            const compositeKey = (
                `${record.namespace}:${record.key}`
            )

            this.records.set(
                compositeKey,
                record,
            )

            return (
                this
                .buildOperationResult(
                    "set",
                    true,
                    performance.now()
                    - startedAt,
                    1,
                    record.memoryId,
                    {
                        namespace: (
                            record
                            .namespace
                        ),
                    },
                )
            )

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            return (
                this
                .buildOperationResult(
                    "set",
                    false,
                    performance.now()
                    - startedAt,
                    0,
                    undefined,
                    {
                        error:
                            error instanceof Error
                                ? error.message
                                : "Unknown memory write failure",
                    },
                )
            )
        }
    }

    public async delete(
        namespace: string,
        key: string,
    ): Promise<
        MemoryOperationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.totalDeletes += 1

            const compositeKey = (
                `${namespace}:${key}`
            )

            const deleted = (
                this.records.delete(
                    compositeKey,
                )
            )

            return (
                this
                .buildOperationResult(
                    "delete",
                    deleted,
                    performance.now()
                    - startedAt,
                    deleted ? 1 : 0,
                    undefined,
                    {
                        namespace,
                        key,
                    },
                )
            )

        } catch (error) {

            this.failedOperations += 1

            this.fail()

            return (
                this
                .buildOperationResult(
                    "delete",
                    false,
                    performance.now()
                    - startedAt,
                    0,
                    undefined,
                    {
                        error:
                            error instanceof Error
                                ? error.message
                                : "Unknown memory delete failure",
                    },
                )
            )
        }
    }

    public async query(
        query: MemoryQuery,
    ): Promise<
        MemoryRecord[]
    > {

        this.totalReads += 1

        const records = Array.from(
            this.records.values(),
        )

        let filteredRecords = (
            records
        )

        if (
            query.namespace
            !== undefined
        ) {

            filteredRecords = (
                filteredRecords.filter(
                    (
                        record,
                    ) => {

                        return (
                            record.namespace
                            === query
                            .namespace
                        )
                    },
                )
            )
        }

        if (
            query.scope
            !== undefined
        ) {

            filteredRecords = (
                filteredRecords.filter(
                    (
                        record,
                    ) => {

                        return (
                            record.scope
                            === query
                            .scope
                        )
                    },
                )
            )
        }

        if (
            query.tags
            !== undefined
            && query.tags.length > 0
        ) {

            filteredRecords = (
                filteredRecords.filter(
                    (
                        record,
                    ) => {

                        return query.tags
                            ?.every(
                                (
                                    tag,
                                ) => {

                                    return (
                                        record.tags
                                        .includes(
                                            tag,
                                        )
                                    )
                                },
                            )
                    },
                )
            )
        }

        const offset = (
            query.offset ?? 0
        )

        const limit = (
            query.limit
            ?? filteredRecords
            .length
        )

        return filteredRecords.slice(
            offset,
            offset + limit,
        )
    }

    public override metrics(
    ): MemoryMetrics {

        return {
            totalRecords: (
                this.records.size
            ),

            totalReads: (
                this.totalReads
            ),

            totalWrites: (
                this.totalWrites
            ),

            totalDeletes: (
                this.totalDeletes
            ),

            failedOperations: (
                this.failedOperations
            ),

            cacheHits: (
                this.cacheHits
            ),

            cacheMisses: (
                this.cacheMisses
            ),

            snapshot: () => {

                return {
                    totalRecords: (
                        this.records
                        .size
                    ),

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

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    cacheHits: (
                        this
                        .cacheHits
                    ),

                    cacheMisses: (
                        this
                        .cacheMisses
                    ),
                }
            },

            serialize: () => {

                return {
                    totalRecords: (
                        this.records
                        .size
                    ),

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

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    cacheHits: (
                        this
                        .cacheHits
                    ),

                    cacheMisses: (
                        this
                        .cacheMisses
                    ),
                }
            },
        }
    }

    public override snapshot(
    ): JsonObject {

        return {
            ...super.snapshot(),

            totalRecords: (
                this.records.size
            ),

            records: Array.from(
                this.records.values(),
            ),
        }
    }
}


export function createMemoryRecord(
    namespace: string,
    scope: MemoryScope,
    key: string,
    value: JsonValue,
    tags?: string[],
    metadata?: Record<
        string,
        string
    >,
): MemoryRecord {

    const timestamp = (
        new Date()
        .toISOString()
    )

    return {
        memoryId: (
            crypto.randomUUID()
        ),

        namespace,

        scope,

        key,

        value,

        tags: tags ?? [],

        metadata: (
            metadata ?? {}
        ),

        createdAt: timestamp,

        updatedAt: timestamp,
    }
}


export function createInMemoryAdapter(
): InMemoryAdapter {

    return new InMemoryAdapter()
}