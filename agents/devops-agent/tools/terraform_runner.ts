import crypto from "node:crypto"
import path from "node:path"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    ExecutionPolicyEffect,
    ExecutionPolicyEngine,
    createExecutionContext,
    createExecutionPolicyEngine,
} from "../../shared/policies/execution_policy.js"

import {
    GuardrailEngine,
    createGuardrailEngine,
} from "../../shared/policies/guardrails.js"

import {
    DeploymentEnvironment,
    InfrastructureProvider,
    OperationalSeverity,
    createDeploymentEvent,
    DeploymentEvent,
} from "../types.js"


export enum TerraformRunnerStatus {

    PENDING = "pending",

    ACTIVE = "active",

    VALIDATING = "validating",

    PLANNING = "planning",

    APPLYING = "applying",

    DESTROYING = "destroying",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum TerraformExecutionMode {

    PLAN = "plan",

    APPLY = "apply",

    DESTROY = "destroy",

    VALIDATE = "validate",
}


export enum TerraformResourceRisk {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface TerraformVariable {

    key: string

    value: string

    sensitive: boolean
}


export interface TerraformModule {

    moduleId: string

    name: string

    source: string

    version?: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TerraformExecutionRequest {

    executionMode: (
        TerraformExecutionMode
    )

    workspacePath: string

    environment: (
        DeploymentEnvironment
    )

    provider: (
        InfrastructureProvider
    )

    variables?: (
        TerraformVariable[]
    )

    modules?: (
        TerraformModule[]
    )

    autoApprove?: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface TerraformPlanChange {

    changeId: string

    resourceType: string

    resourceName: string

    action: string

    risk: (
        TerraformResourceRisk
    )

    description: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TerraformExecutionArtifact
    extends SnapshotSerializable {

    artifactId: string

    executionMode: (
        TerraformExecutionMode
    )

    workspacePath: string

    changes: (
        TerraformPlanChange[]
    )

    events: (
        DeploymentEvent[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TerraformExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    artifact?: (
        TerraformExecutionArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TerraformRunnerMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    infrastructureChanges: number

    averageLatencyMs: number
}


export class TerraformRunner
    implements SnapshotSerializable {

    public readonly runnerId: string

    public readonly createdAt: string

    public readonly policyEngine: (
        ExecutionPolicyEngine
    )

    public readonly guardrailEngine: (
        GuardrailEngine
    )

    public status: (
        TerraformRunnerStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public infrastructureChanges: number

    public averageLatencyMs: number

    public constructor() {

        this.runnerId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.policyEngine = (
            createExecutionPolicyEngine()
        )

        this.guardrailEngine = (
            createGuardrailEngine()
        )

        this.status = (
            TerraformRunnerStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.infrastructureChanges = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            TerraformRunnerStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            TerraformRunnerStatus
            .FAILED
        )
    }

    public async execute(
        request: (
            TerraformExecutionRequest
        ),
    ): Promise<
        TerraformExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                TerraformRunnerStatus
                .VALIDATING
            )

            const normalizedWorkspace = (
                this
                .sanitizeWorkspacePath(
                    request
                    .workspacePath,
                )
            )

            const policyContext = (
                createExecutionContext(
                    crypto.randomUUID(),

                    (
                        request
                        .metadata
                        ?.tenantId
                        ?? "unknown-tenant"
                    ),

                    (
                        request
                        .metadata
                        ?.organizationId
                        ?? "unknown-organization"
                    ),

                    [
                        "terraform",
                    ],

                    [
                        (
                            `terraform ${request.executionMode}`
                        ),
                    ],
                )
            )

            const policyDecision = (
                await this
                .policyEngine
                .evaluate(
                    policyContext,
                )
            )

            if (
                policyDecision
                .effect
                === ExecutionPolicyEffect
                .DENY
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Execution policy denied Terraform operation"
                        ),
                    )
                )
            }

            const guardrailResult = (
                await this
                .guardrailEngine
                .evaluate(
                    policyContext,

                    JSON.stringify(
                        request,
                    ),
                )
            )

            if (
                !guardrailResult
                .allowed
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Guardrail validation denied Terraform execution"
                        ),
                    )
                )
            }

            this.status = (
                request.executionMode
                === TerraformExecutionMode
                .DESTROY
                    ? (
                        TerraformRunnerStatus
                        .DESTROYING
                    )
                    : (
                        TerraformRunnerStatus
                        .PLANNING
                    )
            )

