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
    SecurityAgentConfiguration,
    SecurityAgentMetrics,
    SecurityAgentStatus,
    SecurityArtifact,
    SecurityDecision,
    SecurityDecisionType,
    SecurityExecutionContext,
    SecurityExecutionResult,
    SecurityFinding,
    SecuritySeverity,
    SecurityTask,
    SecurityTaskType,
    createSecurityDecision,
    createSecurityExecutionContext,
} from "./types.js"

import {
    ScanTarget,
    ScanTargetType,
    ScannerEngineType,
    SecurityScannerTools,
    createSecurityScannerTools,
} from "./tools/scanner_tools.js"

import {
    SbomComponent,
    SbomComponentType,
    SbomFormat,
    SbomGenerator,
    createSbomGenerator,
} from "./tools/sbom_generator.js"

import {
    VulnerabilityLookupService,
    VulnerabilityPackage,
    VulnerabilitySource,
    createVulnerabilityLookupService,
} from "./tools/vuln_lookup.js"


export class SecurityAgent
    extends BaseAgent {

    public readonly configuration: (
        SecurityAgentConfiguration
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

    public readonly scannerTools: (
        SecurityScannerTools
    )

    public readonly vulnerabilityLookup: (
        VulnerabilityLookupService
    )

    public readonly sbomGenerator: (
        SbomGenerator
    )

    public status: (
        SecurityAgentStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public findingsDetected: number

    public remediationsRequired: number

    public escalatedIncidents: number

    public approvedExecutions: number

    public deniedExecutions: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            SecurityAgentConfiguration
        ),
    ) {

        super()

        this.configuration = (
            configuration
        )

        this.participant = (
            createCommunicationParticipant(
                "security-agent",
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

        this.scannerTools = (
            createSecurityScannerTools()
        )

        this.vulnerabilityLookup = (
            createVulnerabilityLookupService()
        )

        this.sbomGenerator = (
            createSbomGenerator()
        )

        this.status = (
            SecurityAgentStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.findingsDetected = 0

        this.remediationsRequired = 0

        this.escalatedIncidents = 0

        this.approvedExecutions = 0

        this.deniedExecutions = 0

        this.averageLatencyMs = 0
    }

    public async initialize(
        context?: AgentContext,
    ): Promise<void> {

        this.logger.info(
            "Initializing security agent",
        )

        await super.initialize(
            context,
        )

        this.status = (
            SecurityAgentStatus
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

            "Security agent initialized",
        )
    }

    public async executeSecurityWorkflow(
        tasks: SecurityTask[],
    ): Promise<
        SecurityExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalExecutions += 1

        const executionContext = (
            createSecurityExecutionContext(
                this.participant,
                tasks,
                {
                    executionMode: (
                        "security_validation"
                    ),
                },
            )
        )

        const findings: (
            SecurityFinding[]
        ) = []

        const artifacts: (
            SecurityArtifact[]
        ) = []

        const decisions: (
            SecurityDecision[]
        ) = []

        try {

            this.status = (
                SecurityAgentStatus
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

                this.deniedExecutions += 1

                this.failedExecutions += 1

                return (
                    this
                    .buildExecutionResult(
                        executionContext,
                        false,
                        tasks,
                        findings,
                        artifacts,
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

                this.deniedExecutions += 1

                this.failedExecutions += 1

                return (
                    this
                    .buildExecutionResult(
                        executionContext,
                        false,
                        tasks,
                        findings,
                        artifacts,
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
                            "Execute security validation workflow"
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
                            "Validate deterministic security enforcement"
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
                    SecurityAgentStatus
                    .VALIDATING
                )

                const scanTargets = (
                    this
                    .buildScanTargets(
                        task,
                    )
                )

                const scanResult = (
                    await this
                    .scannerTools
                    .executeScan(
                        {
                            task,

                            engine: (
                                this
                                .resolveScannerEngine(
                                    task,
                                )
                            ),

                            targets: (
                                scanTargets
                            ),
                        },
                    )
                )

                if (
                    scanResult
                    .artifact
                ) {

                    findings.push(
                        ...scanResult
                        .artifact
                        .findings,
                    )
                }

                this.status = (
                    SecurityAgentStatus
                    .ANALYZING
                )

                const vulnerabilityResult = (
                    await this
                    .vulnerabilityLookup
                    .lookupVulnerabilities(
                        {
                            task,

                            packages: (
                                this
                                .buildVulnerabilityPackages(
                                    task,
                                )
                            ),

                            sources: [
                                VulnerabilitySource
                                .OSV,

                                VulnerabilitySource
                                .GITHUB_ADVISORY,
                            ],
                        },
                    )
                )

                if (
                    vulnerabilityResult
                    .artifact
                ) {

                    findings.push(
                        ...vulnerabilityResult
                        .artifact
                        .findings,
                    )
                }

                this.status = (
                    SecurityAgentStatus
                    .AUDITING
                )

                const sbomResult = (
                    await this
                    .sbomGenerator
                    .generateSbom(
                        {
                            task,

                            projectName: (
                                `autocto-${task.taskId}`
                            ),

                            projectVersion: "0.1.0",

                            format: (
                                SbomFormat
                                .CYCLONEDX
                            ),

                            components: (
                                this
                                .buildSbomComponents(
                                    task,
                                )
                            ),
                        },
                    )
                )

                if (
                    sbomResult
                    .artifact
                ) {

                    artifacts.push(
                        sbomResult
                        .artifact
                        .securityArtifact,
                    )

                    findings.push(
                        ...sbomResult
                        .artifact
                        .findings,
                    )
                }

                const taskFindings = (
                    findings.filter(
                        (
                            finding,
                        ) => {

                            return (
                                finding
                                .taskId
                                === task
                                .taskId
                            )
                        },
                    )
                )

                const criticalFindings = (
                    taskFindings
                    .filter(
                        (
                            finding,
                        ) => {

                            return (
                                finding
                                .severity
                                === SecuritySeverity
                                .CRITICAL
                            )
                        },
                    )
                )

                const highFindings = (
                    taskFindings
                    .filter(
                        (
                            finding,
                        ) => {

                            return (
                                finding
                                .severity
                                === SecuritySeverity
                                .HIGH
                            )
                        },
                    )
                )

                const approved = (
                    criticalFindings
                    .length === 0
                )

                const decision = (
                    createSecurityDecision(
                        task.taskId,

                        approved
                            ? (
                                SecurityDecisionType
                                .APPROVE
                            )
                            : (
                                SecurityDecisionType
                                .DENY
                            ),

                        approved
                            ? (
                                "Security validation completed successfully with acceptable operational risk."
                            )
                            : (
                                "Critical security findings prevent operational approval."
                            ),

                        approved,

                        taskFindings.map(
                            (
                                finding,
                            ) => {

                                return (
                                    finding
                                    .remediation
                                )
                            },
                        ),
                    )
                )

                decisions.push(
                    decision,
                )

                this.findingsDetected += (
                    taskFindings
                    .length
                )

                this.remediationsRequired += (
                    highFindings
                    .length
                    + criticalFindings
                    .length
                )

                if (
                    approved
                ) {

                    this
                        .approvedExecutions += 1

                } else {

                    this
                        .deniedExecutions += 1

                    this
                        .escalatedIncidents += 1
                }

                this.logger.info(
                    {
                        taskId: (
                            task.taskId
                        ),

                        approved,

                        findings: (
                            taskFindings
                            .length
                        ),
                    },

                    "Security task execution completed",
                )
            }

            this.status = (
                SecurityAgentStatus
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
                    findings,
                    artifacts,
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
                SecurityAgentStatus
                .FAILED
            )

            this.logger.error(
                {
                    error,
                },

                "Security execution failed",
            )

            for (
                const task
                of tasks
            ) {

                decisions.push(
                    createSecurityDecision(
                        task.taskId,

                        SecurityDecisionType
                        .ESCALATE,

                        (
                            error instanceof Error
                                ? error.message
                                : (
                                    "Unknown security execution failure"
                                )
                        ),

                        false,

                        [
                            (
                                "Escalate incident for deterministic manual investigation"
                            ),
                        ],
                    ),
                )
            }

            return (
                this
                .buildExecutionResult(
                    executionContext,
                    false,
                    tasks,
                    findings,
                    artifacts,
                    decisions,
                    performance.now()
                    - startedAt,
                )
            )
        }
    }

    public metrics(
    ): SecurityAgentMetrics {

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

            findingsDetected: (
                this
                .findingsDetected
            ),

            remediationsRequired: (
                this
                .remediationsRequired
            ),

            escalatedIncidents: (
                this
                .escalatedIncidents
            ),

            approvedExecutions: (
                this
                .approvedExecutions
            ),

            deniedExecutions: (
                this
                .deniedExecutions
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

                    findingsDetected: (
                        this
                        .findingsDetected
                    ),

                    remediationsRequired: (
                        this
                        .remediationsRequired
                    ),

                    escalatedIncidents: (
                        this
                        .escalatedIncidents
                    ),

                    approvedExecutions: (
                        this
                        .approvedExecutions
                    ),

                    deniedExecutions: (
                        this
                        .deniedExecutions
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

                    findingsDetected: (
                        this
                        .findingsDetected
                    ),

                    remediationsRequired: (
                        this
                        .remediationsRequired
                    ),

                    escalatedIncidents: (
                        this
                        .escalatedIncidents
                    ),

                    approvedExecutions: (
                        this
                        .approvedExecutions
                    ),

                    deniedExecutions: (
                        this
                        .deniedExecutions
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
            SecurityExecutionContext
        ),
        tasks: (
            SecurityTask[]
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
            SecurityExecutionContext
        ),
        tasks: (
            SecurityTask[]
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

    private buildScanTargets(
        task: SecurityTask,
    ): ScanTarget[] {

        return task
            .targetResources
            .map(
                (
                    resource,
                ) => {

                    return (
                        this
                        .scannerTools
                        .createScanTarget(
                            this
                            .resolveTargetType(
                                resource,
                            ),

                            resource,

                            true,
                        )
                    )
                },
            )
    }

    private resolveScannerEngine(
        task: SecurityTask,
    ): ScannerEngineType {

        switch (
            task.type
        ) {

            case (
                SecurityTaskType
                .SECRET_SCANNING
            ):

                return (
                    ScannerEngineType
                    .SECRET_SCANNER
                )

            case (
                SecurityTaskType
                .COMPLIANCE_AUDIT
            ):

                return (
                    ScannerEngineType
                    .POLICY_SCANNER
                )

            case (
                SecurityTaskType
                .VULNERABILITY_ANALYSIS
            ):

                return (
                    ScannerEngineType
                    .DEPENDENCY_AUDITOR
                )

            default:

                return (
                    ScannerEngineType
                    .SEMGREP
                )
        }
    }

    private resolveTargetType(
        resource: string,
    ): ScanTargetType {

        if (
            resource.endsWith(
                ".tf",
            )
            || resource.includes(
                "k8s",
            )
        ) {

            return (
                ScanTargetType
                .INFRASTRUCTURE
            )
        }

        if (
            resource.includes(
                "package.json",
            )
            || resource.includes(
                "requirements.txt",
            )
        ) {

            return (
                ScanTargetType
                .DEPENDENCY_MANIFEST
            )
        }

        if (
            resource.endsWith(
                ".yaml",
            )
            || resource.endsWith(
                ".json",
            )
        ) {

            return (
                ScanTargetType
                .CONFIGURATION
            )
        }

        return (
            ScanTargetType
            .SOURCE_CODE
        )
    }

    private buildVulnerabilityPackages(
        task: SecurityTask,
    ): VulnerabilityPackage[] {

        return task
            .targetResources
            .filter(
                (
                    resource,
                ) => {

                    return (
                        resource.includes(
                            "package.json",
                        )
                        || resource.includes(
                            "requirements.txt",
                        )
                    )
                },
            )
            .map(
                (
                    resource,
                    index,
                ) => {

                    return {
                        ecosystem: (
                            resource.includes(
                                "requirements",
                            )
                                ? "pypi"
                                : "npm"
                        ),

                        name: (
                            `dependency-${index}`
                        ),

                        version: (
                            index % 2 === 0
                                ? "latest"
                                : "1.0.0"
                        ),

                        metadata: {
                            source: (
                                resource
                            ),
                        },
                    }
                },
            )
    }

    private buildSbomComponents(
        task: SecurityTask,
    ): SbomComponent[] {

        return task
            .targetResources
            .map(
                (
                    resource,
                    index,
                ) => {

                    return (
                        this
                        .sbomGenerator
                        .createComponent(
                            (
                                `component-${index}`
                            ),

                            (
                                index % 2 === 0
                                    ? "latest"
                                    : "1.0.0"
                            ),

                            (
                                resource.includes(
                                    "docker",
                                )
                                    ? (
                                        SbomComponentType
                                        .CONTAINER
                                    )
                                    : (
                                        SbomComponentType
                                        .LIBRARY
                                    )
                            ),

                            (
                                resource.includes(
                                    "requirements",
                                )
                                    ? "pypi"
                                    : "npm"
                            ),

                            [
                                (
                                    "core-runtime"
                                ),
                            ],
                        )
                    )
                },
            )
    }

    private buildExecutionResult(
        executionContext: (
            SecurityExecutionContext
        ),
        successful: boolean,
        tasks: (
            SecurityTask[]
        ),
        findings: (
            SecurityFinding[]
        ),
        artifacts: (
            SecurityArtifact[]
        ),
        decisions: (
            SecurityDecision[]
        ),
        latencyMs: number,
        policyDecision?: unknown,
        guardrailResult?: unknown,
        planningResult?: unknown,
        reactLoopResult?: unknown,
    ): SecurityExecutionResult {

        return {
            executionId: (
                executionContext
                .executionId
            ),

            successful,

            status: (
                successful
                    ? (
                        SecurityAgentStatus
                        .COMPLETED
                    )
                    : (
                        SecurityAgentStatus
                        .FAILED
                    )
            ),

            tasks,

            findings,

            artifacts,

            decisions,

            policyDecision: (
                policyDecision
                as SecurityExecutionResult[
                    "policyDecision"
                ]
            ),

            guardrailResult: (
                guardrailResult
                as SecurityExecutionResult[
                    "guardrailResult"
                ]
            ),

            planningResult: (
                planningResult
                as SecurityExecutionResult[
                    "planningResult"
                ]
            ),

            reactLoopResult: (
                reactLoopResult
                as SecurityExecutionResult[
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

                    findingCount: (
                        findings.length
                    ),

                    artifactCount: (
                        artifacts.length
                    ),

                    decisionCount: (
                        decisions.length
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
                                SecurityAgentStatus
                                .COMPLETED
                            )
                            : (
                                SecurityAgentStatus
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

                    findings: (
                        findings.map(
                            (
                                finding,
                            ) => {

                                return (
                                    finding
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


export function createSecurityAgent(
    configuration: (
        SecurityAgentConfiguration
    ),
): SecurityAgent {

    return (
        new SecurityAgent(
            configuration,
        )
    )
}