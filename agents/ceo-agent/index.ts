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
    ExecutionPolicyEngine,
    ExecutionPolicyEffect,
} from "../shared/policies/execution_policy.js"

import {
    createGuardrailEngine,
    GuardrailEngine,
} from "../shared/policies/guardrails.js"

import {
    CEOAgentConfiguration,
    CEOAgentMetrics,
    CEOAgentStatus,
    CEOExecutionContext,
    CEOExecutionResult,
    CEOObjective,
    DelegationAssignment,
    ExecutiveDecision,
    ExecutiveDecisionType,
    createCEOExecutionContext,
    createDelegationAssignment,
    createExecutiveDecision,
} from "./types.js"

import {
    CEOChainOfThoughtEngine,
    createCEOChainOfThoughtEngine,
} from "./reasoning/chain_of_thought.js"

import {
    PriorityRanker,
    createPriorityRanker,
} from "./tools/priority_ranker.js"

import {
    RoadmapBuilder,
    createRoadmapBuilder,
} from "./tools/roadmap_builder.js"

import {
    MilestoneDecomposer,
    createMilestoneDecomposer,
} from "./tools/milestone_decomposer.js"


export class CEOAgent
    extends BaseAgent {

    public readonly configuration: (
        CEOAgentConfiguration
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

    public readonly reasoningEngine: (
        CEOChainOfThoughtEngine
    )

    public readonly priorityRanker: (
        PriorityRanker
    )

    public readonly roadmapBuilder: (
        RoadmapBuilder
    )

    public readonly milestoneDecomposer: (
        MilestoneDecomposer
    )

    public status: (
        CEOAgentStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public delegatedExecutions: number

    public approvedDecisions: number

    public rejectedDecisions: number

    public escalatedDecisions: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            CEOAgentConfiguration
        ),
    ) {

        super()

        this.configuration = (
            configuration
        )

        this.participant = (
            createCommunicationParticipant(
                "ceo-agent",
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

        this.reasoningEngine = (
            createCEOChainOfThoughtEngine()
        )

        this.priorityRanker = (
            createPriorityRanker()
        )

        this.roadmapBuilder = (
            createRoadmapBuilder()
        )

        this.milestoneDecomposer = (
            createMilestoneDecomposer()
        )

        this.status = (
            CEOAgentStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.delegatedExecutions = 0

        this.approvedDecisions = 0

        this.rejectedDecisions = 0

        this.escalatedDecisions = 0

        this.averageLatencyMs = 0
    }

    public async initialize(
        context?: AgentContext,
    ): Promise<void> {

        this.logger.info(
            "Initializing CEO agent",
        )

        await super.initialize(
            context,
        )

        this.status = (
            CEOAgentStatus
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

            "CEO agent initialized",
        )
    }

    public async executeObjectives(
        objectives: CEOObjective[],
    ): Promise<
        CEOExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        const executionContext = (
            createCEOExecutionContext(
                this.participant,
                objectives,
                {
                    delegationStrategy: (
                        this
                        .configuration
                        .delegationStrategy
                    ),
                },
            )
        )

        const assignments: (
            DelegationAssignment[]
        ) = []

        const decisions: (
            ExecutiveDecision[]
        ) = []

        this.totalExecutions += 1

        try {

            this.status = (
                CEOAgentStatus
                .THINKING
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
                        assignments,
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
                        assignments,
                        decisions,
                        performance.now()
                        - startedAt,
                        policyDecision,
                        guardrailResult,
                    )
                )
            }

            this.status = (
                CEOAgentStatus
                .PLANNING
            )

            const rankingResult = (
                await this
                .priorityRanker
                .rankObjectives(
                    objectives,
                )
            )

            const roadmapResult = (
                await this
                .roadmapBuilder
                .buildRoadmap(
                    "Strategic Execution Roadmap",
                    (
                        "Executive roadmap generated by CEO agent"
                    ),
                    objectives,
                )
            )

            for (
                const rankedObjective
                of rankingResult
                .rankedObjectives
            ) {

                const objective = (
                    rankedObjective
                    .objective
                )

                const reasoningResult = (
                    await this
                    .reasoningEngine
                    .reason(
                        {
                            executionId: (
                                executionContext
                                .executionId
                            ),

                            objective,

                            organizationId: (
                                this
                                .configuration
                                .organizationId
                            ),

                            tenantId: (
                                this
                                .configuration
                                .tenantId
                            ),

                            metadata: {},
                        },
                    )
                )

                const decompositionResult = (
                    await this
                    .milestoneDecomposer
                    .decomposeObjective(
                        objective,
                    )
                )

                this.logger.info(
                    {
                        objectiveId: (
                            objective
                            .objectiveId
                        ),

                        reasoningSuccessful: (
                            reasoningResult
                            .successful
                        ),

                        tasks: (
                            decompositionResult
                            .totalTasks
                        ),
                    },

                    "Objective reasoning and decomposition completed",
                )

                const assignment = (
                    createDelegationAssignment(
                        objective
                        .objectiveId,
                        (
                            "specialized-agent"
                        ),
                        (
                            "execution-agent"
                        ),
                        (
                            "Execute delegated milestone tasks"
                        ),
                        (
                            this
                            .configuration
                            .delegationStrategy
                        ),
                    )
                )

                assignments.push(
                    assignment,
                )

                this
                    .delegatedExecutions += 1

                const decision = (
                    createExecutiveDecision(
                        objective
                        .objectiveId,
                        ExecutiveDecisionType
                        .APPROVE,
                        (
                            "Objective approved for delegated execution"
                        ),
                        true,
                    )
                )

                decisions.push(
                    decision,
                )

                this
                    .approvedDecisions += 1
            }

            this.logger.info(
                {
                    roadmapId: (
                        roadmapResult
                        .roadmap
                        ?.roadmapId
                    ),

                    milestones: (
                        roadmapResult
                        .totalMilestones
                    ),
                },

                "Strategic roadmap generated",
            )

            this.status = (
                CEOAgentStatus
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
                    assignments,
                    decisions,
                    latencyMs,
                    policyDecision,
                    guardrailResult,
                )
            )

        } catch (error) {

            this.failedExecutions += 1

            this.status = (
                CEOAgentStatus
                .FAILED
            )

            this.logger.error(
                {
                    error,
                },

                "CEO execution failed",
            )

            const escalationDecision = (
                createExecutiveDecision(
                    (
                        objectives[0]
                        ?.objectiveId
                        ?? crypto
                        .randomUUID()
                    ),
                    ExecutiveDecisionType
                    .ESCALATE,
                    (
                        error instanceof Error
                            ? error.message
                            : "Unknown execution failure"
                    ),
                    false,
                )
            )

            decisions.push(
                escalationDecision,
            )

            this
                .escalatedDecisions += 1

            return (
                this
                .buildExecutionResult(
                    executionContext,
                    false,
                    objectives,
                    assignments,
                    decisions,
                    performance.now()
                    - startedAt,
                )
            )
        }
    }

    public metrics(
    ): CEOAgentMetrics {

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

            delegatedExecutions: (
                this
                .delegatedExecutions
            ),

            approvedDecisions: (
                this
                .approvedDecisions
            ),

            rejectedDecisions: (
                this
                .rejectedDecisions
            ),

            escalatedDecisions: (
                this
                .escalatedDecisions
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

                    delegatedExecutions: (
                        this
                        .delegatedExecutions
                    ),

                    approvedDecisions: (
                        this
                        .approvedDecisions
                    ),

                    rejectedDecisions: (
                        this
                        .rejectedDecisions
                    ),

                    escalatedDecisions: (
                        this
                        .escalatedDecisions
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

                    delegatedExecutions: (
                        this
                        .delegatedExecutions
                    ),

                    approvedDecisions: (
                        this
                        .approvedDecisions
                    ),

                    rejectedDecisions: (
                        this
                        .rejectedDecisions
                    ),

                    escalatedDecisions: (
                        this
                        .escalatedDecisions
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
            CEOExecutionContext
        ),
        objectives: (
            CEOObjective[]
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
            CEOExecutionContext
        ),
        objectives: (
            CEOObjective[]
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
            CEOExecutionContext
        ),
        successful: boolean,
        objectives: (
            CEOObjective[]
        ),
        assignments: (
            DelegationAssignment[]
        ),
        decisions: (
            ExecutiveDecision[]
        ),
        latencyMs: number,
        policyDecision?: unknown,
        guardrailResult?: unknown,
    ): CEOExecutionResult {

        return {
            executionId: (
                executionContext
                .executionId
            ),

            successful,

            status: (
                successful
                    ? (
                        CEOAgentStatus
                        .COMPLETED
                    )
                    : (
                        CEOAgentStatus
                        .FAILED
                    )
            ),

            objectives,

            assignments,

            decisions,

            policyDecision: (
                policyDecision
                as CEOExecutionResult[
                    "policyDecision"
                ]
            ),

            guardrailResult: (
                guardrailResult
                as CEOExecutionResult[
                    "guardrailResult"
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
                                CEOAgentStatus
                                .COMPLETED
                            )
                            : (
                                CEOAgentStatus
                                .FAILED
                            )
                    ),

                    objectiveCount: (
                        objectives
                        .length
                    ),

                    assignmentCount: (
                        assignments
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
                                CEOAgentStatus
                                .COMPLETED
                            )
                            : (
                                CEOAgentStatus
                                .FAILED
                            )
                    ),

                    objectives,

                    assignments,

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

                    policyDecision,

                    guardrailResult,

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


export function createCEOAgent(
    configuration: (
        CEOAgentConfiguration
    ),
): CEOAgent {

    return (
        new CEOAgent(
            configuration,
        )
    )
}