            const changes = (
                this
                .simulatePlanChanges(
                    request,
                )
            )

            const events = (
                this
                .buildOperationalEvents(
                    request,
                    changes,
                )
            )

            const criticalChanges = (
                changes.filter(
                    (
                        change,
                    ) => {

                        return (
                            change.risk
                            === TerraformResourceRisk
                            .CRITICAL
                        )
                    },
                )
            )

            if (
                criticalChanges.length > 0
                && request.executionMode
                === TerraformExecutionMode
                .APPLY
                && request.autoApprove
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Critical infrastructure mutations require deterministic manual approval"
                        ),
                    )
                )
            }

            this.status = (
                request.executionMode
                === TerraformExecutionMode
                .APPLY
                    ? (
                        TerraformRunnerStatus
                        .APPLYING
                    )
                    : (
                        TerraformRunnerStatus
                        .COMPLETED
                    )
            )

            const artifact: (
                TerraformExecutionArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                executionMode: (
                    request
                    .executionMode
                ),

                workspacePath: (
                    normalizedWorkspace
                ),

                changes,

                events,

                metadata: (
                    request
                    .metadata
                    ?? {}
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        artifactId: (
                            artifact
                            .artifactId
                        ),

                        executionMode: (
                            artifact
                            .executionMode
                        ),

                        changeCount: (
                            changes.length
                        ),

                        eventCount: (
                            events.length
                        ),

                        createdAt: (
                            artifact
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        artifactId: (
                            artifact
                            .artifactId
                        ),

                        executionMode: (
                            artifact
                            .executionMode
                        ),

                        workspacePath: (
                            artifact
                            .workspacePath
                        ),

                        changes,

                        events: (
                            events.map(
                                (
                                    event,
                                ) => {

                                    return (
                                        event
                                        .serialize()
                                    )
                                },
                            )
                        ),

                        metadata: (
                            artifact
                            .metadata
                        ),

                        createdAt: (
                            artifact
                            .createdAt
                        ),
                    }
                },
            }

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalExecutions += 1

            this.successfulExecutions += 1

            this.infrastructureChanges += (
                changes.length
            )

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            this.status = (
                TerraformRunnerStatus
                .COMPLETED
            )

            const result: (
                TerraformExecutionResult
            ) = {

                executionId: (
                    crypto.randomUUID()
                ),

                successful: true,

                artifact,

                latencyMs,

                metadata: (
                    request
                    .metadata
                    ?? {}
                ),

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        executionId: (
                            result
                            .executionId
                        ),

                        successful: true,

                        changeCount: (
                            changes.length
                        ),

                        eventCount: (
                            events.length
                        ),

                        latencyMs,

                        createdAt: (
                            result
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            result
                            .executionId
                        ),

                        successful: true,

                        artifact: (
                            artifact
                            .serialize()
                        ),

                        latencyMs,

                        metadata: (
                            result
                            .metadata
                        ),

                        createdAt: (
                            result
                            .createdAt
                        ),
                    }
                },
            }

            return result

        } catch (error) {

            this.failedExecutions += 1

            this.fail()

            return (
                this
                .buildFailureResult(
                    startedAt,

                    (
                        error instanceof Error
                            ? error.message
                            : (
                                "Unknown Terraform execution failure"
                            )
                    ),
                )
            )
        }
    }

    public createModule(
        name: string,
        source: string,
        version?: string,
    ): TerraformModule {

        return {
            moduleId: (
                crypto.randomUUID()
            ),

            name,

            source,

            version,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    public metrics(
    ): TerraformRunnerMetrics {

        return {
            totalExecutions: (
                this
                .totalExecutions
            ),

            successfulExecutions: (
                this
                .successfulExecutions
            ),

            failedExecutions: (
                this
                .failedExecutions
            ),

            infrastructureChanges: (
                this
                .infrastructureChanges
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalExecutions: (
                        this
                        .totalExecutions
                    ),

                    successfulExecutions: (
                        this
                        .successfulExecutions
                    ),

                    failedExecutions: (
                        this
                        .failedExecutions
                    ),

                    infrastructureChanges: (
                        this
                        .infrastructureChanges
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalExecutions: (
                        this
                        .totalExecutions
                    ),

                    successfulExecutions: (
                        this
                        .successfulExecutions
                    ),

                    failedExecutions: (
                        this
                        .failedExecutions
                    ),

                    infrastructureChanges: (
                        this
                        .infrastructureChanges
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            runnerId: (
                this.runnerId
            ),

            status: (
                this.status
            ),

            totalExecutions: (
                this
                .totalExecutions
            ),

            successfulExecutions: (
                this
                .successfulExecutions
            ),

            failedExecutions: (
                this
                .failedExecutions
            ),

            infrastructureChanges: (
                this
                .infrastructureChanges
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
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

    private sanitizeWorkspacePath(
        workspacePath: string,
    ): string {

        const normalized = (
            path.posix.normalize(
                workspacePath,
            )
        )

        if (
            normalized.includes(
                "..",
            )
        ) {

            throw new Error(
                (
                    "Unsafe Terraform workspace traversal detected"
                ),
            )
        }

        return normalized
    }

    private simulatePlanChanges(
        request: (
            TerraformExecutionRequest
        ),
    ): TerraformPlanChange[] {

        const changes: (
            TerraformPlanChange[]
        ) = []

        changes.push(
            {
                changeId: (
                    crypto.randomUUID()
                ),

                resourceType: (
                    "kubernetes_deployment"
                ),

                resourceName: (
                    `${request.environment}-api`
                ),

                action: (
                    request.executionMode
                ),

                risk: (
                    request.environment
                    === DeploymentEnvironment
                    .PRODUCTION
                        ? (
                            TerraformResourceRisk
                            .HIGH
                        )
                        : (
                            TerraformResourceRisk
                            .MEDIUM
                        )
                ),

                description: (
                    "Application runtime deployment update detected"
                ),

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),
            },
        )

        if (
            request.executionMode
            === TerraformExecutionMode
            .DESTROY
        ) {

            changes.push(
                {
                    changeId: (
                        crypto.randomUUID()
                    ),

                    resourceType: (
                        "network_security_group"
                    ),

                    resourceName: (
                        "production-ingress"
                    ),

                    action: "destroy",

                    risk: (
                        TerraformResourceRisk
                        .CRITICAL
                    ),

                    description: (
                        "Critical network boundary destruction detected"
                    ),

                    metadata: {},

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                },
            )
        }

        return changes
    }

    private buildOperationalEvents(
        request: (
            TerraformExecutionRequest
        ),
        changes: (
            TerraformPlanChange[]
        ),
    ): DeploymentEvent[] {

        const events: (
            DeploymentEvent[]
        ) = []

        events.push(
            createDeploymentEvent(
                crypto.randomUUID(),

                OperationalSeverity
                .LOW,

                (
                    "Terraform validation completed"
                ),

                (
                    `Terraform ${request.executionMode} validation completed successfully`
                ),

                "terraform-runner",
            ),
        )

        for (
            const change
            of changes
        ) {

            events.push(
                createDeploymentEvent(
                    crypto.randomUUID(),

                    this
                    .mapOperationalSeverity(
                        change.risk,
                    ),

                    (
                        `Infrastructure change detected for ${change.resourceName}`
                    ),

                    change.description,

                    "terraform-plan",
                ),
            )
        }

        return events
    }

    private buildFailureResult(
        startedAt: number,
        message: string,
    ): TerraformExecutionResult {

        return {
            executionId: (
                crypto.randomUUID()
            ),

            successful: false,

            latencyMs: (
                performance.now()
                - startedAt
            ),

            metadata: {
                error: message,
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful: false,

                    error: message,

                    latencyMs: (
                        performance.now()
                        - startedAt
                    ),
                }
            },

            serialize: () => {

                return {
                    successful: false,

                    error: message,

                    latencyMs: (
                        performance.now()
                        - startedAt
                    ),
                }
            },
        }
    }

    private mapOperationalSeverity(
        risk: (
            TerraformResourceRisk
        ),
    ): OperationalSeverity {

        switch (
            risk
        ) {

            case (
                TerraformResourceRisk
                .LOW
            ):

                return (
                    OperationalSeverity
                    .LOW
                )

            case (
                TerraformResourceRisk
                .MEDIUM
            ):

                return (
                    OperationalSeverity
                    .MEDIUM
                )

            case (
                TerraformResourceRisk
                .HIGH
            ):

                return (
                    OperationalSeverity
                    .HIGH
                )

            default:

                return (
                    OperationalSeverity
                    .CRITICAL
                )
        }
    }
}


export function createTerraformRunner(
): TerraformRunner {

    const runner = (
        new TerraformRunner()
    )

    runner.activate()

    return runner
}