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
    createExecutionPolicyEngine,
    createExecutionContext,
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
    CTOAgentConfiguration,
    CTOAgentMetrics,
    CTOAgentStatus,
    TechnicalExecutionContext,
    TechnicalExecutionResult,
    TechnicalObjective,
    ArchitectureDecision,
    ArchitectureDecisionType,
    SystemDomainType,
    createArchitectureDecision,
    createTechnicalExecutionContext,
} from "./types.js"

import {
    StackSelector,
    createStackSelector,
} from "./tools/stack_selector.js"

import {
    APIModeler,
    createAPIModeler,
} from "./tools/api_modeler.js"

import {
    SchemaDesigner,
    createSchemaDesigner,
} from "./tools/schema_designer.js"

import {
    InfrastructurePlanner,
    createInfrastructurePlanner,
} from "./tools/infra_planner.js"


export class CTOAgent
    extends BaseAgent {

    public readonly configuration: (
        CTOAgentConfiguration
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

    public readonly stackSelector: (
        StackSelector
    )

    public readonly apiModeler: (
        APIModeler
    )

    public readonly schemaDesigner: (
        SchemaDesigner
    )

    public readonly infrastructurePlanner: (
        InfrastructurePlanner
    )

    public status: (
        CTOAgentStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public approvedArchitectures: number

    public rejectedArchitectures: number

    public escalatedArchitectures: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            CTOAgentConfiguration
        ),
    ) {

        super()

        this.configuration = (
            configuration
        )

        this.participant = (
            createCommunicationParticipant(
                "cto-agent",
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

        this.stackSelector = (
            createStackSelector()
        )

        this.apiModeler = (
            createAPIModeler()
        )

        this.schemaDesigner = (
            createSchemaDesigner()
        )

        this.infrastructurePlanner = (
            createInfrastructurePlanner()
        )

        this.status = (
            CTOAgentStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.approvedArchitectures = 0

        this.rejectedArchitectures = 0

        this.escalatedArchitectures = 0

        this.averageLatencyMs = 0
    }

    public async initialize(
        context?: AgentContext,
    ): Promise<void> {

        this.logger.info(
            "Initializing CTO agent",
        )

        await super.initialize(
            context,
        )

        this.status = (
            CTOAgentStatus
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

            "CTO agent initialized",
        )
    }

    public async executeObjectives(
        objectives: (
            TechnicalObjective[]
        ),
    ): Promise<
        TechnicalExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        const executionContext = (
            createTechnicalExecutionContext(
                this.participant,
                objectives,
                {
                    executionMode: (
                        "technical_architecture"
                    ),
                },
            )
        )

        const decisions: (
            ArchitectureDecision[]
        ) = []

        this.totalExecutions += 1

        try {

            this.status = (
                CTOAgentStatus
                .ANALYZING
            )

            const policyDecision = (
                await this
                .validatePolicies(
                    executionContext,
                    objectives,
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
                        objectives,
                        decisions,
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
                    objectives,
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
                        objectives,
                        decisions,
                        performance.now()
                        - startedAt,
                        policyDecision,
                        guardrailResult,
                    )
                )
            }

            this.status = (
                CTOAgentStatus
                .ARCHITECTING
            )

            const planningResult = (
                await this
                .planningEngine
                .executePlan(
                    {
                        goal: (
                            "Generate technical architecture strategy"
                        ),

                        context: (
                            JSON.stringify(
                                objectives,
                            )
                        ),

                        constraints: (
                            objectives.flatMap(
                                (
                                    objective,
                                ) => {

                                    return (
                                        objective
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
                            "Validate technical architecture execution flow"
                        ),

                        context: (
                            JSON.stringify(
                                objectives,
                            )
                        ),

                        maxIterations: 5,
                    },
                )
            )

            for (
                const objective
                of objectives
            ) {

                const stackResult = (
                    await this
                    .stackSelector
                    .selectStack(
                        objective,
                    )
                )

                const apiResult = (
                    await this
                    .apiModeler
                    .modelAPI(
                        objective,
                    )
                )

                const schemaResult = (
                    await this
                    .schemaDesigner
                    .designSchema(
                        objective,
                    )
                )

                const infrastructureResult = (
                    await this
                    .infrastructurePlanner
                    .generatePlan(
                        objective,
                    )
                )

                const approved = (
                    stackResult
                    .successful
                    && apiResult
                        .successful
                    && schemaResult
                        .successful
                    && infrastructureResult
                        .successful
                )

                const rationale = (
                    approved
                        ? (
                            "Architecture validated successfully across stack, API, schema, and infrastructure planning"
                        )
                        : (
                            "Architecture validation failed due to planning inconsistencies or policy violations"
                        )
                )

                const decision = (
                    createArchitectureDecision(
                        objective
                        .objectiveId,

                        approved
                            ? (
                                ArchitectureDecisionType
                                .APPROVE
                            )
                            : (
                                ArchitectureDecisionType
                                .ESCALATE
                            ),

                        rationale,

                        approved,

                        [
                            objective
                            .domain,
                            SystemDomainType
                            .INFRASTRUCTURE,
                            SystemDomainType
                            .SECURITY,
                        ],

                        {
                            stackSelectionId: (
                                stackResult
                                .selectionId
                            ),

                            apiModelingId: (
                                apiResult
                                .modelingId
                            ),

                            schemaDesignId: (
                                schemaResult
                                .designId
                            ),

                            infrastructurePlanningId: (
                                infrastructureResult
                                .planningId
                            ),
                        },
                    )
                )

                decisions.push(
                    decision,
                )

                if (
                    approved
                ) {

                    this
                        .approvedArchitectures += 1

                } else {

                    this
                        .escalatedArchitectures += 1
                }

                this.logger.info(
                    {
                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        approved,

                        stackSuccessful: (
                            stackResult
                            .successful
                        ),

                        apiSuccessful: (
                            apiResult
                            .successful
                        ),

                        schemaSuccessful: (
                            schemaResult
                            .successful
                        ),

                        infrastructureSuccessful: (
                            infrastructureResult
                            .successful
                        ),
                    },

                    "Technical architecture evaluation completed",
                )
            }

            this.status = (
                CTOAgentStatus
                .COMPLETED
            )

            this.successfulExecutions += 1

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
                    true,
                    objectives,
                    decisions,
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
                CTOAgentStatus
                .FAILED
            )

            this.logger.error(
                {
                    error,
                },

                "CTO execution failed",
            )

            const escalationDecision = (
                createArchitectureDecision(
                    (
                        objectives[0]
                        ?.objectiveId
                        ?? crypto
                        .randomUUID()
                    ),

                    ArchitectureDecisionType
                    .ESCALATE,

                    (
                        error instanceof Error
                            ? error.message
                            : "Unknown technical architecture failure"
                    ),

                    false,

                    [
                        SystemDomainType
                        .INFRASTRUCTURE,
                    ],
                )
            )

            decisions.push(
                escalationDecision,
            )

            this
                .escalatedArchitectures += 1

            return (
                this
                .buildExecutionResult(
                    executionContext,
                    false,
                    objectives,
                    decisions,
                    performance.now()
                    - startedAt,
                )
            )
        }
    }

    public metrics(
    ): CTOAgentMetrics {

        return {
            totalExecutions: (
                this.totalExecutions
            ),

            successfulExecutions: (
                this
                .successfulExecutions
            ),

            failedExecutions: (
                this
                .failedExecutions
            ),

            approvedArchitectures: (
                this
                .approvedArchitectures
            ),

            rejectedArchitectures: (
                this
                .rejectedArchitectures
            ),

            escalatedArchitectures: (
                this
                .escalatedArchitectures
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

                    approvedArchitectures: (
                        this
                        .approvedArchitectures
                    ),

                    rejectedArchitectures: (
                        this
                        .rejectedArchitectures
                    ),

                    escalatedArchitectures: (
                        this
                        .escalatedArchitectures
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

                    approvedArchitectures: (
                        this
                        .approvedArchitectures
                    ),

                    rejectedArchitectures: (
                        this
                        .rejectedArchitectures
                    ),

                    escalatedArchitectures: (
                        this
                        .escalatedArchitectures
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
            TechnicalExecutionContext
        ),
        objectives: (
            TechnicalObjective[]
        ),
    ) {

        const requestedCommands = (
            objectives.flatMap(
                (
                    objective,
                ) => {

                    return (
                        objective
                        .constraints
                    )
                },
            )
        )

        const requestedTools = (
            objectives.flatMap(
                (
                    objective,
                ) => {

                    return (
                        objective
                        .requestedCapabilities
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

                requestedTools,

                requestedCommands,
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
            TechnicalExecutionContext
        ),
        objectives: (
            TechnicalObjective[]
        ),
    ) {

        const requestedCommands = (
            objectives.flatMap(
                (
                    objective,
                ) => {

                    return (
                        objective
                        .constraints
                    )
                },
            )
        )

        const requestedTools = (
            objectives.flatMap(
                (
                    objective,
                ) => {

                    return (
                        objective
                        .requestedCapabilities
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

                requestedTools,

                requestedCommands,
            )
        )

        return (
            await this
            .guardrailEngine
            .evaluate(
                policyContext,
                JSON.stringify(
                    objectives,
                ),
            )
        )
    }

    private buildExecutionResult(
        executionContext: (
            TechnicalExecutionContext
        ),
        successful: boolean,
        objectives: (
            TechnicalObjective[]
        ),
        decisions: (
            ArchitectureDecision[]
        ),
        latencyMs: number,
        policyDecision?: unknown,
        guardrailResult?: unknown,
        planningResult?: unknown,
        reactLoopResult?: unknown,
    ): TechnicalExecutionResult {

        return {
            executionId: (
                executionContext
                .executionId
            ),

            successful,

            status: (
                successful
                    ? (
                        CTOAgentStatus
                        .COMPLETED
                    )
                    : (
                        CTOAgentStatus
                        .FAILED
                    )
            ),

            objectives,

            architectureDecisions: (
                decisions
            ),

            policyDecision: (
                policyDecision
                as TechnicalExecutionResult[
                    "policyDecision"
                ]
            ),

            guardrailResult: (
                guardrailResult
                as TechnicalExecutionResult[
                    "guardrailResult"
                ]
            ),

            planningResult: (
                planningResult
                as TechnicalExecutionResult[
                    "planningResult"
                ]
            ),

            reactLoopResult: (
                reactLoopResult
                as TechnicalExecutionResult[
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

                    status: (
                        successful
                            ? (
                                CTOAgentStatus
                                .COMPLETED
                            )
                            : (
                                CTOAgentStatus
                                .FAILED
                            )
                    ),

                    objectiveCount: (
                        objectives
                        .length
                    ),

                    decisionCount: (
                        decisions
                        .length
                    ),

                    latencyMs,

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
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
                                CTOAgentStatus
                                .COMPLETED
                            )
                            : (
                                CTOAgentStatus
                                .FAILED
                            )
                    ),

                    objectives,

                    architectureDecisions: (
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


export function createCTOAgent(
    configuration: (
        CTOAgentConfiguration
    ),
): CTOAgent {

    return (
        new CTOAgent(
            configuration,
        )
    )
}