import crypto from "node:crypto"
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
    ExecutionPolicyEffect,
    ExecutionPolicyEngine,
    createExecutionContext,
    createExecutionPolicyEngine,
} from "../shared/policies/execution_policy.js"

import {
    GuardrailEngine,
    createGuardrailEngine,
} from "../shared/policies/guardrails.js"

import {
    PlanAndExecuteEngine,
    createPlanAndExecuteEngine,
} from "../shared/reasoning/plan_and_execute.js"

import {
    ReactLoopEngine,
    createReactLoopEngine,
} from "../shared/reasoning/react_loop.js"

import {
    DocumentationGenerator,
    DocumentationType,
    createDocumentationGenerator,
} from "./tools/doc_generator.js"

import {
    DiagramCreator,
    DiagramFormat,
    DiagramType,
    createDiagramCreator,
} from "./tools/diagram_creator.js"

import {
    ReportBuilder,
    ReportFormat,
    ReportType,
    createReportBuilder,
} from "./tools/report_builder.js"

import {
    ReviewArtifact,
    ReviewArtifactType,
    ReviewComment,
    ReviewDecision,
    ReviewerAgentConfiguration,
    ReviewerAgentMetrics,
    ReviewerAgentStatus,
    ReviewExecutionContext,
    ReviewExecutionResult,
    ReviewSeverity,
    ReviewStatus,
    ReviewTask,
    ReviewType,
    createReviewArtifact,
    createReviewComment,
    createReviewDecision,
    createReviewExecutionContext,
    createReviewTask,
} from "./types.js"


