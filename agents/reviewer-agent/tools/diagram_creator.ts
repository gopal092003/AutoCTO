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
    ReviewArtifact,
    ReviewComment,
    ReviewSeverity,
    createReviewComment,
} from "../types.js"


export enum DiagramType {

    ARCHITECTURE = "architecture",

    SEQUENCE = "sequence",

    DEPLOYMENT = "deployment",

    DATA_FLOW = "data_flow",

    NETWORK = "network",

    STATE_MACHINE = "state_machine",

    COMPONENT = "component",

    INFRASTRUCTURE = "infrastructure",
}


export enum DiagramFormat {

    MERMAID = "mermaid",

    PLANTUML = "plantuml",

    DOT = "dot",

    ASCII = "ascii",
}


export enum DiagramGenerationStatus {

    PENDING = "pending",

    ACTIVE = "active",

    ANALYZING = "analyzing",

    GENERATING = "generating",

    VALIDATING = "validating",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum DiagramRisk {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface DiagramNode {

    nodeId: string

    label: string

    category: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DiagramEdge {

    edgeId: string

    sourceNodeId: string

    targetNodeId: string

    label?: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DiagramGenerationRequest {

    diagramType: (
        DiagramType
    )

    format: (
        DiagramFormat
    )

    title: string

    artifacts: (
        ReviewArtifact[]
    )

    comments?: (
        ReviewComment[]
    )

    includeSecurityBoundaries?: boolean

    includeObservabilityFlows?: boolean

    includeDeploymentFlows?: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface DiagramArtifact
    extends SnapshotSerializable {

    artifactId: string

    diagramType: (
        DiagramType
    )

    format: (
        DiagramFormat
    )

    title: string

    nodes: (
        DiagramNode[]
    )

    edges: (
        DiagramEdge[]
    )

    renderedDiagram: string

    comments: (
        ReviewComment[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DiagramGenerationResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    artifact?: (
        DiagramArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface DiagramCreatorMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    generatedDiagrams: number

    generatedNodes: number

    averageLatencyMs: number
}


export class DiagramCreator
    implements SnapshotSerializable {

    public readonly creatorId: string

    public readonly createdAt: string

    public readonly policyEngine: (
        ExecutionPolicyEngine
    )

    public readonly guardrailEngine: (
        GuardrailEngine
    )

    public status: (
        DiagramGenerationStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public generatedDiagrams: number

    public generatedNodes: number

    public averageLatencyMs: number

    public constructor() {

        this.creatorId = (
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
            DiagramGenerationStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.generatedDiagrams = 0

        this.generatedNodes = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            DiagramGenerationStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            DiagramGenerationStatus
            .FAILED
        )
    }

    public async generateDiagram(
        request: (
            DiagramGenerationRequest
        ),
    ): Promise<
        DiagramGenerationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                DiagramGenerationStatus
                .ANALYZING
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
                        "diagram_generation",
                    ],

                    [
                        (
                            `generate ${request.diagramType}`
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
                            "Execution policy denied diagram generation"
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
                            "Guardrail validation denied diagram generation"
                        ),
                    )
                )
            }

            this.status = (
                DiagramGenerationStatus
                .GENERATING
            )

            const generatedComments = (
                this
                .analyzeArtifacts(
                    request.artifacts,
                )
            )

            const nodes = (
                this
                .buildNodes(
                    request,
                )
            )

            const edges = (
                this
                .buildEdges(
                    nodes,
                )
            )

            const renderedDiagram = (
                this
                .renderDiagram(
                    request,
                    nodes,
                    edges,
                )
            )

            this.status = (
                DiagramGenerationStatus
                .VALIDATING
            )

            const criticalComments = (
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

            if (
                criticalComments.length > 0
            ) {

                return (
                    this
                    .buildFailureResult(
                        startedAt,

                        (
                            "Critical diagram validation findings detected"
                        ),
                    )
                )
            }

            const artifact: (
                DiagramArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                diagramType: (
                    request
                    .diagramType
                ),

                format: (
                    request
                    .format
                ),

                title: (
                    request.title
                ),

                nodes,

                edges,

                renderedDiagram,

                comments: [
                    ...(
                        request
                        .comments
                        ?? []
                    ),

                    ...generatedComments,
                ],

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

                        diagramType: (
                            artifact
                            .diagramType
                        ),

                        format: (
                            artifact
                            .format
                        ),

                        nodeCount: (
                            nodes.length
                        ),

                        edgeCount: (
                            edges.length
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

                        diagramType: (
                            artifact
                            .diagramType
                        ),

                        format: (
                            artifact
                            .format
                        ),

                        title: (
                            artifact
                            .title
                        ),

                        nodes,

                        edges,

                        renderedDiagram,

                        comments: (
                            artifact
                            .comments
                            .map(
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

            this.generatedDiagrams += 1

            this.generatedNodes += (
                nodes.length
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
                DiagramGenerationStatus
                .COMPLETED
            )

            const result: (
                DiagramGenerationResult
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

                        nodeCount: (
                            nodes.length
                        ),

                        edgeCount: (
                            edges.length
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
                                "Unknown diagram generation failure"
                            )
                    ),
                )
            )
        }
    }

    public metrics(
    ): DiagramCreatorMetrics {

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

            generatedDiagrams: (
                this
                .generatedDiagrams
            ),

            generatedNodes: (
                this
                .generatedNodes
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

                    generatedDiagrams: (
                        this
                        .generatedDiagrams
                    ),

                    generatedNodes: (
                        this
                        .generatedNodes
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

                    generatedDiagrams: (
                        this
                        .generatedDiagrams
                    ),

                    generatedNodes: (
                        this
                        .generatedNodes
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
            creatorId: (
                this.creatorId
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

            generatedDiagrams: (
                this
                .generatedDiagrams
            ),

            generatedNodes: (
                this
                .generatedNodes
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

    private analyzeArtifacts(
        artifacts: (
            ReviewArtifact[]
        ),
    ): ReviewComment[] {

        const comments: (
            ReviewComment[]
        ) = []

        for (
            const artifact
            of artifacts
        ) {

            if (
                artifact.path.includes(
                    "secret",
                )
            ) {

                comments.push(
                    createReviewComment(
                        ReviewSeverity
                        .HIGH,

                        (
                            "Sensitive infrastructure exposure risk"
                        ),

                        (
                            "Potential secret-related artifact detected during diagram analysis."
                        ),

                        (
                            "Validate secret boundary redaction before diagram publication."
                        ),

                        artifact.path,
                    ),
                )
            }

            if (
                artifact.path.includes(
                    "network",
                )
            ) {

                comments.push(
                    createReviewComment(
                        ReviewSeverity
                        .MEDIUM,

                        (
                            "Network boundary validation required"
                        ),

                        (
                            "Network-related infrastructure artifact detected."
                        ),

                        (
                            "Validate ingress and egress boundary accuracy."
                        ),

                        artifact.path,
                    ),
                )
            }
        }

        return comments
    }

    private buildNodes(
        request: (
            DiagramGenerationRequest
        ),
    ): DiagramNode[] {

        const nodes: (
            DiagramNode[]
        ) = []

        nodes.push(
            this.createNode(
                "Client",
                "external",
            ),
        )

        nodes.push(
            this.createNode(
                "API Gateway",
                "edge",
            ),
        )

        nodes.push(
            this.createNode(
                "Application Service",
                "service",
            ),
        )

        nodes.push(
            this.createNode(
                "Database",
                "storage",
            ),
        )

        if (
            request
            .includeObservabilityFlows
        ) {

            nodes.push(
                this.createNode(
                    "Observability Stack",
                    "observability",
                ),
            )
        }

        if (
            request
            .includeSecurityBoundaries
        ) {

            nodes.push(
                this.createNode(
                    "Security Boundary",
                    "security",
                ),
            )
        }

        return nodes
    }

    private buildEdges(
        nodes: (
            DiagramNode[]
        ),
    ): DiagramEdge[] {

        const edges: (
            DiagramEdge[]
        ) = []

        for (
            let index = 0;
            index < nodes.length - 1;
            index += 1
        ) {

            edges.push(
                {
                    edgeId: (
                        crypto.randomUUID()
                    ),

                    sourceNodeId: (
                        nodes[index]
                        .nodeId
                    ),

                    targetNodeId: (
                        nodes[index + 1]
                        .nodeId
                    ),

                    label: "connects_to",

                    metadata: {},

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                },
            )
        }

        return edges
    }

    private renderDiagram(
        request: (
            DiagramGenerationRequest
        ),
        nodes: (
            DiagramNode[]
        ),
        edges: (
            DiagramEdge[]
        ),
    ): string {

        switch (
            request.format
        ) {

            case (
                DiagramFormat
                .MERMAID
            ):

                return (
                    this
                    .renderMermaid(
                        request,
                        nodes,
                        edges,
                    )
                )

            case (
                DiagramFormat
                .PLANTUML
            ):

                return (
                    this
                    .renderPlantUml(
                        nodes,
                        edges,
                    )
                )

            case (
                DiagramFormat
                .DOT
            ):

                return (
                    this
                    .renderDot(
                        nodes,
                        edges,
                    )
                )

            default:

                return (
                    this
                    .renderAscii(
                        nodes,
                        edges,
                    )
                )
        }
    }

    private renderMermaid(
        request: (
            DiagramGenerationRequest
        ),
        nodes: (
            DiagramNode[]
        ),
        edges: (
            DiagramEdge[]
        ),
    ): string {

        const lines: string[] = []

        lines.push(
            "graph TD",
        )

        for (
            const node
            of nodes
        ) {

            lines.push(
                (
                    `${node.nodeId}[${node.label}]`
                ),
            )
        }

        for (
            const edge
            of edges
        ) {

            lines.push(
                (
                    `${edge.sourceNodeId} --> ${edge.targetNodeId}`
                ),
            )
        }

        lines.push(
            (
                `%% Diagram Type: ${request.diagramType}`
            ),
        )

        return lines.join(
            "\n",
        )
    }

    private renderPlantUml(
        nodes: (
            DiagramNode[]
        ),
        edges: (
            DiagramEdge[]
        ),
    ): string {

        const lines: string[] = []

        lines.push(
            "@startuml",
        )

        for (
            const node
            of nodes
        ) {

            lines.push(
                (
                    `component "${node.label}" as ${node.nodeId}`
                ),
            )
        }

        for (
            const edge
            of edges
        ) {

            lines.push(
                (
                    `${edge.sourceNodeId} --> ${edge.targetNodeId}`
                ),
            )
        }

        lines.push(
            "@enduml",
        )

        return lines.join(
            "\n",
        )
    }

    private renderDot(
        nodes: (
            DiagramNode[]
        ),
        edges: (
            DiagramEdge[]
        ),
    ): string {

        const lines: string[] = []

        lines.push(
            "digraph Architecture {",
        )

        for (
            const node
            of nodes
        ) {

            lines.push(
                (
                    `  "${node.nodeId}" [label="${node.label}"];`
                ),
            )
        }

        for (
            const edge
            of edges
        ) {

            lines.push(
                (
                    `  "${edge.sourceNodeId}" -> "${edge.targetNodeId}";`
                ),
            )
        }

        lines.push(
            "}",
        )

        return lines.join(
            "\n",
        )
    }

    private renderAscii(
        nodes: (
            DiagramNode[]
        ),
        edges: (
            DiagramEdge[]
        ),
    ): string {

        const lines: string[] = []

        for (
            const edge
            of edges
        ) {

            const source = (
                nodes.find(
                    (
                        node,
                    ) => {

                        return (
                            node.nodeId
                            === edge.sourceNodeId
                        )
                    },
                )
            )

            const target = (
                nodes.find(
                    (
                        node,
                    ) => {

                        return (
                            node.nodeId
                            === edge.targetNodeId
                        )
                    },
                )
            )

            lines.push(
                (
                    `[${source?.label}] --> [${target?.label}]`
                ),
            )
        }

        return lines.join(
            "\n",
        )
    }

    private createNode(
        label: string,
        category: string,
    ): DiagramNode {

        return {
            nodeId: (
                crypto.randomUUID()
                .replaceAll(
                    "-",
                    "",
                )
                .slice(
                    0,
                    8,
                )
            ),

            label,

            category,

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
    ): DiagramGenerationResult {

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
}


export function createDiagramCreator(
): DiagramCreator {

    const creator = (
        new DiagramCreator()
    )

    creator.activate()

    return creator
}