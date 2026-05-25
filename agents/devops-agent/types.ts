import {
    JsonObject,
    SnapshotSerializable,
} from "../sdk/types.js"

import {
    CommunicationParticipant,
} from "../shared/communication/types.js"

import {
    ExecutionPolicyDecision,
} from "../shared/policies/execution_policy.js"

import {
    GuardrailEvaluationResult,
} from "../shared/policies/guardrails.js"

import {
    PlanExecutionResult,
} from "../shared/reasoning/plan_and_execute.js"

import {
    ReactLoopResult,
} from "../shared/reasoning/react_loop.js"


export enum DevOpsAgentStatus {

    PENDING = "pending",

    ACTIVE = "active",

    PLANNING = "planning",

    PROVISIONING = "provisioning",

    DEPLOYING = "deploying",

    VALIDATING = "validating",

    MONITORING = "monitoring",

    ROLLING_BACK = "rolling_back",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum DeploymentEnvironment {

    DEVELOPMENT = "development",

    STAGING = "staging",

    PRODUCTION = "production",

    SANDBOX = "sandbox",

    EPHEMERAL = "ephemeral",
}


export enum InfrastructureProvider {

    AWS = "aws",

    GCP = "gcp",

    AZURE = "azure",

    CLOUDFLARE = "cloudflare",

    DIGITALOCEAN = (
        "digitalocean"
    ),

    KUBERNETES = (
        "kubernetes"
    ),

    LOCAL = "local",
}


export enum DeploymentStrategy {

    ROLLING = "rolling",

    BLUE_GREEN = (
        "blue_green"
    ),

    CANARY = "canary",

    RECREATE = "recreate",

    SHADOW = "shadow",
}


export enum DeploymentStatus {

    PENDING = "pending",

    RUNNING = "running",

    SUCCESSFUL = "successful",

    FAILED = "failed",

    CANCELLED = "cancelled",

    ROLLED_BACK = (
        "rolled_back"
    ),
}


export enum InfrastructureResourceType {

    CONTAINER = "container",

    CLUSTER = "cluster",

    DATABASE = "database",

    CACHE = "cache",

    LOAD_BALANCER = (
        "load_balancer"
    ),

    OBJECT_STORAGE = (
        "object_storage"
    ),

    NETWORK = "network",

    SECRET = "secret",

    DNS = "dns",