export class ReviewerAgent
    extends BaseAgent {

    public readonly configuration: (
        ReviewerAgentConfiguration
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

    public readonly documentationGenerator: (
        DocumentationGenerator
    )

    public readonly diagramCreator: (
        DiagramCreator
    )

    public readonly reportBuilder: (
        ReportBuilder
    )

    public status: (
        ReviewerAgentStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public approvedReviews: number

    public rejectedReviews: number

    public escalatedReviews: number

    public generatedComments: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            ReviewerAgentConfiguration
        ),
    ) {

        super()

        this.configuration = (
            configuration
        )

        this.participant = (
            createCommunicationParticipant(
                "reviewer-agent",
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

        this.documentationGenerator = (
            createDocumentationGenerator()
        )

        this.diagramCreator = (
            createDiagramCreator()
        )

        this.reportBuilder = (
            createReportBuilder()
        )

        this.status = (
            ReviewerAgentStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.approvedReviews = 0

        this.rejectedReviews = 0

        this.escalatedReviews = 0

        this.generatedComments = 0

        this.averageLatencyMs = 0
    }

    public async initialize(
        context?: AgentContext,
    ): Promise<void> {

        this.logger.info(
            "Initializing Reviewer agent",
        )

        await super.initialize(
            context,
        )

        this.status = (
            ReviewerAgentStatus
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

            "Reviewer agent initialized",
        )
    }

    public async executeReviewWorkflow(
        tasks: (
            ReviewTask[]
        ),
    ): Promise<
        ReviewExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalExecutions += 1

        const comments: (
            ReviewComment[]
        ) = []

        const decisions: (
            ReviewDecision[]
        ) = []

        const executionContext = (
            createReviewExecutionContext(
                this.participant,
                tasks,
                {
                    workflow: (
                        "review_workflow"
                    ),
                },
            )
        )

        try {

            this.status = (
                ReviewerAgentStatus
                .ANALYZING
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
                        comments,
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
                        comments,
                        decisions,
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
                            "Execute deterministic review workflow"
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
                            "Validate review governance safety"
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
                    ReviewerAgentStatus
                    .REVIEWING
                )

                const generatedComments = (
                    this
                    .performDeterministicReview(
                        task,
                    )
                )

                comments.push(
                    ...generatedComments,
                )

                this.generatedComments += (
                    generatedComments
                    .length
                )

                const criticalFindings = (
                    generatedComments.filter(
                        (
                            comment,
                        ) => {

                            return (
                                comment.severity
                                === ReviewSeverity
                                .CRITICAL
                            )
                        },
                    )
                )

                const highFindings = (
                    generatedComments.filter(
                        (
                            comment,
                        ) => {

                            return (
                                comment.severity
                                === ReviewSeverity
                                .HIGH
                            )
                        },
                    )
                )

                let decisionStatus = (
                    ReviewStatus
                    .APPROVED
                )

                let rationale = (
                    "Deterministic review validation completed successfully."
                )

                const requiredActions: (
                    string[]
                ) = []

                if (
                    criticalFindings.length > 0
                ) {

                    decisionStatus = (
                        ReviewStatus
                        .REJECTED
                    )

                    rationale = (
                        "Critical review findings prevent approval."
                    )

                    requiredActions.push(
                        (
                            "Resolve all critical review findings."
                        ),
                    )

                    this.rejectedReviews += 1

                } else if (
                    highFindings.length > 0
                ) {

                    decisionStatus = (
                        ReviewStatus
                        .CHANGES_REQUIRED
                    )

                    rationale = (
                        "High-severity findings require remediation before approval."
                    )

                    requiredActions.push(
                        (
                            "Resolve high-severity findings."
                        ),
                    )
                } else {

                    this.approvedReviews += 1
                }

                if (
                    this
                    .requiresEscalation(
                        task,
                        generatedComments,
                    )
                ) {

                    decisionStatus = (
                        ReviewStatus
                        .ESCALATED
                    )

                    rationale = (
                        "Review escalation triggered due to operational or governance risk."
                    )

                    requiredActions.push(
                        (
                            "Escalate review to governance stakeholders."
                        ),
                    )

                    this.escalatedReviews += 1
                }

                const decision = (
                    createReviewDecision(
                        task.taskId,
                        decisionStatus,
                        rationale,
                        requiredActions,
                    )
                )

                decisions.push(
                    decision,
                )

                await this
                    .generateArtifacts(
                        task,
                        generatedComments,
                        decisions,
                    )

                this.logger.info(
                    {
                        taskId: (
                            task.taskId
                        ),

                        status: (
                            decisionStatus
                        ),
                    },

                    "Review task completed",
                )
            }

            const successful = (
                decisions.every(
                    (
                        decision,
                    ) => {

                        return (
                            decision.status
                            !== ReviewStatus
                            .REJECTED
                        )
                    },
                )
            )

            if (
                successful
            ) {

                this
                    .successfulExecutions += 1

                this.status = (
                    ReviewerAgentStatus
                    .COMPLETED
                )

            } else {

                this
                    .failedExecutions += 1

                this.status = (
                    ReviewerAgentStatus
                    .DEGRADED
                )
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
                    comments,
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
                ReviewerAgentStatus
                .FAILED
            )

            this.logger.error(
                {
                    error,
                },

                "Reviewer workflow execution failed",
            )

            return (
                this
                .buildExecutionResult(
                    executionContext,
                    false,
                    comments,
                    decisions,
                    performance.now()
                    - startedAt,
                )
            )
        }
    }

    public metrics(
    ): ReviewerAgentMetrics {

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

            approvedReviews: (
                this
                .approvedReviews
            ),

            rejectedReviews: (
                this
                .rejectedReviews
            ),

            escalatedReviews: (
                this
                .escalatedReviews
            ),

            generatedComments: (
                this
                .generatedComments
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

                    approvedReviews: (
                        this
                        .approvedReviews
                    ),

                    rejectedReviews: (
                        this
                        .rejectedReviews
                    ),

                    escalatedReviews: (
                        this
                        .escalatedReviews
                    ),

                    generatedComments: (
                        this
                        .generatedComments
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

                    approvedReviews: (
                        this
                        .approvedReviews
                    ),

                    rejectedReviews: (
                        this
                        .rejectedReviews
                    ),

                    escalatedReviews: (
                        this
                        .escalatedReviews
                    ),

                    generatedComments: (
                        this
                        .generatedComments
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
            ReviewExecutionContext
        ),
        tasks: (
            ReviewTask[]
        ),
    ) {

        const commands = (
            tasks.map(
                (
                    task,
                ) => {

                    return (
                        `review ${task.reviewType}`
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
                    "review",
                    "documentation",
                    "governance",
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
            ReviewExecutionContext
        ),
        tasks: (
            ReviewTask[]
        ),
    ) {

        const commands = (
            tasks.map(
                (
                    task,
                ) => {

                    return (
                        `review ${task.reviewType}`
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
                    "review",
                    "documentation",
                    "governance",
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

    private performDeterministicReview(
        task: (
            ReviewTask
        ),
    ): ReviewComment[] {

        const comments: (
            ReviewComment[]
        ) = []

        for (
            const artifact
            of task.artifacts
        ) {

            if (
                artifact.path.includes(
                    ".env",
                )
            ) {

                comments.push(
                    createReviewComment(
                        ReviewSeverity
                        .HIGH,

                        (
                            "Sensitive configuration artifact detected"
                        ),

                        (
                            "Environment configuration file detected during review."
                        ),

                        (
                            "Validate secret redaction and secure secret management."
                        ),

                        artifact.path,
                    ),
                )
            }

            if (
                artifact.path.includes(
                    "admin",
                )
            ) {

                comments.push(
                    createReviewComment(
                        ReviewSeverity
                        .MEDIUM,

                        (
                            "Privileged execution boundary validation required"
                        ),

                        (
                            "Administrative execution path detected during review."
                        ),

                        (
                            "Validate least privilege enforcement and auditability."
                        ),

                        artifact.path,
                    ),
                )
            }

            if (
                artifact.path.includes(
                    "prod",
                )
            ) {

                comments.push(
                    createReviewComment(
                        ReviewSeverity
                        .HIGH,

                        (
                            "Production deployment validation required"
                        ),

                        (
                            "Production deployment artifact detected during review."
                        ),

                        (
                            "Validate rollback compatibility and deployment traceability."
                        ),

                        artifact.path,
                    ),
                )
            }
        }

        if (
            task.reviewType
            === ReviewType
            .SECURITY_REVIEW
            && this.configuration
            .enableSecurityReview
        ) {

            comments.push(
                createReviewComment(
                    ReviewSeverity
                    .MEDIUM,

                    (
                        "Security validation completed"
                    ),

                    (
                        "Deterministic security review workflow executed successfully."
                    ),

                    (
                        "Continue periodic dependency and runtime validation."
                    ),
                ),
            )
        }

        if (
            comments.length === 0
        ) {

            comments.push(
                createReviewComment(
                    ReviewSeverity
                    .LOW,

                    (
                        "No deterministic review findings detected"
                    ),

                    (
                        "Review completed without operationally significant findings."
                    ),

                    (
                        "Continue deterministic governance validation."
                    ),
                ),
            )
        }

        return comments
    }

    private requiresEscalation(
        task: (
            ReviewTask
        ),
        comments: (
            ReviewComment[]
        ),
    ): boolean {

        if (
            task.reviewType
            === ReviewType
            .COMPLIANCE_REVIEW
            && this.configuration
            .enableComplianceValidation
        ) {

            return comments.some(
                (
                    comment,
                ) => {

                    return (
                        comment.severity
                        === ReviewSeverity
                        .HIGH
                    )
                },
            )
        }

        return false
    }

    private async generateArtifacts(
        task: (
            ReviewTask
        ),
        comments: (
            ReviewComment[]
        ),
        decisions: (
            ReviewDecision[]
        ),
    ): Promise<void> {

        await this
            .documentationGenerator
            .generateDocumentation(
                {
                    documentationType: (
                        DocumentationType
                        .README
                    ),

                    title: (
                        `${task.title} Documentation`
                    ),

                    artifacts: (
                        task.artifacts
                    ),

                    comments,

                    includeSecuritySection: true,

                    includeDeploymentSection: true,

                    includeObservabilitySection: true,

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

        await this
            .diagramCreator
            .generateDiagram(
                {
                    diagramType: (
                        DiagramType
                        .ARCHITECTURE
                    ),

                    format: (
                        DiagramFormat
                        .MERMAID
                    ),

                    title: (
                        `${task.title} Diagram`
                    ),

                    artifacts: (
                        task.artifacts
                    ),

                    comments,

                    includeDeploymentFlows: true,

                    includeObservabilityFlows: true,

                    includeSecurityBoundaries: true,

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

        await this
            .reportBuilder
            .buildReport(
                {
                    reportType: (
                        ReportType
                        .EXECUTIVE
                    ),

                    format: (
                        ReportFormat
                        .MARKDOWN
                    ),

                    title: (
                        `${task.title} Review Report`
                    ),

                    tasks: [
                        task,
                    ],

                    comments,

                    decisions,

                    includeComplianceSummary: true,

                    includeOperationalSummary: true,

                    includeSecuritySummary: true,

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
    }

    private buildExecutionResult(
        executionContext: (
            ReviewExecutionContext
        ),
        successful: boolean,
        comments: (
            ReviewComment[]
        ),
        decisions: (
            ReviewDecision[]
        ),
        latencyMs: number,
        policyDecision?: unknown,
        guardrailResult?: unknown,
        planningResult?: unknown,
        reactLoopResult?: unknown,
    ): ReviewExecutionResult {

        return {
            executionId: (
                executionContext
                .executionId
            ),

            successful,

            status: (
                successful
                    ? (
                        ReviewerAgentStatus
                        .COMPLETED
                    )
                    : (
                        ReviewerAgentStatus
                        .FAILED
                    )
            ),

            tasks: (
                executionContext
                .tasks
            ),

            comments,

            decisions,

            policyDecision: (
                policyDecision
            ) as ReviewExecutionResult[
                "policyDecision"
            ],

            guardrailResult: (
                guardrailResult
            ) as ReviewExecutionResult[
                "guardrailResult"
            ],

            planningResult: (
                planningResult
            ) as ReviewExecutionResult[
                "planningResult"
            ],

            reactLoopResult: (
                reactLoopResult
            ) as ReviewExecutionResult[
                "reactLoopResult"
            ],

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
                        executionContext
                        .tasks
                        .length
                    ),

                    commentCount: (
                        comments.length
                    ),

                    decisionCount: (
                        decisions.length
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
                                ReviewerAgentStatus
                                .COMPLETED
                            )
                            : (
                                ReviewerAgentStatus
                                .FAILED
                            )
                    ),

                    tasks: (
                        executionContext
                        .tasks
                        .map(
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

                    comments: (
                        comments.map(
                            (
                                comment,
                            ) => {

                                return (
                                    comment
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


export function createReviewerAgent(
    configuration: (
        ReviewerAgentConfiguration
    ),
): ReviewerAgent {

    return (
        new ReviewerAgent(
            configuration,
        )
    )
}


export {
    ReviewArtifactType,
    ReviewSeverity,
    ReviewStatus,
    ReviewType,
    createReviewArtifact,
    createReviewComment,
    createReviewDecision,
    createReviewTask,
}