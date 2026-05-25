import {
    AgentLifecycleEvent,
    AgentStatus,
    JsonObject,
    SnapshotSerializable,
} from "./types.js"


export enum LifecycleHookType {

    BEFORE_START = "before_start",

    AFTER_START = "after_start",

    BEFORE_EXECUTION = (
        "before_execution"
    ),

    AFTER_EXECUTION = (
        "after_execution"
    ),

    BEFORE_STOP = "before_stop",

    AFTER_STOP = "after_stop",

    ON_FAILURE = "on_failure",

    ON_DEGRADED = "on_degraded",
}


export enum LifecycleHookStatus {

    PENDING = "pending",

    ACTIVE = "active",

    EXECUTING = "executing",

    COMPLETED = "completed",

    FAILED = "failed",

    DISABLED = "disabled",
}


export interface LifecycleHookContext {

    requestId: string

    agentId: string

    tenantId: string

    organizationId: string

    executionId?: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface LifecycleHookResult
    extends SnapshotSerializable {

    hookId: string

    hookName: string

    hookType: LifecycleHookType

    successful: boolean

    executionDurationMs: number

    errorMessage?: string

    metadata: Record<
        string,
        string
    >

    executedAt: string
}


export type LifecycleHookHandler =
    (
        context: (
            LifecycleHookContext
        ),
    ) => Promise<
        LifecycleHookResult
    >


export class LifecycleHook
    implements SnapshotSerializable {

    public readonly hookId: string

    public readonly hookName: string

    public readonly hookType: (
        LifecycleHookType
    )

    public readonly createdAt: string

    public readonly handler: (
        LifecycleHookHandler
    )

    public status: (
        LifecycleHookStatus
    )

    public executionCount: number

    public failedExecutions: number

    public metadata: Record<
        string,
        string
    >

    public constructor(
        hookName: string,
        hookType: (
            LifecycleHookType
        ),
        handler: (
            LifecycleHookHandler
        ),
        metadata?: Record<
            string,
            string
        >,
    ) {

        this.hookId = (
            crypto.randomUUID()
        )

        this.hookName = hookName

        this.hookType = hookType

        this.handler = handler

        this.status = (
            LifecycleHookStatus
            .PENDING
        )

        this.executionCount = 0

        this.failedExecutions = 0

        this.metadata = (
            metadata ?? {}
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )
    }

    public activate(): void {

        this.status = (
            LifecycleHookStatus
            .ACTIVE
        )
    }

    public disable(): void {

        this.status = (
            LifecycleHookStatus
            .DISABLED
        )
    }

    public async execute(
        context: (
            LifecycleHookContext
        ),
    ): Promise<
        LifecycleHookResult
    > {

        this.status = (
            LifecycleHookStatus
            .EXECUTING
        )

        const startedAt = (
            performance.now()
        )

        try {

            const result = (
                await this.handler(
                    context,
                )
            )

            this.executionCount += 1

            this.status = (
                LifecycleHookStatus
                .COMPLETED
            )

            return {
                ...result,

                executionDurationMs: (
                    performance.now()
                    - startedAt
                ),

                snapshot: () => {

                    return {
                        hookId: (
                            result.hookId
                        ),

                        hookName: (
                            result.hookName
                        ),

                        hookType: (
                            result
                            .hookType
                        ),

                        successful: (
                            result
                            .successful
                        ),

                        executionDurationMs: (
                            performance.now()
                            - startedAt
                        ),

                        errorMessage: (
                            result
                            .errorMessage
                        ),

                        metadata: (
                            result
                            .metadata
                        ),

                        executedAt: (
                            result
                            .executedAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        hookId: (
                            result.hookId
                        ),

                        hookName: (
                            result.hookName
                        ),

                        hookType: (
                            result
                            .hookType
                        ),

                        successful: (
                            result
                            .successful
                        ),

                        executionDurationMs: (
                            performance.now()
                            - startedAt
                        ),

                        errorMessage: (
                            result
                            .errorMessage
                        ),

                        metadata: (
                            result
                            .metadata
                        ),

                        executedAt: (
                            result
                            .executedAt
                        ),
                    }
                },
            }

        } catch (error) {

            this.executionCount += 1

            this.failedExecutions += 1

            this.status = (
                LifecycleHookStatus
                .FAILED
            )

            return {
                hookId: this.hookId,

                hookName: (
                    this.hookName
                ),

                hookType: (
                    this.hookType
                ),

                successful: false,

                executionDurationMs: (
                    performance.now()
                    - startedAt
                ),

                errorMessage: (
                    error instanceof Error
                        ? error.message
                        : "Unknown lifecycle hook failure"
                ),

                metadata: (
                    this.metadata
                ),

                executedAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        hookId: (
                            this.hookId
                        ),

                        hookName: (
                            this.hookName
                        ),

                        hookType: (
                            this
                            .hookType
                        ),

                        successful: false,

                        executionDurationMs: (
                            performance.now()
                            - startedAt
                        ),

                        errorMessage: (
                            error instanceof Error
                                ? error.message
                                : "Unknown lifecycle hook failure"
                        ),

                        metadata: (
                            this.metadata
                        ),

                        executedAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        hookId: (
                            this.hookId
                        ),

                        hookName: (
                            this.hookName
                        ),

                        hookType: (
                            this
                            .hookType
                        ),

                        successful: false,

                        executionDurationMs: (
                            performance.now()
                            - startedAt
                        ),

                        errorMessage: (
                            error instanceof Error
                                ? error.message
                                : "Unknown lifecycle hook failure"
                        ),

                        metadata: (
                            this.metadata
                        ),

                        executedAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            }
        }
    }

    public snapshot(): JsonObject {

        return {
            hookId: this.hookId,

            hookName: (
                this.hookName
            ),

            hookType: (
                this.hookType
            ),

            status: this.status,

            executionCount: (
                this.executionCount
            ),

            failedExecutions: (
                this.failedExecutions
            ),

            metadata: (
                this.metadata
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


export class LifecycleManager
    implements SnapshotSerializable {

    public readonly hooks: Map<
        LifecycleHookType,
        LifecycleHook[]
    >

    public readonly createdAt: string

    public totalExecutions: number

    public failedExecutions: number

    public lifecycleEvents: (
        AgentLifecycleEvent[]
    )

    public constructor() {

        this.hooks = new Map()

        this.totalExecutions = 0

        this.failedExecutions = 0

        this.lifecycleEvents = []

        this.createdAt = (
            new Date()
            .toISOString()
        )
    }

    public registerHook(
        hook: LifecycleHook,
    ): void {

        const existingHooks = (
            this.hooks.get(
                hook.hookType,
            ) ?? []
        )

        hook.activate()

        existingHooks.push(
            hook,
        )

        this.hooks.set(
            hook.hookType,
            existingHooks,
        )
    }

    public async executeHooks(
        hookType: (
            LifecycleHookType
        ),
        context: (
            LifecycleHookContext
        ),
    ): Promise<
        LifecycleHookResult[]
    > {

        const registeredHooks = (
            this.hooks.get(
                hookType,
            ) ?? []
        )

        const results: (
            LifecycleHookResult[]
        ) = []

        for (
            const hook
            of registeredHooks
        ) {

            if (
                hook.status
                === LifecycleHookStatus
                .DISABLED
            ) {

                continue
            }

            const result = (
                await hook.execute(
                    context,
                )
            )

            this.totalExecutions += 1

            if (
                !result.successful
            ) {

                this.failedExecutions += 1
            }

            results.push(
                result,
            )
        }

        return results
    }

    public recordLifecycleEvent(
        agentId: string,
        status: AgentStatus,
        message: string,
        metadata?: Record<
            string,
            string
        >,
    ): void {

        this.lifecycleEvents.push(
            {
                eventId: (
                    crypto.randomUUID()
                ),

                agentId,

                status,

                message,

                metadata: (
                    metadata ?? {}
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),
            },
        )
    }

    public snapshot(): JsonObject {

        return {
            hooks: Array.from(
                this.hooks.entries(),
            ).map(
                ([
                    hookType,
                    hooks,
                ]) => {

                    return {
                        hookType,

                        hooks: hooks.map(
                            (
                                hook,
                            ) => {

                                return hook.snapshot()
                            },
                        ),
                    }
                },
            ),

            totalExecutions: (
                this.totalExecutions
            ),

            failedExecutions: (
                this.failedExecutions
            ),

            lifecycleEvents: (
                this.lifecycleEvents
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


export function createLifecycleHook(
    hookName: string,
    hookType: (
        LifecycleHookType
    ),
    handler: (
        LifecycleHookHandler
    ),
    metadata?: Record<
        string,
        string
    >,
): LifecycleHook {

    const hook = (
        new LifecycleHook(
            hookName,
            hookType,
            handler,
            metadata,
        )
    )

    hook.activate()

    return hook
}


export function createLifecycleManager(
): LifecycleManager {

    return new LifecycleManager()
}