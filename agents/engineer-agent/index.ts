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
    EngineerAgentConfiguration,
    EngineerAgentMetrics,
    EngineerAgentStatus,
    EngineeringExecutionContext,
    EngineeringExecutionResult,
    EngineeringTask,
    EngineeringTaskType,
    ImplementationDecision,
    ImplementationDecisionType,
    ImplementationArtifact,
    TestExecutionResult,
    createEngineeringExecutionContext,
    createImplementationDecision,
} from "./types.js"

import {
    ProjectScaffolder,
    ScaffoldLanguage,
    ScaffoldTemplateType,
    createProjectScaffolder,
} from "./tools/scaffolder.js"

import {
    WorkspaceFileWriter,
    FileMutationType,
    createWorkspaceFileWriter,
} from "./tools/file_writer.js"

import {
    RepositoryBranchStrategy,
    RepositoryManager,
    RepositoryMutationType,
    createRepositoryManager,
} from "./tools/repo_manager.js"

import {
    TestFramework,
    TestGenerator,
    TestType,
    createTestGenerator,
} from "./tools/test_generator.js"


export class EngineerAgent
    extends BaseAgent {

    public readonly configuration: (
        EngineerAgentConfiguration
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

    public readonly scaffolder: (
        ProjectScaffolder
    )

    public readonly fileWriter: (
        WorkspaceFileWriter
    )

    public readonly repositoryManager: (
        RepositoryManager
    )

    public readonly testGenerator: (
        TestGenerator
    )

    public status: (
        EngineerAgentStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public generatedArtifacts: number

    public executedTests: number

    public approvedImplementations: number

    public escalatedImplementations: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            EngineerAgentConfiguration
        ),
    ) {

        super()

        this.configuration = (
            configuration
        )

        this.participant = (
            createCommunicationParticipant(
                "engineer-agent",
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

        this.scaffolder = (
            createProjectScaffolder()
        )

        this.fileWriter = (
            createWorkspaceFileWriter()
        )

        this.repositoryManager = (
            createRepositoryManager()
        )

        this.testGenerator = (
            createTestGenerator()
        )

        this.status = (
            EngineerAgentStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.generatedArtifacts = 0

        this.executedTests = 0

        this.approvedImplementations = 0

        this.escalatedImplementations = 0

        this.averageLatencyMs = 0
    }

    public async initialize(
        context?: AgentContext,
    ): Promise<void> {

        this.logger.info(
            "Initializing engineer agent",
        )

        await super.initialize(
            context,
        )

        this.status = (
            EngineerAgentStatus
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

            "Engineer agent initialized",
        )
    }

    public async executeTasks(
        tasks: EngineeringTask[],
    ): Promise<
        EngineeringExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalExecutions += 1

        const executionContext = (
            createEngineeringExecutionContext(
                this.participant,
                tasks,
                {
                    executionMode: (
                        "implementation_execution"
                    ),
                },
            )
        )

        const implementationArtifacts: (
            ImplementationArtifact[]
        ) = []

        const testResults: (
            TestExecutionResult[]
        ) = []

        const implementationDecisions: (
            ImplementationDecision[]
        ) = []

        try {

            this.status = (
                EngineerAgentStatus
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
                        implementationArtifacts,
                        testResults,
                        implementationDecisions,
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
                        implementationArtifacts,
                        testResults,
                        implementationDecisions,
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
                            "Execute engineering implementation workflow"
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
                            "Validate engineering execution determinism"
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
                    EngineerAgentStatus
                    .IMPLEMENTING
                )

                const scaffoldResult = (
                    await this
                    .scaffolder
                    .scaffoldProject(
                        task,

                        this.configuration
                        .workspaceRoot,

                        this
                        .resolveLanguage(
                            task,
                        ),

                        this
                        .resolveTemplate(
                            task,
                        ),
                    )
                )

                if (
                    scaffoldResult
                    .project
                ) {

                    for (
                        const file
                        of scaffoldResult
                            .project
                            .files
                    ) {

                        const writeResult = (
                            await this
                            .fileWriter
                            .writeFile(
                                {
                                    task,

                                    workspaceRoot: (
                                        this
                                        .configuration
                                        .workspaceRoot
                                    ),

                                    relativePath: (
                                        file
                                        .relativePath
                                    ),

                                    content: (
                                        file
                                        .content
                                    ),

                                    language: (
                                        file
                                        .language
                                    ),

                                    mutationType: (
                                        FileMutationType
                                        .CREATE
                                    ),

                                    executable: (
                                        file
                                        .executable
                                    ),
                                },
                            )
                        )

                        if (
                            writeResult
                            .artifact
                        ) {

                            implementationArtifacts
                                .push(
                                    writeResult
                                    .artifact,
                                )

                            this
                                .generatedArtifacts += 1
                        }
                    }
                }

                this.status = (
                    EngineerAgentStatus
                    .TESTING
                )

                if (
                    this
                    .configuration
                    .enableTesting
                ) {

                    const generatedTestResult = (
                        await this
                        .testGenerator
                        .generateTests(
                            {
                                task,

                                framework: (
                                    this
                                    .resolveTestFramework(
                                        task,
                                    )
                                ),

                                workspaceRoot: (
                                    this
                                    .configuration
                                    .workspaceRoot
                                ),

                                targetFiles: (
                                    task
                                    .targetFiles
                                ),

                                testTypes: (
                                    this
                                    .resolveTestTypes(
                                        task,
                                    )
                                ),
                            },
                        )
                    )

                    if (
                        generatedTestResult
                        .executionResult
                    ) {

                        testResults
                            .push(
                                generatedTestResult
                                .executionResult,
                            )

                        this
                            .executedTests += (
                                generatedTestResult
                                .executionResult
                                .totalTests
                            )
                    }
                }

                this.status = (
                    EngineerAgentStatus
                    .VALIDATING
                )

                const repository = (
                    this
                    .repositoryManager
                    .createRepositoryDescriptor(
                        "local",

                        this
                        .configuration
                        .organizationId,

                        "autocto",

                        this
                        .configuration
                        .workspaceRoot,

                        RepositoryBranchStrategy
                        .TRUNK_BASED,
                    )
                )

                const repositoryResult = (
                    await this
                    .repositoryManager
                    .executeOperation(
                        {
                            task,

                            repository,

                            targetBranch: (
                                this
                                .buildBranchName(
                                    task,
                                )
                            ),

                            affectedFiles: (
                                implementationArtifacts
                                .filter(
                                    (
                                        artifact,
                                    ) => {

                                        return (
                                            artifact
                                            .taskId
                                            === task
                                            .taskId
                                        )
                                    },
                                )
                                .map(
                                    (
                                        artifact,
                                    ) => {

                                        return (
                                            artifact
                                            .filePath
                                        )
                                    },
                                )
                            ),

                            commitMessage: (
                                this
                                .buildCommitMessage(
                                    task,
                                )
                            ),

                            mutationType: (
                                RepositoryMutationType
                                .COMMIT
                            ),
                        },
                    )
                )

                const successful = (
                    scaffoldResult
                    .successful
                    && repositoryResult
                        .successful
                )

                const decision = (
                    createImplementationDecision(
                        task.taskId,

                        successful
                            ? (
                                ImplementationDecisionType
                                .APPROVE
                            )
                            : (
                                ImplementationDecisionType
                                .ESCALATE
                            ),

                        successful
                            ? (
                                "Engineering implementation validated successfully"
                            )
                            : (
                                "Engineering implementation requires escalation due to validation or operational failure"
                            ),

                        successful,

                        task.targetFiles,
                    )
                )

                implementationDecisions
                    .push(
                        decision,
                    )

                if (
                    successful
                ) {

                    this
                        .approvedImplementations += 1

                } else {

                    this
                        .escalatedImplementations += 1
                }

                this.logger.info(
                    {
                        taskId: (
                            task.taskId
                        ),

                        successful,

                        generatedArtifacts: (
                            implementationArtifacts
                            .length
                        ),
                    },

                    "Engineering task execution completed",
                )
            }

            this.status = (
                EngineerAgentStatus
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
                    tasks,
                    implementationArtifacts,
                    testResults,
                    implementationDecisions,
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
                EngineerAgentStatus
                .FAILED
            )

            this.logger.error(
                {
                    error,
                },

                "Engineering execution failed",
            )

            for (
                const task
                of tasks
            ) {

                implementationDecisions
                    .push(
                        createImplementationDecision(
                            task.taskId,

                            ImplementationDecisionType
                            .ESCALATE,

                            (
                                error instanceof Error
                                    ? error.message
                                    : (
                                        "Unknown engineering execution failure"
                                    )
                            ),

                            false,

                            task.targetFiles,
                        ),
                    )
            }

            return (
                this
                .buildExecutionResult(
                    executionContext,
                    false,
                    tasks,
                    implementationArtifacts,
                    testResults,
                    implementationDecisions,
                    performance.now()
                    - startedAt,
                )
            )
        }
    }

    public metrics(
    ): EngineerAgentMetrics {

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

            generatedArtifacts: (
                this
                .generatedArtifacts
            ),

            executedTests: (
                this
                .executedTests
            ),

            approvedImplementations: (
                this
                .approvedImplementations
            ),

            escalatedImplementations: (
                this
                .escalatedImplementations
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

                    generatedArtifacts: (
                        this
                        .generatedArtifacts
                    ),

                    executedTests: (
                        this
                        .executedTests
                    ),

                    approvedImplementations: (
                        this
                        .approvedImplementations
                    ),

                    escalatedImplementations: (
                        this
                        .escalatedImplementations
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

                    generatedArtifacts: (
                        this
                        .generatedArtifacts
                    ),

                    executedTests: (
                        this
                        .executedTests
                    ),

                    approvedImplementations: (
                        this
                        .approvedImplementations
                    ),

                    escalatedImplementations: (
                        this
                        .escalatedImplementations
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
            EngineeringExecutionContext
        ),
        tasks: (
            EngineeringTask[]
        ),
    ) {

        const requestedCommands = (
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
        )

        const requestedTools = (
            tasks.flatMap(
                (
                    task,
                ) => {

                    return (
                        task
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
            EngineeringExecutionContext
        ),
        tasks: (
            EngineeringTask[]
        ),
    ) {

        const requestedCommands = (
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
        )

        const requestedTools = (
            tasks.flatMap(
                (
                    task,
                ) => {

                    return (
                        task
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
                    tasks,
                ),
            )
        )
    }

    private resolveLanguage(
        task: EngineeringTask,
    ): ScaffoldLanguage {

        switch (
            task.type
        ) {

            case (
                EngineeringTaskType
                .API
            ):

            case (
                EngineeringTaskType
                .INFRASTRUCTURE
            ):

                return (
                    ScaffoldLanguage
                    .PYTHON
                )

            default:

                return (
                    ScaffoldLanguage
                    .TYPESCRIPT
                )
        }
    }

    private resolveTemplate(
        task: EngineeringTask,
    ): ScaffoldTemplateType {

        switch (
            task.type
        ) {

            case (
                EngineeringTaskType
                .API
            ):

                return (
                    ScaffoldTemplateType
                    .API
                )

            case (
                EngineeringTaskType
                .AUTOMATION
            ):

                return (
                    ScaffoldTemplateType
                    .WORKER
                )

            case (
                EngineeringTaskType
                .DOCUMENTATION
            ):

                return (
                    ScaffoldTemplateType
                    .LIBRARY
                )

            default:

                return (
                    ScaffoldTemplateType
                    .SERVICE
                )
        }
    }

    private resolveTestFramework(
        task: EngineeringTask,
    ): TestFramework {

        switch (
            task.type
        ) {

            case (
                EngineeringTaskType
                .FRONTEND
                as never
            ):

                return (
                    TestFramework
                    .PLAYWRIGHT
                )

            case (
                EngineeringTaskType
                .API
            ):

                return (
                    TestFramework
                    .PYTEST
                )

            default:

                return (
                    TestFramework
                    .VITEST
                )
        }
    }

    private resolveTestTypes(
        task: EngineeringTask,
    ): TestType[] {

        const types: (
            TestType[]
        ) = [
            TestType.UNIT,
            TestType.INTEGRATION,
        ]

        if (
            task.type
            === EngineeringTaskType
            .SECURITY
        ) {

            types.push(
                TestType.SECURITY,
            )
        }

        if (
            task.type
            === EngineeringTaskType
            .API
        ) {

            types.push(
                TestType.CONTRACT,
            )
        }

        return types
    }

    private buildBranchName(
        task: EngineeringTask,
    ): string {

        const sanitized = (
            task.title
            .toLowerCase()
            .replaceAll(
                " ",
                "-",
            )
            .replaceAll(
                /[^a-z0-9-_]/g,
                "",
            )
        )

        return (
            `feature/${sanitized}`
        )
    }

    private buildCommitMessage(
        task: EngineeringTask,
    ): string {

        return (
            [
                `feat(engineer-agent): ${task.title}`,
                "",
                `task-id: ${task.taskId}`,
                `task-type: ${task.type}`,
            ]
            .join(
                "\n",
            )
        )
    }

    private buildExecutionResult(
        executionContext: (
            EngineeringExecutionContext
        ),
        successful: boolean,
        tasks: (
            EngineeringTask[]
        ),
        implementationArtifacts: (
            ImplementationArtifact[]
        ),
        testResults: (
            TestExecutionResult[]
        ),
        implementationDecisions: (
            ImplementationDecision[]
        ),
        latencyMs: number,
        policyDecision?: unknown,
        guardrailResult?: unknown,
        planningResult?: unknown,
        reactLoopResult?: unknown,
    ): EngineeringExecutionResult {

        return {
            executionId: (
                executionContext
                .executionId
            ),

            successful,

            status: (
                successful
                    ? (
                        EngineerAgentStatus
                        .COMPLETED
                    )
                    : (
                        EngineerAgentStatus
                        .FAILED
                    )
            ),

            tasks,

            implementationArtifacts,

            testResults,

            implementationDecisions,

            policyDecision: (
                policyDecision
                as EngineeringExecutionResult[
                    "policyDecision"
                ]
            ),

            guardrailResult: (
                guardrailResult
                as EngineeringExecutionResult[
                    "guardrailResult"
                ]
            ),

            planningResult: (
                planningResult
                as EngineeringExecutionResult[
                    "planningResult"
                ]
            ),

            reactLoopResult: (
                reactLoopResult
                as EngineeringExecutionResult[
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

                    artifactCount: (
                        implementationArtifacts
                        .length
                    ),

                    testCount: (
                        testResults
                        .length
                    ),

                    decisionCount: (
                        implementationDecisions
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
                                EngineerAgentStatus
                                .COMPLETED
                            )
                            : (
                                EngineerAgentStatus
                                .FAILED
                            )
                    ),

                    tasks,

                    implementationArtifacts: (
                        implementationArtifacts
                        .map(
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

                    testResults: (
                        testResults
                        .map(
                            (
                                result,
                            ) => {

                                return (
                                    result
                                    .serialize()
                                )
                            },
                        )
                    ),

                    implementationDecisions: (
                        implementationDecisions
                        .map(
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


export function createEngineerAgent(
    configuration: (
        EngineerAgentConfiguration
    ),
): EngineerAgent {

    return (
        new EngineerAgent(
            configuration,
        )
    )
}