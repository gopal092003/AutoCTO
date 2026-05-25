import EventEmitter from "eventemitter3"

import {
    RuntimeAgentContext,
} from "./AgentContext.js"

import {
    LifecycleHookContext,
    LifecycleHookResult,
    LifecycleHookType,
    LifecycleManager,
    createLifecycleManager,
} from "./LifecycleHooks.js"

import {
    ToolExecutionContext,
    ToolExecutionResult,
    ToolRegistry,
    createToolRegistry,
} from "./ToolRegistry.js"

import {
    AgentConfiguration,
    AgentExecutionResult,
    AgentMessage,
    AgentMessageRole,
    AgentStatus,
    JsonObject,
    SnapshotSerializable,
} from "./types.js"


export enum AgentExecutionState {

    IDLE = "idle",

    EXECUTING = "executing",

    DEGRADED = "degraded",

    FAILED = "failed",

    TERMINATED = "terminated",
}


export interface AgentExecutionRequest {

    executionId: string

    requestId: string

    sessionId: string

    input: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export abstract class BaseAgent
    extends EventEmitter
    implements SnapshotSerializable {

    public readonly configuration: (
        AgentConfiguration
    )

    public readonly runtimeContext: (
        RuntimeAgentContext
    )

    public readonly lifecycleManager: (
        LifecycleManager
    )

    public readonly toolRegistry: (
        ToolRegistry
    )

    public readonly createdAt: string

    public executionState: (
        AgentExecutionState
    )

    public totalExecutions: number

    public failedExecutions: number

    public activeExecutions: number

    public readonly executionHistory: (
        AgentExecutionResult[]
    )

    protected constructor(
        runtimeContext: (
            RuntimeAgentContext
        ),
    ) {

        super()

        this.runtimeContext = (
            runtimeContext
        )

        this.configuration = {
            agentId: (
                runtimeContext
                .agentId
            ),

            agentName: (
                runtimeContext
                .agentName
            ),

            organizationId: (
                runtimeContext
                .organizationId
            ),

            tenantId: (
                runtimeContext
                .tenantId
            ),

            executionMode: (
                runtimeContext
                .executionMode
            ),

            runtimeStrategy: (
                runtimeContext
                .runtimeStrategy
            ),

            maxConcurrency: 1,

            timeoutSeconds: 300,

            retryLimit: 3,

            environmentVariables: {},

            labels: (
                runtimeContext
                .labels
            ),

            metadata: (
                runtimeContext
                .metadata
            ),
        }

        this.lifecycleManager = (
            createLifecycleManager()
        )

        this.toolRegistry = (
            createToolRegistry()
        )

        this.executionState = (
            AgentExecutionState
            .IDLE
        )

        this.totalExecutions = 0

        this.failedExecutions = 0

        this.activeExecutions = 0

        this.executionHistory = []

        this.createdAt = (
            new Date()
            .toISOString()
        )
    }

    public async initialize(
    ): Promise<void> {

        const lifecycleContext = (
            this
            .createLifecycleContext()
        )

        await this.lifecycleManager
            .executeHooks(
                LifecycleHookType
                .BEFORE_START,
                lifecycleContext,
            )

        this.runtimeContext
            .activate()

        this.emit(
            "agent.started",
            {
                agentId: (
                    this.configuration
                    .agentId
                ),
            },
        )

        await this.lifecycleManager
            .executeHooks(
                LifecycleHookType
                .AFTER_START,
                lifecycleContext,
            )
    }

    public async shutdown(
    ): Promise<void> {

        const lifecycleContext = (
            this
            .createLifecycleContext()
        )

        await this.lifecycleManager
            .executeHooks(
                LifecycleHookType
                .BEFORE_STOP,
                lifecycleContext,
            )

        this.executionState = (
            AgentExecutionState
            .TERMINATED
        )

        this.runtimeContext
            .terminate()

        this.emit(
            "agent.stopped",
            {
                agentId: (
                    this.configuration
                    .agentId
                ),
            },
        )

        await this.lifecycleManager
            .executeHooks(
                LifecycleHookType
                .AFTER_STOP,
                lifecycleContext,
            )
    }

    public async execute(
        request: (
            AgentExecutionRequest
        ),
    ): Promise<
        AgentExecutionResult
    > {

        this.executionState = (
            AgentExecutionState
            .EXECUTING
        )

        this.activeExecutions += 1

        this.totalExecutions += 1

        this.runtimeContext
            .beginSession()

        const startedAt = (
            performance.now()
        )

        const lifecycleContext = (
            this
            .createLifecycleContext(
                request.executionId,
            )
        )

        await this.lifecycleManager
            .executeHooks(
                LifecycleHookType
                .BEFORE_EXECUTION,
                lifecycleContext,
            )

        try {

            const inputMessage: (
                AgentMessage
            ) = {

                messageId: (
                    crypto.randomUUID()
                ),

                role: (
                    AgentMessageRole
                    .USER
                ),

                content: (
                    request.input
                ),

                metadata: (
                    request.metadata
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),
            }

            this.runtimeContext
                .addMessage(
                    inputMessage,
                )

            const output = (
                await this.run(
                    request,
                )
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            const assistantMessage: (
                AgentMessage
            ) = {

                messageId: (
                    crypto.randomUUID()
                ),

                role: (
                    AgentMessageRole
                    .ASSISTANT
                ),

                content: output,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),
            }

            this.runtimeContext
                .addMessage(
                    assistantMessage,
                )

            const result: (
                AgentExecutionResult
            ) = {

                executionId: (
                    request
                    .executionId
                ),

                agentId: (
                    this.configuration
                    .agentId
                ),

                successful: true,

                latencyMs,

                tokenUsage: 0,

                output,

                warnings: [],

                metadata: (
                    request.metadata
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        executionId: (
                            request
                            .executionId
                        ),

                        agentId: (
                            this
                            .configuration
                            .agentId
                        ),

                        successful: true,

                        latencyMs,

                        tokenUsage: 0,

                        output,

                        warnings: [],

                        metadata: (
                            request
                            .metadata
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            request
                            .executionId
                        ),

                        agentId: (
                            this
                            .configuration
                            .agentId
                        ),

                        successful: true,

                        latencyMs,

                        tokenUsage: 0,

                        output,

                        warnings: [],

                        metadata: (
                            request
                            .metadata
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            }

            this.executionHistory
                .push(
                    result,
                )

            this.runtimeContext
                .recordExecution(
                    true,
                )

            this.executionState = (
                AgentExecutionState
                .IDLE
            )

            this.activeExecutions -= 1

            this.runtimeContext
                .endSession()

            this.emit(
                "agent.execution.completed",
                result,
            )

            await this.lifecycleManager
                .executeHooks(
                    LifecycleHookType
                    .AFTER_EXECUTION,
                    lifecycleContext,
                )

            return result

        } catch (error) {

            this.failedExecutions += 1

            this.activeExecutions -= 1

            this.executionState = (
                AgentExecutionState
                .FAILED
            )

            this.runtimeContext
                .fail(
                    error instanceof Error
                        ? error.message
                        : "Unknown execution failure",
                )

            this.runtimeContext
                .endSession()

            await this.lifecycleManager
                .executeHooks(
                    LifecycleHookType
                    .ON_FAILURE,
                    lifecycleContext,
                )

            const failureResult: (
                AgentExecutionResult
            ) = {

                executionId: (
                    request
                    .executionId
                ),

                agentId: (
                    this.configuration
                    .agentId
                ),

                successful: false,

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                tokenUsage: 0,

                output: "",

                warnings: [
                    error instanceof Error
                        ? error.message
                        : "Unknown execution failure",
                ],

                metadata: (
                    request.metadata
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        executionId: (
                            request
                            .executionId
                        ),

                        agentId: (
                            this
                            .configuration
                            .agentId
                        ),

                        successful: false,

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        tokenUsage: 0,

                        output: "",

                        warnings: [
                            error instanceof Error
                                ? error.message
                                : "Unknown execution failure",
                        ],

                        metadata: (
                            request
                            .metadata
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            request
                            .executionId
                        ),

                        agentId: (
                            this
                            .configuration
                            .agentId
                        ),

                        successful: false,

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        tokenUsage: 0,

                        output: "",

                        warnings: [
                            error instanceof Error
                                ? error.message
                                : "Unknown execution failure",
                        ],

                        metadata: (
                            request
                            .metadata
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            }

            this.executionHistory
                .push(
                    failureResult,
                )

            this.emit(
                "agent.execution.failed",
                failureResult,
            )

            return failureResult
        }
    }

    public async executeTool(
        toolId: string,
        payload: unknown,
    ): Promise<
        ToolExecutionResult
    > {

        const context: (
            ToolExecutionContext
        ) = {

            requestId: (
                crypto.randomUUID()
            ),

            executionId: (
                crypto.randomUUID()
            ),

            tenantId: (
                this.configuration
                .tenantId
            ),

            organizationId: (
                this.configuration
                .organizationId
            ),

            toolId,

            toolName: toolId,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }

        return (
            await this.toolRegistry
                .executeTool(
                    toolId,
                    payload,
                    context,
                )
        )
    }

    public metrics(): JsonObject {

        return {
            totalExecutions: (
                this.totalExecutions
            ),

            failedExecutions: (
                this.failedExecutions
            ),

            activeExecutions: (
                this.activeExecutions
            ),

            successfulExecutions: (
                this.totalExecutions
                - this
                .failedExecutions
            ),

            lifecycleExecutions: (
                this
                .lifecycleManager
                .totalExecutions
            ),

            toolExecutions: (
                this
                .toolRegistry
                .totalExecutions
            ),
        }
    }

    public snapshot(): JsonObject {

        return {
            agentId: (
                this.configuration
                .agentId
            ),

            agentName: (
                this.configuration
                .agentName
            ),

            tenantId: (
                this.configuration
                .tenantId
            ),

            organizationId: (
                this.configuration
                .organizationId
            ),

            status: (
                this
                .runtimeContext
                .status
            ),

            executionState: (
                this
                .executionState
            ),

            totalExecutions: (
                this.totalExecutions
            ),

            failedExecutions: (
                this.failedExecutions
            ),

            activeExecutions: (
                this.activeExecutions
            ),

            metrics: (
                this.metrics()
            ),

            runtimeContext: (
                this
                .runtimeContext
                .snapshot()
            ),

            lifecycleManager: (
                this
                .lifecycleManager
                .snapshot()
            ),

            toolRegistry: (
                this
                .toolRegistry
                .snapshot()
            ),

            executionHistory: (
                this
                .executionHistory
                .map(
                    (
                        execution,
                    ) => {

                        return execution
                            .snapshot()
                    },
                )
            ),

            createdAt: (
                this.createdAt
            ),
        }
    }

    public serialize(): JsonObject {

        return this.snapshot()
    }

    protected abstract run(
        request: (
            AgentExecutionRequest
        ),
    ): Promise<string>

    protected createLifecycleContext(
        executionId?: string,
    ): LifecycleHookContext {

        return {
            requestId: (
                crypto.randomUUID()
            ),

            agentId: (
                this.configuration
                .agentId
            ),

            tenantId: (
                this.configuration
                .tenantId
            ),

            organizationId: (
                this.configuration
                .organizationId
            ),

            executionId,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    protected isHealthy(): boolean {

        return (
            this.runtimeContext
            .status
            !== AgentStatus
            .FAILED
        )
    }

    protected recordLifecycleResult(
        results: (
            LifecycleHookResult[]
        ),
    ): void {

        if (
            results.some(
                (
                    result,
                ) => {

                    return (
                        !result
                        .successful
                    )
                },
            )
        ) {

            this.executionState = (
                AgentExecutionState
                .DEGRADED
            )

            this.runtimeContext
                .degrade()
        }
    }
}