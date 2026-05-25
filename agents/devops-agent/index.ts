import pino from "pino"

import {
    BaseAgent,
} from "../sdk/BaseAgent.js"

import {
    AgentContext,
} from "../sdk/AgentContext.js"

import {
    CommunicationParticipant,
    createCommunicationParticipant,
} from "../shared/communication/types.js"

import {
    MessageBus,
    createMessageBus,
} from "../shared/communication/message_bus.js"

import {
    createExecutionContext,
    createExecutionPolicyEngine,
    ExecutionPolicyEffect,
    ExecutionPolicyEngine,
} from "../shared/policies/execution_policy.js"

import {
    createGuardrailEngine,
    GuardrailEngine,
} from "../shared/policies/guardrails.js"

import {
    createPlanAndExecuteEngine,
    PlanAndExecuteEngine,
} from "../shared/reasoning/plan_and_execute.js"

import {
    createReactLoopEngine,
    ReactLoopEngine,
} from "../shared/reasoning/react_loop.js"

import {
    DeploymentArtifact,
    DeploymentDecision,
    DeploymentEnvironment,
    DeploymentExecutionContext,
    DeploymentExecutionResult,
    DeploymentEvent,
    DeploymentStatus,
    DeploymentStrategy,
    DevOpsAgentConfiguration,
    DevOpsAgentMetrics,
    DevOpsAgentStatus,
    InfrastructureProvider,
    InfrastructureResource,
    InfrastructureResourceType,
    OperationalSeverity,
    createDeploymentDecision,
    createDeploymentEvent,
    createDeploymentExecutionContext,
} from "./types.js"

import {
    DeploymentInvoker,
    DeploymentRuntime,
    createDeploymentInvoker,
} from "./tools/deploy_invoker.js"

import {
    HealthCheckProtocol,
    HealthChecker,
    RuntimeHealthTarget,
    createHealthChecker,
} from "./tools/health_checker.js"

import {
    TerraformExecutionMode,
    TerraformRunner,
    createTerraformRunner,
} from "./tools/terraform_runner.js"


