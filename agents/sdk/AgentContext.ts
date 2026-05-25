import {
    AgentCapability,
    AgentConfiguration,
    AgentExecutionMode,
    AgentLifecycleEvent,
    AgentMessage,
    AgentMetrics,
    AgentRuntimeStrategy,
    AgentStatus,
    JsonObject,
    SnapshotSerializable,
    StructuredLogContext,
} from "./types.js"


export class RuntimeAgentContext
    implements SnapshotSerializable {

    public readonly agentId: string

    public readonly agentName: string

    public readonly organizationId: string

    public readonly tenantId: string

    public readonly executionMode: (
        AgentExecutionMode
    )

    public readonly runtimeStrategy: (
        AgentRuntimeStrategy
    )

    public readonly capabilities: (
        AgentCapability[]
    )

    public readonly createdAt: string

    public status: AgentStatus

    public activeSessions: number

    public totalExecutions: number

    public failedExecutions: number

    public messages: AgentMessage[]

    public lifecycleEvents: (
        AgentLifecycleEvent[]
    )

    public labels: Record<
        string,
        string
    >

    public metadata: Record<
        string,
        string
    >

    public constructor(
        configuration: (
            AgentConfiguration
        ),
        capabilities: (
            AgentCapability[]
        ),
    ) {

        this.agentId = (
            configuration.agentId
        )

        this.agentName = (
            configuration.agentName
        )

        this.organizationId = (
            configuration
            .organizationId
        )

        this.tenantId = (
            configuration.tenantId
        )

        this.executionMode = (
            configuration
            .executionMode
        )

        this.runtimeStrategy = (
            configuration
            .runtimeStrategy
        )

        this.capabilities = (
            capabilities
        )

        this.status = (
            AgentStatus.PENDING
        )

        this.activeSessions = 0

        this.totalExecutions = 0

        this.failedExecutions = 0

        this.messages = []

        this.lifecycleEvents = []

        this.labels = (
            configuration.labels
        )

        this.metadata = (
            configuration.metadata
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )
    }

    public activate(): void {

        this.status = (
            AgentStatus.ACTIVE
        )

        this.recordLifecycleEvent(
            "Agent activated",
        )
    }

    public suspend(): void {

        this.status = (
            AgentStatus.SUSPENDED
        )

        this.recordLifecycleEvent(
            "Agent suspended",
        )
    }

    public degrade(): void {

        this.status = (
            AgentStatus.DEGRADED
        )

        this.recordLifecycleEvent(
            "Agent degraded",
        )
    }

    public terminate(): void {

        this.status = (
            AgentStatus
            .TERMINATED
        )

        this.recordLifecycleEvent(
            "Agent terminated",
        )
    }

    public fail(
        reason: string,
    ): void {

        this.status = (
            AgentStatus.FAILED
        )

        this.failedExecutions += 1

        this.recordLifecycleEvent(
            reason,
        )
    }

    public beginSession(): void {

        this.activeSessions += 1
    }

    public endSession(): void {

        if (
            this.activeSessions > 0
        ) {

            this.activeSessions -= 1
        }
    }

    public recordExecution(
        successful: boolean,
    ): void {

        this.totalExecutions += 1

        if (!successful) {

            this.failedExecutions += 1
        }
    }

    public addMessage(
        message: AgentMessage,
    ): void {

        this.messages.push(
            message,
        )
    }

    public metrics(): AgentMetrics {

        const successfulExecutions =
            this.totalExecutions
            - this.failedExecutions

        return {
            totalExecutions: (
                this.totalExecutions
            ),

            successfulExecutions: (
                successfulExecutions
            ),

            failedExecutions: (
                this.failedExecutions
            ),

            averageLatencyMs: 0,

            activeSessions: (
                this.activeSessions
            ),

            tokenUsage: 0,

            snapshot: () => {

                return {
                    totalExecutions: (
                        this
                        .totalExecutions
                    ),

                    successfulExecutions: (
                        successfulExecutions
                    ),

                    failedExecutions: (
                        this
                        .failedExecutions
                    ),

                    averageLatencyMs: 0,

                    activeSessions: (
                        this
                        .activeSessions
                    ),

                    tokenUsage: 0,
                }
            },

            serialize: () => {

                return {
                    totalExecutions: (
                        this
                        .totalExecutions
                    ),

                    successfulExecutions: (
                        successfulExecutions
                    ),

                    failedExecutions: (
                        this
                        .failedExecutions
                    ),

                    averageLatencyMs: 0,

                    activeSessions: (
                        this
                        .activeSessions
                    ),

                    tokenUsage: 0,
                }
            },
        }
    }

    public createLogContext(
        component: string,
        strategy: string,
    ): StructuredLogContext {

        return {
            tenantId: (
                this.tenantId
            ),

            organizationId: (
                this.organizationId
            ),

            component,

            strategy,

            metadata: {
                agentId: (
                    this.agentId
                ),

                agentName: (
                    this.agentName
                ),

                executionMode: (
                    this
                    .executionMode
                ),

                runtimeStrategy: (
                    this
                    .runtimeStrategy
                ),
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            agentId: (
                this.agentId
            ),

            agentName: (
                this.agentName
            ),

            organizationId: (
                this.organizationId
            ),

            tenantId: (
                this.tenantId
            ),

            executionMode: (
                this
                .executionMode
            ),

            runtimeStrategy: (
                this
                .runtimeStrategy
            ),

            status: this.status,

            activeSessions: (
                this.activeSessions
            ),

            totalExecutions: (
                this.totalExecutions
            ),

            failedExecutions: (
                this.failedExecutions
            ),

            capabilities: (
                this.capabilities
            ),

            labels: this.labels,

            metadata: (
                this.metadata
            ),

            messages: (
                this.messages
            ),

            lifecycleEvents: (
                this
                .lifecycleEvents
            ),

            createdAt: (
                this.createdAt
            ),
        }
    }

    public serialize(): JsonObject {

        return this.snapshot()
    }

    private recordLifecycleEvent(
        message: string,
    ): void {

        const lifecycleEvent: (
            AgentLifecycleEvent
        ) = {

            eventId: crypto.randomUUID(),

            agentId: (
                this.agentId
            ),

            status: this.status,

            message,

            metadata: {
                executionMode: (
                    this
                    .executionMode
                ),

                runtimeStrategy: (
                    this
                    .runtimeStrategy
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),
        }

        this.lifecycleEvents.push(
            lifecycleEvent,
        )
    }
}


export function createAgentContext(
    configuration: (
        AgentConfiguration
    ),
    capabilities: (
        AgentCapability[]
    ),
): RuntimeAgentContext {

    const context = (
        new RuntimeAgentContext(
            configuration,
            capabilities,
        )
    )

    context.activate()

    return context
}