    OBSERVABILITY = (
        "observability"
    ),
}


export enum OperationalSeverity {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface DeploymentArtifact
    extends SnapshotSerializable {

    artifactId: string

    name: string

    version: string

    checksum: string

    repository: string

    imageUri?: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface InfrastructureResource
    extends SnapshotSerializable {

    resourceId: string

    resourceType: (
        InfrastructureResourceType
    )

    provider: (
        InfrastructureProvider
    )

    name: string

    environment: (
        DeploymentEnvironment
    )

    region?: string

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


export interface DeploymentTask
    extends SnapshotSerializable {

    taskId: string

    title: string

    description: string

    environment: (
        DeploymentEnvironment
    )

    strategy: (
        DeploymentStrategy
    )

    artifact: (
        DeploymentArtifact
    )

    targetResources: (
        InfrastructureResource[]
    )

    commands: string[]

    constraints: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DeploymentEvent
    extends SnapshotSerializable {

    eventId: string

    taskId: string

    severity: (
        OperationalSeverity
    )

    title: string

    description: string

    source: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DeploymentDecision
    extends SnapshotSerializable {

    decisionId: string

    taskId: string

    approved: boolean

    rationale: string

    requiredActions: string[]

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DeploymentExecutionContext
    extends SnapshotSerializable {

    executionId: string

    participant: (
        CommunicationParticipant
    )

    tasks: (
        DeploymentTask[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DeploymentExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    status: (
        DeploymentStatus
    )

    tasks: (
        DeploymentTask[]
    )

    events: (
        DeploymentEvent[]
    )

    decisions: (
        DeploymentDecision[]
    )

    artifacts: (
        DeploymentArtifact[]
    )

    policyDecision?: (
        ExecutionPolicyDecision
    )

    guardrailResult?: (
        GuardrailEvaluationResult
    )

    planningResult?: (
        PlanExecutionResult
    )

    reactLoopResult?: (
        ReactLoopResult
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DevOpsAgentConfiguration {

    agentId: string

    agentName: string

    tenantId: string

    organizationId: string

    workspaceRoot: string

    defaultEnvironment: (
        DeploymentEnvironment
    )

    infrastructureProviders: (
        InfrastructureProvider[]
    )

    enableRollback: boolean

    enableObservability: boolean

    enableCanaryDeployments: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface DevOpsAgentMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    rolledBackExecutions: number

    deploymentsCompleted: number

    deploymentsFailed: number

    provisioningOperations: number

    operationalEvents: number

    averageLatencyMs: number
}


export function createDeploymentArtifact(
    name: string,
    version: string,
    repository: string,
    checksum: string,
    imageUri?: string,
): DeploymentArtifact {

    const artifactId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        artifactId,

        name,

        version,

        checksum,

        repository,

        imageUri,

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                artifactId,

                name,

                version,

                repository,

                imageUri,

                createdAt,
            }
        },

        serialize: () => {

            return {
                artifactId,

                name,

                version,

                checksum,

                repository,

                imageUri,

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createInfrastructureResource(
    resourceType: (
        InfrastructureResourceType
    ),
    provider: (
        InfrastructureProvider
    ),
    name: string,
    environment: (
        DeploymentEnvironment
    ),
    region?: string,
): InfrastructureResource {

    const resourceId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        resourceId,

        resourceType,

        provider,

        name,

        environment,

        region,

        tags: {},

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                resourceId,

                resourceType,

                provider,

                name,

                environment,

                region,

                createdAt,
            }
        },

        serialize: () => {

            return {
                resourceId,

                resourceType,

                provider,

                name,

                environment,

                region,

                tags: {},

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createDeploymentTask(
    title: string,
    description: string,
    environment: (
        DeploymentEnvironment
    ),
    strategy: (
        DeploymentStrategy
    ),
    artifact: (
        DeploymentArtifact
    ),
    targetResources: (
        InfrastructureResource[]
    ),
    commands?: string[],
    constraints?: string[],
): DeploymentTask {

    const taskId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        taskId,

        title,

        description,

        environment,

        strategy,

        artifact,

        targetResources,

        commands: (
            commands
            ?? []
        ),

        constraints: (
            constraints
            ?? []
        ),

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                taskId,

                title,

                environment,

                strategy,

                targetResourceCount: (
                    targetResources
                    .length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                taskId,

                title,

                description,

                environment,

                strategy,

                artifact: (
                    artifact
                    .serialize()
                ),

                targetResources: (
                    targetResources
                    .map(
                        (
                            resource,
                        ) => {

                            return (
                                resource
                                .serialize()
                            )
                        },
                    )
                ),

                commands: (
                    commands
                    ?? []
                ),

                constraints: (
                    constraints
                    ?? []
                ),

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createDeploymentEvent(
    taskId: string,
    severity: (
        OperationalSeverity
    ),
    title: string,
    description: string,
    source: string,
): DeploymentEvent {

    const eventId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        eventId,

        taskId,

        severity,

        title,

        description,

        source,

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                eventId,

                taskId,

                severity,

                title,

                source,

                createdAt,
            }
        },

        serialize: () => {

            return {
                eventId,

                taskId,

                severity,

                title,

                description,

                source,

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createDeploymentDecision(
    taskId: string,
    approved: boolean,
    rationale: string,
    requiredActions?: string[],
): DeploymentDecision {

    const decisionId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        decisionId,

        taskId,

        approved,

        rationale,

        requiredActions: (
            requiredActions
            ?? []
        ),

        metadata: {},

        createdAt,

        snapshot: () => {

            return {
                decisionId,

                taskId,

                approved,

                requiredActionCount: (
                    (
                        requiredActions
                        ?? []
                    ).length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                decisionId,

                taskId,

                approved,

                rationale,

                requiredActions: (
                    requiredActions
                    ?? []
                ),

                metadata: {},

                createdAt,
            }
        },
    }
}


export function createDeploymentExecutionContext(
    participant: (
        CommunicationParticipant
    ),
    tasks: (
        DeploymentTask[]
    ),
    metadata?: Record<
        string,
        string
    >,
): DeploymentExecutionContext {

    const executionId = (
        crypto.randomUUID()
    )

    const createdAt = (
        new Date()
        .toISOString()
    )

    return {

        executionId,

        participant,

        tasks,

        metadata: (
            metadata
            ?? {}
        ),

        createdAt,

        snapshot: () => {

            return {
                executionId,

                participantId: (
                    participant
                    .participantId
                ),

                taskCount: (
                    tasks.length
                ),

                createdAt,
            }
        },

        serialize: () => {

            return {
                executionId,

                participant: (
                    participant
                    .serialize()
                ),

                tasks: (
                    tasks.map(
                        (
                            task,
                        ) => {

                            return (
                                task
                                .serialize()
                            )
                        },
                    )
                ),

                metadata: (
                    metadata
                    ?? {}
                ),

                createdAt,
            }
        },
    }
}