export class DevOpsAgent
    extends BaseAgent {

    public readonly configuration: (
        DevOpsAgentConfiguration
    )

    public readonly participant: (
        CommunicationParticipant
    )

    public readonly logger: pino.Logger

    public readonly messageBus: (
        MessageBus
    )

    public readonly policyEngine: (
        ExecutionPolicyEngine
    )

    public readonly guardrailEngine: (
        GuardrailEngine
    )

    public readonly planningEngine: (
        PlanAndExecuteEngine
    )

    public readonly reactLoopEngine: (
        ReactLoopEngine
    )

    public readonly terraformRunner: (
        TerraformRunner
    )

    public readonly deploymentInvoker: (
        DeploymentInvoker
    )

    public readonly healthChecker: (
        HealthChecker
    )

    public status: (
        DevOpsAgentStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public rolledBackExecutions: number

    public deploymentsCompleted: number

    public deploymentsFailed: number

    public provisioningOperations: number

    public operationalEvents: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            DevOpsAgentConfiguration
        ),
    ) {

        super()

        this.configuration = (
            configuration
        )

        this.participant = (
            createCommunicationParticipant(
                "devops-agent",
                configuration
                .tenantId,
                configuration
                .organizationId,
                {
                    agentId: (
                        configuration
                        .agentId
                    ),

                    agentName: (
                        configuration
                        .agentName
                    ),
                },
            )
        )

        this.logger = pino(
            {
                name: (
                    configuration
                    .agentName
                ),

                level: "info",
            },
        )

        this.messageBus = (
            createMessageBus()
        )

        this.policyEngine = (
            createExecutionPolicyEngine()
        )

        this.guardrailEngine = (
            createGuardrailEngine()
        )

        this.planningEngine = (
            createPlanAndExecuteEngine()
        )

        this.reactLoopEngine = (
            createReactLoopEngine()
        )

        this.terraformRunner = (
            createTerraformRunner()
        )

        this.deploymentInvoker = (
            createDeploymentInvoker()
        )

        this.healthChecker = (
            createHealthChecker()
        )

        this.status = (
            DevOpsAgentStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.rolledBackExecutions = 0

        this.deploymentsCompleted = 0

        this.deploymentsFailed = 0

        this.provisioningOperations = 0

        this.operationalEvents = 0

        this.averageLatencyMs = 0
    }

    public async initialize(
        context?: AgentContext,
    ): Promise<void> {

        this.logger.info(
            "Initializing DevOps agent",
        )

        await super.initialize(
            context,
        )

        this.status = (
            DevOpsAgentStatus
            .ACTIVE
        )

        this.logger.info(
            {
                agentId: (
                    this
                    .configuration
                    .agentId
                ),
            },

            "DevOps agent initialized",
        )
    }

    public async executeDeploymentWorkflow(
        artifacts: (
            DeploymentArtifact[]
        ),
        resources: (
            InfrastructureResource[]
        ),
    ): Promise<
        DeploymentExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalExecutions += 1

        const tasks = (
            this
            .buildDeploymentTasks(
                artifacts,
                resources,
            )
        )

        const executionContext = (
            createDeploymentExecutionContext(
                this.participant,
                tasks,
                {
                    executionMode: (
                        "deployment_orchestration"
                    ),
                },
            )
        )

        const events: (
            DeploymentEvent[]
        ) = []

        const decisions: (
            DeploymentDecision[]
        ) = []

        try {

            this.status = (
                DevOpsAgentStatus
                .PLANNING
            )

            const policyDecision = (
                await this
                .validatePolicies(
                    executionContext,
                    tasks,
                )
            )

            if (
                policyDecision
                .effect
                === ExecutionPolicyEffect
                .DENY
            ) {

                this.failedExecutions += 1

                return (
                    this
                    .buildExecutionResult(
                        executionContext,
                        false,
                        tasks,
                        events,
                        decisions,
                        artifacts,
                        performance.now()
                        - startedAt,
                        policyDecision,
                    )
                )
            }

            const guardrailResult = (
                await this
                .validateGuardrails(
                    executionContext,
                    tasks,
                )
            )

            if (
                !guardrailResult
                .allowed
            ) {

                this.failedExecutions += 1

                return (
                    this
                    .buildExecutionResult(
                        executionContext,
                        false,
                        tasks,
                        events,
                        decisions,
                        artifacts,
                        performance.now()
                        - startedAt,
                        policyDecision,
                        guardrailResult,
                    )
                )
            }

            const planningResult = (
                await this
                .planningEngine
                .executePlan(
                    {
                        goal: (
                            "Execute deterministic infrastructure deployment workflow"
                        ),

                        context: (
                            JSON.stringify(
                                tasks,
                            )
                        ),

                        constraints: (
                            tasks.flatMap(
                                (
                                    task,
                                ) => {

                                    return (
                                        task
                                        .constraints
                                    )
                                },
                            )
                        ),
                    },
                )
            )

            const reactLoopResult = (
                await this
                .reactLoopEngine
                .run(
                    {
                        objective: (
                            "Validate deterministic deployment safety"
                        ),

                        context: (
                            JSON.stringify(
                                tasks,
                            )
                        ),

                        maxIterations: 5,
                    },
                )
            )

            for (
                const task
                of tasks
            ) {

                this.status = (
                    DevOpsAgentStatus
                    .PROVISIONING
                )

                const terraformResult = (
                    await this
                    .terraformRunner
                    .execute(
                        {
                            executionMode: (
                                TerraformExecutionMode
                                .PLAN
                            ),

                            workspacePath: (
                                `${this.configuration.workspaceRoot}/infra/${task.environment}`
                            ),

                            environment: (
                                task.environment
                            ),

                            provider: (
                                task.targetResources[0]
                                ?.provider
                                ?? InfrastructureProvider
                                .KUBERNETES
                            ),

                            autoApprove: false,

                            metadata: {
                                tenantId: (
                                    this
                                    .configuration
                                    .tenantId
                                ),

                                organizationId: (
                                    this
                                    .configuration
                                    .organizationId
                                ),
                            },
                        },
                    )
                )

                if (
                    !terraformResult
                    .successful
                ) {

                    events.push(
                        createDeploymentEvent(
                            task.taskId,

                            OperationalSeverity
                            .CRITICAL,

                            (
                                "Infrastructure provisioning validation failed"
                            ),

                            (
                                terraformResult
                                .metadata
                                .error
                                ?? (
                                    "Unknown Terraform validation failure"
                                )
                            ),

                            "terraform-runner",
                        ),
                    )

                    decisions.push(
                        createDeploymentDecision(
                            task.taskId,

                            false,

                            (
                                "Infrastructure provisioning validation failed"
                            ),

                            [
                                (
                                    "Review Terraform execution evidence"
                                ),
                            ],
                        ),
                    )

                    this.deploymentsFailed += 1

                    continue
                }

                events.push(
                    ...(
                        terraformResult
                        .artifact
                        ?.events
                        ?? []
                    ),
                )

                this.provisioningOperations += 1

                this.status = (
                    DevOpsAgentStatus
                    .DEPLOYING
                )

                const deploymentResult = (
                    await this
                    .deploymentInvoker
                    .invokeDeployment(
                        {
                            artifact: (
                                task
                                .artifact
                            ),

                            strategy: (
                                task
                                .strategy
                            ),

                            targets: (
                                this
                                .buildDeploymentTargets(
                                    task,
                                )
                            ),

                            healthChecks: (
                                this
                                .buildHealthChecks(
                                    task,
                                )
                            ),

                            trafficPercentage: (
                                task.strategy
                                === DeploymentStrategy
                                .CANARY
                                    ? 10
                                    : 100
                            ),

                            autoRollback: (
                                this
                                .configuration
                                .enableRollback
                            ),

                            metadata: {
                                tenantId: (
                                    this
                                    .configuration
                                    .tenantId
                                ),

                                organizationId: (
                                    this
                                    .configuration
                                    .organizationId
                                ),
                            },
                        },
                    )
                )

                if (
                    deploymentResult
                    .rolledBack
                ) {

                    this
                        .rolledBackExecutions += 1
                }

                if (
                    !deploymentResult
                    .successful
                ) {

                    this.deploymentsFailed += 1

                    events.push(
                        createDeploymentEvent(
                            task.taskId,

                            OperationalSeverity
                            .CRITICAL,

                            (
                                "Deployment execution failed"
                            ),

                            (
                                deploymentResult
                                .metadata
                                .error
                                ?? (
                                    "Unknown deployment failure"
                                )
                            ),

                            "deployment-invoker",
                        ),
                    )

                    decisions.push(
                        createDeploymentDecision(
                            task.taskId,

                            false,

                            (
                                "Deployment execution validation failed"
                            ),

                            [
                                (
                                    "Investigate runtime deployment instability"
                                ),
                                (
                                    "Review rollback execution evidence"
                                ),
                            ],
                        ),
                    )

                    continue
                }

                events.push(
                    ...(
                        deploymentResult
                        .artifact
                        ?.events
                        ?? []
                    ),
                )

                this.status = (
                    DevOpsAgentStatus
                    .VALIDATING
                )

                const healthResult = (
                    await this
                    .healthChecker
                    .executeHealthChecks(
                        {
                            targets: (
                                this
                                .buildRuntimeTargets(
                                    task,
                                )
                            ),

                            validateAvailability: true,

                            validateLatency: true,

                            validateObservability: (
                                this
                                .configuration
                                .enableObservability
                            ),

                            metadata: {
                                tenantId: (
                                    this
                                    .configuration
                                    .tenantId
                                ),

                                organizationId: (
                                    this
                                    .configuration
                                    .organizationId
                                ),
                            },
                        },
                    )
                )

                events.push(
                    ...(
                        healthResult
                        .artifact
                        ?.events
                        ?? []
                    ),
                )

                const approved = (
                    healthResult
                    .successful
                )

                decisions.push(
                    createDeploymentDecision(
                        task.taskId,

                        approved,

                        approved
                            ? (
                                "Deployment runtime validation completed successfully."
                            )
                            : (
                                "Runtime health validation failed."
                            ),

                        approved
                            ? [
                                (
                                    "Continue operational monitoring"
                                ),
                            ]
                            : [
                                (
                                    "Investigate runtime degradation"
                                ),
                                (
                                    "Escalate operational incident"
                                ),
                            ],
                    ),
                )

                if (
                    approved
                ) {

                    this
                        .deploymentsCompleted += 1

                } else {

                    this
                        .deploymentsFailed += 1
                }

                this.operationalEvents += (
                    events.length
                )

                this.logger.info(
                    {
                        taskId: (
                            task.taskId
                        ),

                        approved,
                    },

                    "Deployment workflow task completed",
                )
            }

            const successful = (
                decisions.every(
                    (
                        decision,
                    ) => {

                        return (
                            decision
                            .approved
                        )
                    },
                )
            )

            this.status = (
                successful
                    ? (
                        DevOpsAgentStatus
                        .COMPLETED
                    )
                    : (
                        DevOpsAgentStatus
                        .DEGRADED
                    )
            )

            if (
                successful
            ) {

                this
                    .successfulExecutions += 1

            } else {

                this
                    .failedExecutions += 1
            }

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            return (
                this
                .buildExecutionResult(
                    executionContext,
                    successful,
                    tasks,
                    events,
                    decisions,
                    artifacts,
                    latencyMs,
                    policyDecision,
                    guardrailResult,
                    planningResult,
                    reactLoopResult,
                )
            )

        } catch (error) {

            this.failedExecutions += 1

            this.status = (
                DevOpsAgentStatus
                .FAILED
            )

            this.logger.error(
                {
                    error,
                },

                "Deployment workflow execution failed",
            )

            return (
                this
                .buildExecutionResult(
                    executionContext,
                    false,
                    tasks,
                    events,
                    decisions,
                    artifacts,
                    performance.now()
                    - startedAt,
                )
            )
        }
    }

    public metrics(
    ): DevOpsAgentMetrics {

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

            rolledBackExecutions: (
                this
                .rolledBackExecutions
            ),

            deploymentsCompleted: (
                this
                .deploymentsCompleted
            ),

            deploymentsFailed: (
                this
                .deploymentsFailed
            ),

            provisioningOperations: (
                this
                .provisioningOperations
            ),

            operationalEvents: (
                this
                .operationalEvents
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

                    rolledBackExecutions: (
                        this
                        .rolledBackExecutions
                    ),

                    deploymentsCompleted: (
                        this
                        .deploymentsCompleted
                    ),

                    deploymentsFailed: (
                        this
                        .deploymentsFailed
                    ),

                    provisioningOperations: (
                        this
                        .provisioningOperations
                    ),

                    operationalEvents: (
                        this
                        .operationalEvents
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

                    rolledBackExecutions: (
                        this
                        .rolledBackExecutions
                    ),

                    deploymentsCompleted: (
                        this
                        .deploymentsCompleted
                    ),

                    deploymentsFailed: (
                        this
                        .deploymentsFailed
                    ),

                    provisioningOperations: (
                        this
                        .provisioningOperations
                    ),

                    operationalEvents: (
                        this
                        .operationalEvents
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },
        }
    }

    private async validatePolicies(
        executionContext: (
            DeploymentExecutionContext
        ),
        tasks: (
            DeploymentExecutionContext[
                "tasks"
            ]
        ),
    ) {

        const commands = (
            tasks.flatMap(
                (
                    task,
                ) => {

                    return (
                        task.commands
                    )
                },
            )
        )

        const policyContext = (
            createExecutionContext(
                executionContext
                .executionId,

                this.configuration
                .tenantId,

                this.configuration
                .organizationId,

                [
                    "terraform",
                    "deployment",
                ],

                commands,
            )
        )

        return (
            await this
            .policyEngine
            .evaluate(
                policyContext,
            )
        )
    }

    private async validateGuardrails(
        executionContext: (
            DeploymentExecutionContext
        ),
        tasks: (
            DeploymentExecutionContext[
                "tasks"
            ]
        ),
    ) {

        const commands = (
            tasks.flatMap(
                (
                    task,
                ) => {

                    return (
                        task.commands
                    )
                },
            )
        )

        const policyContext = (
            createExecutionContext(
                executionContext
                .executionId,

                this.configuration
                .tenantId,

                this.configuration
                .organizationId,

                [
                    "terraform",
                    "deployment",
                ],

                commands,
            )
        )

        return (
            await this
            .guardrailEngine
            .evaluate(
                policyContext,

                JSON.stringify(
                    tasks,
                ),
            )
        )
    }

    private buildDeploymentTasks(
        artifacts: (
            DeploymentArtifact[]
        ),
        resources: (
            InfrastructureResource[]
        ),
    ) {

        return artifacts.map(
            (
                artifact,
                index,
            ) => {

                return {
                    taskId: (
                        crypto.randomUUID()
                    ),

                    title: (
                        `Deploy ${artifact.name}`
                    ),

                    description: (
                        `Deterministic deployment workflow for ${artifact.name}`
                    ),

                    environment: (
                        index % 2 === 0
                            ? (
                                DeploymentEnvironment
                                .STAGING
                            )
                            : (
                                DeploymentEnvironment
                                .PRODUCTION
                            )
                    ),

                    strategy: (
                        this
                        .configuration
                        .enableCanaryDeployments
                            ? (
                                DeploymentStrategy
                                .CANARY
                            )
                            : (
                                DeploymentStrategy
                                .ROLLING
                            )
                    ),

                    artifact,

                    targetResources: (
                        resources
                    ),

                    commands: [
                        "terraform plan",
                        "deploy runtime",
                        "validate runtime",
                    ],

                    constraints: [
                        (
                            "rollback_required"
                        ),
                        (
                            "observability_required"
                        ),
                    ],

                    metadata: {},

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),

                    snapshot: () => {

                        return {
                            taskId: (
                                artifact
                                .artifactId
                            ),
                        }
                    },

                    serialize: () => {

                        return {
                            artifact: (
                                artifact
                                .serialize()
                            ),
                        }
                    },
                }
            },
        )
    }

    private buildDeploymentTargets(
        task: (
            DeploymentExecutionContext[
                "tasks"
            ][number]
        ),
    ) {

        return task
            .targetResources
            .map(
                (
                    resource,
                ) => {

                    return (
                        this
                        .deploymentInvoker
                        .createTarget(
                            (
                                resource.resourceType
                                === InfrastructureResourceType
                                .CONTAINER
                                    ? (
                                        DeploymentRuntime
                                        .KUBERNETES
                                    )
                                    : (
                                        DeploymentRuntime
                                        .VM
                                    )
                            ),

                            resource.environment,

                            (
                                resource.name
                            ),

                            (
                                `${resource.environment}`
                            ),

                            resource.region,
                        )
                    )
                },
            )
    }

    private buildHealthChecks(
        task: (
            DeploymentExecutionContext[
                "tasks"
            ][number]
        ),
    ) {

        return task
            .targetResources
            .map(
                (
                    resource,
                ) => {

                    return (
                        this
                        .deploymentInvoker
                        .createHealthCheck(
                            (
                                `${resource.name}-health`
                            ),

                            (
                                `https://${resource.name}/health`
                            ),

                            200,

                            5000,
                        )
                    )
                },
            )
    }

    private buildRuntimeTargets(
        task: (
            DeploymentExecutionContext[
                "tasks"
            ][number]
        ),
    ): RuntimeHealthTarget[] {

        return task
            .targetResources
            .map(
                (
                    resource,
                ) => {

                    return (
                        this
                        .healthChecker
                        .createTarget(
                            resource.name,

                            resource.environment,

                            HealthCheckProtocol
                            .HTTPS,

                            (
                                `https://${resource.name}/ready`
                            ),

                            5000,

                            200,
                        )
                    )
                },
            )
    }

    private buildExecutionResult(
        executionContext: (
            DeploymentExecutionContext
        ),
        successful: boolean,
        tasks: (
            DeploymentExecutionContext[
                "tasks"
            ]
        ),
        events: (
            DeploymentEvent[]
        ),
        decisions: (
            DeploymentDecision[]
        ),
        artifacts: (
            DeploymentArtifact[]
        ),
        latencyMs: number,
        policyDecision?: unknown,
        guardrailResult?: unknown,
        planningResult?: unknown,
        reactLoopResult?: unknown,
    ): DeploymentExecutionResult {

        return {
            executionId: (
                executionContext
                .executionId
            ),

            successful,

            status: (
                successful
                    ? (
                        DeploymentStatus
                        .SUCCESSFUL
                    )
                    : (
                        DeploymentStatus
                        .FAILED
                    )
            ),

            tasks,

            events,

            decisions,

            artifacts,

            policyDecision: (
                policyDecision
                as DeploymentExecutionResult[
                    "policyDecision"
                ]
            ),

            guardrailResult: (
                guardrailResult
                as DeploymentExecutionResult[
                    "guardrailResult"
                ]
            ),

            planningResult: (
                planningResult
                as DeploymentExecutionResult[
                    "planningResult"
                ]
            ),

            reactLoopResult: (
                reactLoopResult
                as DeploymentExecutionResult[
                    "reactLoopResult"
                ]
            ),

            latencyMs,

            metadata: {
                agentId: (
                    this
                    .configuration
                    .agentId
                ),

                organizationId: (
                    this
                    .configuration
                    .organizationId
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    executionId: (
                        executionContext
                        .executionId
                    ),

                    successful,

                    taskCount: (
                        tasks.length
                    ),

                    eventCount: (
                        events.length
                    ),

                    decisionCount: (
                        decisions.length
                    ),

                    artifactCount: (
                        artifacts.length
                    ),

                    latencyMs,
                }
            },

            serialize: () => {

                return {
                    executionId: (
                        executionContext
                        .executionId
                    ),

                    successful,

                    status: (
                        successful
                            ? (
                                DeploymentStatus
                                .SUCCESSFUL
                            )
                            : (
                                DeploymentStatus
                                .FAILED
                            )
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

                    decisions: (
                        decisions.map(
                            (
                                decision,
                            ) => {

                                return (
                                    decision
                                    .serialize()
                                )
                            },
                        )
                    ),

                    artifacts: (
                        artifacts.map(
                            (
                                artifact,
                            ) => {

                                return (
                                    artifact
                                    .serialize()
                                )
                            },
                        )
                    ),

                    policyDecision,

                    guardrailResult,

                    planningResult,

                    reactLoopResult,

                    latencyMs,

                    metadata: {
                        agentId: (
                            this
                            .configuration
                            .agentId
                        ),

                        organizationId: (
                            this
                            .configuration
                            .organizationId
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
}


export function createDevOpsAgent(
    configuration: (
        DevOpsAgentConfiguration
    ),
): DevOpsAgent {

    return (
        new DevOpsAgent(
            configuration,
        )
    )
}