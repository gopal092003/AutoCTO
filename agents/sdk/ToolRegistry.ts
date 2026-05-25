import {
    AgentCapabilityType,
    JsonObject,
    SnapshotSerializable,
} from "./types.js"


export enum ToolStatus {

    REGISTERED = "registered",

    ACTIVE = "active",

    DISABLED = "disabled",

    DEPRECATED = "deprecated",

    FAILED = "failed",
}


export enum ToolExecutionMode {

    LOCAL = "local",

    REMOTE = "remote",

    SANDBOX = "sandbox",

    WORKFLOW = "workflow",
}


export enum ToolPermissionStrategy {

    OPEN = "open",

    TENANT_SCOPED = (
        "tenant_scoped"
    ),

    ROLE_SCOPED = (
        "role_scoped"
    ),

    ADMIN_ONLY = "admin_only",
}


export interface ToolDefinition {

    toolId: string

    toolName: string

    description: string

    version: string

    capabilityType: (
        AgentCapabilityType
    )

    executionMode: (
        ToolExecutionMode
    )

    permissionStrategy: (
        ToolPermissionStrategy
    )

    enabled: boolean

    inputSchema: Record<
        string,
        unknown
    >

    outputSchema: Record<
        string,
        unknown
    >

    labels: Record<
        string,
        string
    >

    metadata: Record<
        string,
        string
    >
}


export interface ToolExecutionContext {

    requestId: string

    executionId: string

    tenantId: string

    organizationId: string

    toolId: string

