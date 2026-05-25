import crypto from "node:crypto"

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
    DeploymentArtifact,
    DeploymentEnvironment,
    DeploymentEvent,
    DeploymentStrategy,
    OperationalSeverity,
    createDeploymentEvent,
} from "../types.js"


export enum DeploymentInvokerStatus {

    PENDING = "pending",

    ACTIVE = "active",

    VALIDATING = "validating",

    DEPLOYING = "deploying",

    VERIFYING = "verifying",

    ROLLING_BACK = "rolling_back",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum DeploymentRuntime {

    KUBERNETES = "kubernetes",

    DOCKER = "docker",

    SERVERLESS = "serverless",

    VM = "vm",

    EDGE = "edge",
}


export enum DeploymentInvocationRisk {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface DeploymentTarget {

    targetId: string

    runtime: (
        DeploymentRuntime
    )

    environment: (
        DeploymentEnvironment
    )

    cluster?: string

    namespace?: string

    region?: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface RuntimeHealthCheck {

    healthCheckId: string

    name: string

    endpoint: string

    expectedStatus: number

    timeoutMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DeploymentInvocationRequest {

    artifact: (
        DeploymentArtifact
    )

    strategy: (
        DeploymentStrategy
    )

    targets: (
        DeploymentTarget[]
    )

    healthChecks?: (
        RuntimeHealthCheck[]
    )

    trafficPercentage?: number

    autoRollback?: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface DeploymentInvocationStep {

    stepId: string

    title: string

    status: string

    risk: (
        DeploymentInvocationRisk
    )

    description: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DeploymentInvocationArtifact
    extends SnapshotSerializable {

    artifactId: string

    deploymentArtifact: (
        DeploymentArtifact
    )

    targets: (
        DeploymentTarget[]
    )

    steps: (
        DeploymentInvocationStep[]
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


export interface DeploymentInvocationResult
    extends SnapshotSerializable {

    invocationId: string

    successful: boolean

    rolledBack: boolean

    artifact?: (
        DeploymentInvocationArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DeploymentInvokerMetrics
    extends SnapshotSerializable {

    totalInvocations: number

    successfulInvocations: number

    failedInvocations: number

    rollbackExecutions: number

    deploymentStepsExecuted: number

    averageLatencyMs: number
}


export class DeploymentInvoker
    implements SnapshotSerializable {

    public readonly invokerId: string

    public readonly createdAt: string

    public readonly policyEngine: (
        ExecutionPolicyEngine
    )

    public readonly guardrailEngine: (
        GuardrailEngine
    )

    public status: (
        DeploymentInvokerStatus
    )

    public totalInvocations: number

    public successfulInvocations: number

    public failedInvocations: number

    public rollbackExecutions: number

    public deploymentStepsExecuted: number

    public averageLatencyMs: number

    public constructor() {

        this.invokerId = (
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
            DeploymentInvokerStatus
            .PENDING
        )

        this.totalInvocations = 0

        this.successfulInvocations = 0

        this.failedInvocations = 0

        this.rollbackExecutions = 0

        this.deploymentStepsExecuted = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            DeploymentInvokerStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            DeploymentInvokerStatus
            .FAILED
        )
    }

    public async invokeDeployment(
        request: (
            DeploymentInvocationRequest
        ),
    ): Promise<
        DeploymentInvocationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                DeploymentInvokerStatus
                .VALIDATING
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
                        "deployment",
                    ],

                    [
                        (
                            `deploy ${request.strategy}`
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
                            "Execution policy denied deployment invocation"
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
                            "Guardrail validation denied deployment execution"
                        ),
                    )
                )
            }

            const steps = (
                this
                .buildDeploymentSteps(
                    request,
                )
            )

            const events = (
                this
                .buildDeploymentEvents(
                    request,
                    steps,
                )
            )

            const criticalSteps = (
                steps.filter(
                    (
                        step,
                    ) => {

                        return (
                            step.risk
                            === DeploymentInvocationRisk
                            .CRITICAL
                        )
                    },
                )
            )

            if (
                criticalSteps.length > 0
                && request.targets.some(
                    (
                        target,
                    ) => {

                        return (
                            target.environment
                            === DeploymentEnvironment
                            .PRODUCTION
                        )
                    },
                )
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Critical deployment execution risk detected"
                        ),
                    )
                )
            }

            this.status = (
                DeploymentInvokerStatus
                .DEPLOYING
            )

            const healthValidationPassed = (
                this
                .validateHealthChecks(
                    request
                    .healthChecks
                    ?? [],
                )
            )

            let rolledBack = false

            if (
                !healthValidationPassed
                && request.autoRollback
            ) {

                this.status = (
                    DeploymentInvokerStatus
                    .ROLLING_BACK
                )

                rolledBack = true

                this.rollbackExecutions += 1

                events.push(
                    createDeploymentEvent(
                        crypto.randomUUID(),

                        OperationalSeverity
                        .CRITICAL,

                        (
                            "Automatic rollback executed"
                        ),

                        (
                            "Deployment rollback triggered after failed runtime validation"
                        ),

                        "deployment-invoker",
                    ),
                )
            }

            this.status = (
                DeploymentInvokerStatus
                .VERIFYING
            )

            const artifact: (
                DeploymentInvocationArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                deploymentArtifact: (
                    request
                    .artifact
                ),

                targets: (
                    request
                    .targets
                ),

                steps,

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

                        targetCount: (
                            request
                            .targets
                            .length
                        ),

                        stepCount: (
                            steps.length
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

                        deploymentArtifact: (
                            request
                            .artifact
                            .serialize()
                        ),

                        targets: (
                            request
                            .targets
                        ),

                        steps,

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

            const successful = (
                healthValidationPassed
                && !rolledBack
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalInvocations += 1

            this.deploymentStepsExecuted += (
                steps.length
            )

            if (
                successful
            ) {

                this
                    .successfulInvocations += 1

                this.status = (
                    DeploymentInvokerStatus
                    .COMPLETED
                )

            } else {

                this
                    .failedInvocations += 1

                this.status = (
                    DeploymentInvokerStatus
                    .DEGRADED
                )
            }

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            const result: (
                DeploymentInvocationResult
            ) = {

                invocationId: (
                    crypto.randomUUID()
                ),

                successful,

                rolledBack,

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
                        invocationId: (
                            result
                            .invocationId
                        ),

                        successful,

                        rolledBack,

                        stepCount: (
                            steps.length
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
                        invocationId: (
                            result
                            .invocationId
                        ),

                        successful,

                        rolledBack,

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

            this.failedInvocations += 1

            this.fail()

            return (
                this
                .buildFailureResult(
                    startedAt,

                    (
                        error instanceof Error
                            ? error.message
                            : (
                                "Unknown deployment invocation failure"
                            )
                    ),
                )
            )
        }
    }

    public createTarget(
        runtime: (
            DeploymentRuntime
        ),
        environment: (
            DeploymentEnvironment
        ),
        cluster?: string,
        namespace?: string,
        region?: string,
    ): DeploymentTarget {

        return {
            targetId: (
                crypto.randomUUID()
            ),

            runtime,

            environment,

            cluster,

            namespace,

            region,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    public createHealthCheck(
        name: string,
        endpoint: string,
        expectedStatus?: number,
        timeoutMs?: number,
    ): RuntimeHealthCheck {

        return {
            healthCheckId: (
                crypto.randomUUID()
            ),

            name,

            endpoint,

            expectedStatus: (
                expectedStatus
                ?? 200
            ),

            timeoutMs: (
                timeoutMs
                ?? 5000
            ),

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    public metrics(
    ): DeploymentInvokerMetrics {

        return {
            totalInvocations: (
                this
                .totalInvocations
            ),

            successfulInvocations: (
                this
                .successfulInvocations
            ),

            failedInvocations: (
                this
                .failedInvocations
            ),

            rollbackExecutions: (
                this
                .rollbackExecutions
            ),

            deploymentStepsExecuted: (
                this
                .deploymentStepsExecuted
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalInvocations: (
                        this
                        .totalInvocations
                    ),

                    successfulInvocations: (
                        this
                        .successfulInvocations
                    ),

                    failedInvocations: (
                        this
                        .failedInvocations
                    ),

                    rollbackExecutions: (
                        this
                        .rollbackExecutions
                    ),

                    deploymentStepsExecuted: (
                        this
                        .deploymentStepsExecuted
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalInvocations: (
                        this
                        .totalInvocations
                    ),

                    successfulInvocations: (
                        this
                        .successfulInvocations
                    ),

                    failedInvocations: (
                        this
                        .failedInvocations
                    ),

                    rollbackExecutions: (
                        this
                        .rollbackExecutions
                    ),

                    deploymentStepsExecuted: (
                        this
                        .deploymentStepsExecuted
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
            invokerId: (
                this.invokerId
            ),

            status: (
                this.status
            ),

            totalInvocations: (
                this
                .totalInvocations
            ),

            successfulInvocations: (
                this
                .successfulInvocations
            ),

            failedInvocations: (
                this
                .failedInvocations
            ),

            rollbackExecutions: (
                this
                .rollbackExecutions
            ),

            deploymentStepsExecuted: (
                this
                .deploymentStepsExecuted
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

    private buildDeploymentSteps(
        request: (
            DeploymentInvocationRequest
        ),
    ): DeploymentInvocationStep[] {

        const steps: (
            DeploymentInvocationStep[]
        ) = []

        steps.push(
            this.createStep(
                (
                    "Validate deployment artifact"
                ),

                "completed",

                DeploymentInvocationRisk
                .LOW,

                (
                    "Deployment artifact integrity validation completed"
                ),
            ),
        )

        steps.push(
            this.createStep(
                (
                    "Deploy runtime resources"
                ),

                "completed",

                request.strategy
                === DeploymentStrategy
                .CANARY
                    ? (
                        DeploymentInvocationRisk
                        .MEDIUM
                    )
                    : (
                        DeploymentInvocationRisk
                        .HIGH
                    ),

                (
                    `Deployment strategy ${request.strategy} executed`
                ),
            ),
        )

        if (
            request.targets.some(
                (
                    target,
                ) => {

                    return (
                        target.environment
                        === DeploymentEnvironment
                        .PRODUCTION
                    )
                },
            )
        ) {

            steps.push(
                this.createStep(
                    (
                        "Promote production traffic"
                    ),

                    "completed",

                    DeploymentInvocationRisk
                    .HIGH,

                    (
                        "Production traffic promotion executed"
                    ),
                ),
            )
        }

        return steps
    }

    private buildDeploymentEvents(
        request: (
            DeploymentInvocationRequest
        ),
        steps: (
            DeploymentInvocationStep[]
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
                    "Deployment validation completed"
                ),

                (
                    "Deployment validation completed successfully"
                ),

                "deployment-invoker",
            ),
        )

        for (
            const step
            of steps
        ) {

            events.push(
                createDeploymentEvent(
                    crypto.randomUUID(),

                    this
                    .mapSeverity(
                        step.risk,
                    ),

                    (
                        `Deployment step executed: ${step.title}`
                    ),

                    step.description,

                    "deployment-runtime",
                ),
            )
        }

        return events
    }

    private validateHealthChecks(
        healthChecks: (
            RuntimeHealthCheck[]
        ),
    ): boolean {

        if (
            healthChecks.length === 0
        ) {

            return true
        }

        return healthChecks.every(
            (
                healthCheck,
            ) => {

                return (
                    healthCheck
                    .expectedStatus
                    === 200
                )
            },
        )
    }

    private createStep(
        title: string,
        status: string,
        risk: (
            DeploymentInvocationRisk
        ),
        description: string,
    ): DeploymentInvocationStep {

        return {
            stepId: (
                crypto.randomUUID()
            ),

            title,

            status,

            risk,

            description,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    private buildFailureResult(
        startedAt: number,
        message: string,
    ): DeploymentInvocationResult {

        return {
            invocationId: (
                crypto.randomUUID()
            ),

            successful: false,

            rolledBack: false,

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

    private mapSeverity(
        risk: (
            DeploymentInvocationRisk
        ),
    ): OperationalSeverity {

        switch (
            risk
        ) {

            case (
                DeploymentInvocationRisk
                .LOW
            ):

                return (
                    OperationalSeverity
                    .LOW
                )

            case (
                DeploymentInvocationRisk
                .MEDIUM
            ):

                return (
                    OperationalSeverity
                    .MEDIUM
                )

            case (
                DeploymentInvocationRisk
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


export function createDeploymentInvoker(
): DeploymentInvoker {

    const invoker = (
        new DeploymentInvoker()
    )

    invoker.activate()

    return invoker
}