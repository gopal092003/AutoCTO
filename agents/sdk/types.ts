export enum AgentStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    SUSPENDED = "suspended",

    TERMINATED = "terminated",

    FAILED = "failed",
}


export enum AgentExecutionMode {

    LOCAL = "local",

    REMOTE = "remote",

    SANDBOX = "sandbox",

    DISTRIBUTED = "distributed",
}


export enum AgentCapabilityType {

    TOOLING = "tooling",

    AUTOMATION = "automation",

    REASONING = "reasoning",

    MEMORY = "memory",

    OBSERVABILITY = "observability",

    SECURITY = "security",
}


export enum AgentRuntimeStrategy {

    EAGER = "eager",

    LAZY = "lazy",

    ON_DEMAND = "on_demand",

    STREAMING = "streaming",
}


export enum AgentMessageRole {

    SYSTEM = "system",

    USER = "user",

    ASSISTANT = "assistant",

    TOOL = "tool",
}


export interface SnapshotSerializable {

    snapshot(): Record<
        string,
        unknown
    >

    serialize(): Record<
        string,
        unknown
    >
}


export interface AgentCapability {

    capabilityId: string

    capabilityName: string

    capabilityType: (
        AgentCapabilityType
    )

    enabled: boolean

    version: string

    metadata: Record<
        string,
        string
    >
}


export interface AgentConfiguration {

    agentId: string

    agentName: string

    organizationId: string

    tenantId: string

    executionMode: (
        AgentExecutionMode
    )

    runtimeStrategy: (
        AgentRuntimeStrategy
    )

    maxConcurrency: number

    timeoutSeconds: number

    retryLimit: number

    environmentVariables: Record<
        string,
        string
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


export interface AgentContext {

    requestId: string

    sessionId: string

    tenantId: string

    organizationId: string

    traceId: string

    tags: Record<
        string,
        string
    >

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface AgentMessage {

    messageId: string

    role: AgentMessageRole

    content: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface AgentExecutionResult
    extends SnapshotSerializable {

    executionId: string

    agentId: string

    successful: boolean

    latencyMs: number

    tokenUsage: number

    output: string

    warnings: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface AgentMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    averageLatencyMs: number

    activeSessions: number

    tokenUsage: number
}


export interface AgentLifecycleEvent {

    eventId: string

    agentId: string

    status: AgentStatus

    message: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface StructuredLogContext {

    requestId?: string

    tenantId?: string

    organizationId?: string

    traceId?: string

    component?: string

    strategy?: string

    metadata?: Record<
        string,
        unknown
    >
}


export interface HealthcheckResult
    extends SnapshotSerializable {

    service: string

    status: string

    timestamp: string

    components: Record<
        string,
        boolean
    >
}


export interface MetricsResult
    extends SnapshotSerializable {

    metrics: Record<
        string,
        number
    >

    timestamp: string
}


export type JsonValue =
    | string
    | number
    | boolean
    | null
    | JsonObject
    | JsonArray


export interface JsonObject {

    [key: string]: JsonValue
}


export interface JsonArray
    extends Array<JsonValue> {
}