    toolName: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ToolExecutionResult
    extends SnapshotSerializable {

    executionId: string

    toolId: string

    successful: boolean

    latencyMs: number

    output: unknown

    errorMessage?: string

    metadata: Record<
        string,
        string
    >

    executedAt: string
}


export type ToolHandler =
    (
        payload: unknown,
        context: (
            ToolExecutionContext
        ),
    ) => Promise<
        ToolExecutionResult
    >


export class RegisteredTool
    implements SnapshotSerializable {

    public readonly definition: (
        ToolDefinition
    )

    public readonly handler: (
        ToolHandler
    )

    public readonly createdAt: string

    public status: ToolStatus

    public totalExecutions: number

    public failedExecutions: number

    public averageLatencyMs: number

    public constructor(
        definition: (
            ToolDefinition
        ),
        handler: ToolHandler,
    ) {

        this.definition = (
            definition
        )

        this.handler = handler

        this.status = (
            ToolStatus
            .REGISTERED
        )

        this.totalExecutions = 0

        this.failedExecutions = 0

        this.averageLatencyMs = 0

        this.createdAt = (
            new Date()
            .toISOString()
        )
    }

    public activate(): void {

        this.status = (
            ToolStatus.ACTIVE
        )
    }

    public disable(): void {

        this.status = (
            ToolStatus
            .DISABLED
        )
    }

    public deprecate(): void {

        this.status = (
            ToolStatus
            .DEPRECATED
        )
    }

    public fail(): void {

        this.status = (
            ToolStatus.FAILED
        )
    }

    public async execute(
        payload: unknown,
        context: (
            ToolExecutionContext
        ),
    ): Promise<
        ToolExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const result = (
                await this.handler(
                    payload,
                    context,
                )
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalExecutions += 1

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            return {
                ...result,

                latencyMs,

                snapshot: () => {

                    return {
                        executionId: (
                            result
                            .executionId
                        ),

                        toolId: (
                            result.toolId
                        ),

                        successful: (
                            result
                            .successful
                        ),

                        latencyMs,

                        output: (
                            result.output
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
                        executionId: (
                            result
                            .executionId
                        ),

                        toolId: (
                            result.toolId
                        ),

                        successful: (
                            result
                            .successful
                        ),

                        latencyMs,

                        output: (
                            result.output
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

            this.totalExecutions += 1

            this.failedExecutions += 1

            this.fail()

            return {
                executionId: (
                    context.executionId
                ),

                toolId: (
                    this.definition
                    .toolId
                ),

                successful: false,

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                output: null,

                errorMessage: (
                    error instanceof Error
                        ? error.message
                        : "Unknown tool execution failure"
                ),

                metadata: {
                    toolName: (
                        this.definition
                        .toolName
                    ),
                },

                executedAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        executionId: (
                            context
                            .executionId
                        ),

                        toolId: (
                            this
                            .definition
                            .toolId
                        ),

                        successful: false,

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        output: null,

                        errorMessage: (
                            error instanceof Error
                                ? error.message
                                : "Unknown tool execution failure"
                        ),

                        metadata: {
                            toolName: (
                                this
                                .definition
                                .toolName
                            ),
                        },

                        executedAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            context
                            .executionId
                        ),

                        toolId: (
                            this
                            .definition
                            .toolId
                        ),

                        successful: false,

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        output: null,

                        errorMessage: (
                            error instanceof Error
                                ? error.message
                                : "Unknown tool execution failure"
                        ),

                        metadata: {
                            toolName: (
                                this
                                .definition
                                .toolName
                            ),
                        },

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
            toolId: (
                this.definition
                .toolId
            ),

            toolName: (
                this.definition
                .toolName
            ),

            description: (
                this.definition
                .description
            ),

            version: (
                this.definition
                .version
            ),

            capabilityType: (
                this.definition
                .capabilityType
            ),

            executionMode: (
                this.definition
                .executionMode
            ),

            permissionStrategy: (
                this.definition
                .permissionStrategy
            ),

            enabled: (
                this.definition
                .enabled
            ),

            status: this.status,

            totalExecutions: (
                this.totalExecutions
            ),

            failedExecutions: (
                this.failedExecutions
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            labels: (
                this.definition
                .labels
            ),

            metadata: (
                this.definition
                .metadata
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


export class ToolRegistry
    implements SnapshotSerializable {

    public readonly tools: Map<
        string,
        RegisteredTool
    >

    public readonly createdAt: string

    public totalRegistrations: number

    public totalExecutions: number

    public failedExecutions: number

    public constructor() {

        this.tools = new Map()

        this.totalRegistrations = 0

        this.totalExecutions = 0

        this.failedExecutions = 0

        this.createdAt = (
            new Date()
            .toISOString()
        )
    }

    public registerTool(
        definition: (
            ToolDefinition
        ),
        handler: ToolHandler,
    ): RegisteredTool {

        const registeredTool = (
            new RegisteredTool(
                definition,
                handler,
            )
        )

        registeredTool.activate()

        this.tools.set(
            definition.toolId,
            registeredTool,
        )

        this.totalRegistrations += 1

        return registeredTool
    }

    public getTool(
        toolId: string,
    ): (
        RegisteredTool
        | undefined
    ) {

        return this.tools.get(
            toolId,
        )
    }

    public listTools(): (
        RegisteredTool[]
    ) {

        return Array.from(
            this.tools.values(),
        )
    }

    public async executeTool(
        toolId: string,
        payload: unknown,
        context: (
            ToolExecutionContext
        ),
    ): Promise<
        ToolExecutionResult
    > {

        const registeredTool = (
            this.tools.get(
                toolId,
            )
        )

        if (
            registeredTool
            === undefined
        ) {

            return {
                executionId: (
                    context.executionId
                ),

                toolId,

                successful: false,

                latencyMs: 0,

                output: null,

                errorMessage: (
                    "Tool not registered"
                ),

                metadata: {},

                executedAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        executionId: (
                            context
                            .executionId
                        ),

                        toolId,

                        successful: false,

                        latencyMs: 0,

                        output: null,

                        errorMessage: (
                            "Tool not registered"
                        ),

                        metadata: {},

                        executedAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            context
                            .executionId
                        ),

                        toolId,

                        successful: false,

                        latencyMs: 0,

                        output: null,

                        errorMessage: (
                            "Tool not registered"
                        ),

                        metadata: {},

                        executedAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            }
        }

        const result = (
            await registeredTool
            .execute(
                payload,
                context,
            )
        )

        this.totalExecutions += 1

        if (!result.successful) {

            this.failedExecutions += 1
        }

        return result
    }

    public snapshot(): JsonObject {

        return {
            tools: Array.from(
                this.tools.values(),
            ).map(
                (
                    tool,
                ) => {

                    return tool.snapshot()
                },
            ),

            totalRegistrations: (
                this
                .totalRegistrations
            ),

            totalExecutions: (
                this.totalExecutions
            ),

            failedExecutions: (
                this.failedExecutions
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


export function createToolRegistry(
): ToolRegistry {

    return new ToolRegistry()
}