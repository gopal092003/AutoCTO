import {
    InMemoryAdapter,
    MemoryOperationResult,
    MemoryQuery,
    MemoryRecord,
    MemoryScope,
    createMemoryRecord,
} from "./adapter.js"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum EpisodicMemoryStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum EpisodicEventType {

    EXECUTION = "execution",

    REASONING = "reasoning",

    TOOL_USAGE = "tool_usage",

    FAILURE = "failure",

    OBSERVATION = "observation",

    USER_INTERACTION = (
        "user_interaction"
    ),
}


export interface EpisodicMemoryEvent {

    eventId: string

    tenantId: string

    organizationId: string

    sessionId: string

    executionId: string

    eventType: (
        EpisodicEventType
    )

    summary: string

    content: string

    tags: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface EpisodicSearchResult
    extends SnapshotSerializable {

    successful: boolean

    totalMatches: number

    events: (
        EpisodicMemoryEvent[]
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface EpisodicMemoryMetrics
    extends SnapshotSerializable {

    totalEvents: number

    totalWrites: number

    totalReads: number

    failedOperations: number

    activeSessions: number
}


export class EpisodicMemoryClient
    implements SnapshotSerializable {

    public readonly clientId: string

    public readonly adapter: (
        InMemoryAdapter
    )

    public readonly namespace: string

    public readonly createdAt: string

    public status: (
        EpisodicMemoryStatus
    )

    public totalWrites: number

    public totalReads: number

    public failedOperations: number

    public activeSessions: Set<
        string
    >

    public constructor(
        adapter: (
            InMemoryAdapter
        ),
        namespace?: string,
    ) {

        this.clientId = (
            crypto.randomUUID()
        )

        this.adapter = adapter

        this.namespace = (
            namespace
            ?? "episodic-memory"
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            EpisodicMemoryStatus
            .PENDING
        )

        this.totalWrites = 0

        this.totalReads = 0

        this.failedOperations = 0

        this.activeSessions = (
            new Set()
        )
    }

    public activate(): void {

        this.status = (
            EpisodicMemoryStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            EpisodicMemoryStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            EpisodicMemoryStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            EpisodicMemoryStatus
            .DISABLED
        )
    }

    public async storeEvent(
        event: (
            EpisodicMemoryEvent
        ),
    ): Promise<
        MemoryOperationResult
    > {

        try {

            this.totalWrites += 1

            this.activeSessions.add(
                event.sessionId,
            )

            const memoryRecord = (
                createMemoryRecord(
                    this.namespace,
                    MemoryScope
                    .SESSION,
                    event.eventId,
                    event as unknown as JsonObject,
                    event.tags,
                    {
                        tenantId: (
                            event
                            .tenantId
                        ),

                        organizationId: (
                            event
                            .organizationId
                        ),

                        sessionId: (
                            event
                            .sessionId
                        ),

                        eventType: (
                            event
                            .eventType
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

    public async getEvent(
        eventId: string,
    ): Promise<
        EpisodicMemoryEvent
        | null
    > {

        this.totalReads += 1

        const record = (
            await this.adapter
                .get(
                    this.namespace,
                    eventId,
                )
        )

        if (record === null) {

            return null
        }

        return (
            record.value
            as EpisodicMemoryEvent
        )
    }

    public async searchEvents(
        query: string,
        filters?: {
            tenantId?: string

            organizationId?: string

            sessionId?: string

            eventType?: (
                EpisodicEventType
            )

            tags?: string[]
        },
    ): Promise<
        EpisodicSearchResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalReads += 1

        const memoryQuery: (
            MemoryQuery
        ) = {

            namespace: (
                this.namespace
            ),

            scope: (
                MemoryScope
                .SESSION
            ),

            tags: (
                filters?.tags
            ),
        }

        const records = (
            await this.adapter
                .query(
                    memoryQuery,
                )
        )

        const matchingEvents = (
            records
            .map(
                (
                    record,
                ) => {

                    return (
                        record.value
                        as EpisodicMemoryEvent
                    )
                },
            )
            .filter(
                (
                    event,
                ) => {

                    const normalizedQuery = (
                        query
                        .toLowerCase()
                    )

                    const matchesQuery = (
                        event.summary
                            .toLowerCase()
                            .includes(
                                normalizedQuery,
                            )
                        || event.content
                            .toLowerCase()
                            .includes(
                                normalizedQuery,
                            )
                    )

                    if (
                        !matchesQuery
                    ) {

                        return false
                    }

                    if (
                        filters
                        ?.tenantId
                        !== undefined
                        && event
                        .tenantId
                        !== filters
                        .tenantId
                    ) {

                        return false
                    }

                    if (
                        filters
                        ?.organizationId
                        !== undefined
                        && event
                        .organizationId
                        !== filters
                        .organizationId
                    ) {

                        return false
                    }

                    if (
                        filters
                        ?.sessionId
                        !== undefined
                        && event
                        .sessionId
                        !== filters
                        .sessionId
                    ) {

                        return false
                    }

                    if (
                        filters
                        ?.eventType
                        !== undefined
                        && event
                        .eventType
                        !== filters
                        .eventType
                    ) {

                        return false
                    }

                    return true
                },
            )
        )

        const latencyMs = (
            performance.now()
            - startedAt
        )

        return {
            successful: true,

            totalMatches: (
                matchingEvents
                .length
            ),

            events: (
                matchingEvents
            ),

            latencyMs,

            metadata: {
                namespace: (
                    this.namespace
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful: true,

                    totalMatches: (
                        matchingEvents
                        .length
                    ),

                    latencyMs,

                    metadata: {
                        namespace: (
                            this
                            .namespace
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

                    totalMatches: (
                        matchingEvents
                        .length
                    ),

                    events: (
                        matchingEvents
                    ),

                    latencyMs,

                    metadata: {
                        namespace: (
                            this
                            .namespace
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

    public async deleteEvent(
        eventId: string,
    ): Promise<
        MemoryOperationResult
    > {

        return (
            await this.adapter
                .delete(
                    this.namespace,
                    eventId,
                )
        )
    }

    public async listSessionEvents(
        sessionId: string,
    ): Promise<
        EpisodicMemoryEvent[]
    > {

        this.totalReads += 1

        const records = (
            await this.adapter
                .query(
                    {
                        namespace: (
                            this
                            .namespace
                        ),

                        scope: (
                            MemoryScope
                            .SESSION
                        ),
                    },
                )
        )

        return records
            .map(
                (
                    record,
                ) => {

                    return (
                        record.value
                        as EpisodicMemoryEvent
                    )
                },
            )
            .filter(
                (
                    event,
                ) => {

                    return (
                        event
                        .sessionId
                        === sessionId
                    )
                },
            )
    }

    public metrics(
    ): EpisodicMemoryMetrics {

        const adapterMetrics = (
            this.adapter
            .metrics()
        )

        return {
            totalEvents: (
                adapterMetrics
                .totalRecords
            ),

            totalWrites: (
                this.totalWrites
            ),

            totalReads: (
                this.totalReads
            ),

            failedOperations: (
                this
                .failedOperations
            ),

            activeSessions: (
                this
                .activeSessions
                .size
            ),

            snapshot: () => {

                return {
                    totalEvents: (
                        adapterMetrics
                        .totalRecords
                    ),

                    totalWrites: (
                        this
                        .totalWrites
                    ),

                    totalReads: (
                        this
                        .totalReads
                    ),

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    activeSessions: (
                        this
                        .activeSessions
                        .size
                    ),
                }
            },

            serialize: () => {

                return {
                    totalEvents: (
                        adapterMetrics
                        .totalRecords
                    ),

                    totalWrites: (
                        this
                        .totalWrites
                    ),

                    totalReads: (
                        this
                        .totalReads
                    ),

                    failedOperations: (
                        this
                        .failedOperations
                    ),

                    activeSessions: (
                        this
                        .activeSessions
                        .size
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

            status: this.status,

            totalWrites: (
                this.totalWrites
            ),

            totalReads: (
                this.totalReads
            ),

            failedOperations: (
                this
                .failedOperations
            ),

            activeSessions: Array.from(
                this.activeSessions,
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
}


export function createEpisodicMemoryEvent(
    tenantId: string,
    organizationId: string,
    sessionId: string,
    executionId: string,
    eventType: (
        EpisodicEventType
    ),
    summary: string,
    content: string,
    tags?: string[],
    metadata?: Record<
        string,
        string
    >,
): EpisodicMemoryEvent {

    return {
        eventId: (
            crypto.randomUUID()
        ),

        tenantId,

        organizationId,

        sessionId,

        executionId,

        eventType,

        summary,

        content,

        tags: tags ?? [],

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createEpisodicMemoryClient(
    adapter: (
        InMemoryAdapter
    ),
    namespace?: string,
): EpisodicMemoryClient {

    const client = (
        new EpisodicMemoryClient(
            adapter,
            namespace,
        )
    )

    client.activate()

    return client
}