import crypto from "node:crypto"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    DeploymentEnvironment,
    DeploymentEvent,
    OperationalSeverity,
    createDeploymentEvent,
} from "../types.js"


export enum HealthCheckerStatus {

    PENDING = "pending",

    ACTIVE = "active",

    VALIDATING = "validating",

    MONITORING = "monitoring",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum HealthCheckProtocol {

    HTTP = "http",

    HTTPS = "https",

    TCP = "tcp",

    GRPC = "grpc",

    INTERNAL = "internal",
}


export enum HealthCheckState {

    HEALTHY = "healthy",

    DEGRADED = "degraded",

    UNHEALTHY = "unhealthy",

    UNKNOWN = "unknown",
}


export enum HealthRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface RuntimeHealthTarget {

    targetId: string

    name: string

    environment: (
        DeploymentEnvironment
    )

    protocol: (
        HealthCheckProtocol
    )

    endpoint: string

    timeoutMs: number

    expectedStatus?: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface HealthCheckMeasurement {

    measurementId: string

    latencyMs: number

    statusCode?: number

    availability: number

    errorRate: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface HealthCheckResultItem
    extends SnapshotSerializable {

    resultId: string

    target: (
        RuntimeHealthTarget
    )

    state: (
        HealthCheckState
    )

    risk: (
        HealthRiskLevel
    )

    measurement: (
        HealthCheckMeasurement
    )

    summary: string

    remediation?: string

    createdAt: string
}


export interface HealthCheckRequest {

    targets: (
        RuntimeHealthTarget[]
    )

    validateObservability?: boolean

    validateLatency?: boolean

    validateAvailability?: boolean

    metadata?: Record<
        string,
        string
    >
}


export interface HealthCheckArtifact
    extends SnapshotSerializable {

    artifactId: string

    results: (
        HealthCheckResultItem[]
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


export interface HealthCheckExecutionResult
    extends SnapshotSerializable {

    executionId: string

    successful: boolean

    artifact?: (
        HealthCheckArtifact
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface HealthCheckerMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    unhealthyTargets: number

    degradedTargets: number

    averageLatencyMs: number
}


export class HealthChecker
    implements SnapshotSerializable {

    public readonly checkerId: string

    public readonly createdAt: string

    public status: (
        HealthCheckerStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public unhealthyTargets: number

    public degradedTargets: number

    public averageLatencyMs: number

    public constructor() {

        this.checkerId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            HealthCheckerStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.unhealthyTargets = 0

        this.degradedTargets = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            HealthCheckerStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            HealthCheckerStatus
            .FAILED
        )
    }

    public async executeHealthChecks(
        request: (
            HealthCheckRequest
        ),
    ): Promise<
        HealthCheckExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            this.status = (
                HealthCheckerStatus
                .VALIDATING
            )

            const results: (
                HealthCheckResultItem[]
            ) = []

            const events: (
                DeploymentEvent[]
            ) = []

            for (
                const target
                of request.targets
            ) {

                const result = (
                    this
                    .simulateHealthCheck(
                        target,
                        request,
                    )
                )

                results.push(
                    result,
                )

                events.push(
                    this
                    .createOperationalEvent(
                        result,
                    ),
                )
            }

            const unhealthyTargets = (
                results.filter(
                    (
                        result,
                    ) => {

                        return (
                            result.state
                            === HealthCheckState
                            .UNHEALTHY
                        )
                    },
                )
            )

            const degradedTargets = (
                results.filter(
                    (
                        result,
                    ) => {

                        return (
                            result.state
                            === HealthCheckState
                            .DEGRADED
                        )
                    },
                )
            )

            this.unhealthyTargets += (
                unhealthyTargets
                .length
            )

            this.degradedTargets += (
                degradedTargets
                .length
            )

            const successful = (
                unhealthyTargets
                .length === 0
            )

            this.status = (
                successful
                    ? (
                        HealthCheckerStatus
                        .COMPLETED
                    )
                    : (
                        HealthCheckerStatus
                        .DEGRADED
                    )
            )

            const artifact: (
                HealthCheckArtifact
            ) = {

                artifactId: (
                    crypto.randomUUID()
                ),

                results,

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

                        resultCount: (
                            results.length
                        ),

                        unhealthyCount: (
                            unhealthyTargets
                            .length
                        ),

                        degradedCount: (
                            degradedTargets
                            .length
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

                        results: (
                            results.map(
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

            if (
                successful
            ) {

                this
                    .successfulExecutions += 1

            } else {

                this
                    .failedExecutions += 1
            }

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            const executionResult: (
                HealthCheckExecutionResult
            ) = {

                executionId: (
                    crypto.randomUUID()
                ),

                successful,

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
                            executionResult
                            .executionId
                        ),

                        successful,

                        resultCount: (
                            results.length
                        ),

                        unhealthyCount: (
                            unhealthyTargets
                            .length
                        ),

                        degradedCount: (
                            degradedTargets
                            .length
                        ),

                        latencyMs,

                        createdAt: (
                            executionResult
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        executionId: (
                            executionResult
                            .executionId
                        ),

                        successful,

                        artifact: (
                            artifact
                            .serialize()
                        ),

                        latencyMs,

                        metadata: (
                            executionResult
                            .metadata
                        ),

                        createdAt: (
                            executionResult
                            .createdAt
                        ),
                    }
                },
            }

            return executionResult

        } catch (error) {

            this.failedExecutions += 1

            this.fail()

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
                    error:
                        error instanceof Error
                            ? error.message
                            : (
                                "Unknown health validation failure"
                            ),
                },

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        successful: false,

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        successful: false,

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        metadata: {
                            error:
                                error instanceof Error
                                    ? error.message
                                    : (
                                        "Unknown health validation failure"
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

    public createTarget(
        name: string,
        environment: (
            DeploymentEnvironment
        ),
        protocol: (
            HealthCheckProtocol
        ),
        endpoint: string,
        timeoutMs?: number,
        expectedStatus?: number,
    ): RuntimeHealthTarget {

        return {
            targetId: (
                crypto.randomUUID()
            ),

            name,

            environment,

            protocol,

            endpoint,

            timeoutMs: (
                timeoutMs
                ?? 5000
            ),

            expectedStatus: (
                expectedStatus
                ?? 200
            ),

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    public metrics(
    ): HealthCheckerMetrics {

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

            unhealthyTargets: (
                this
                .unhealthyTargets
            ),

            degradedTargets: (
                this
                .degradedTargets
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

                    unhealthyTargets: (
                        this
                        .unhealthyTargets
                    ),

                    degradedTargets: (
                        this
                        .degradedTargets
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

                    unhealthyTargets: (
                        this
                        .unhealthyTargets
                    ),

                    degradedTargets: (
                        this
                        .degradedTargets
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
            checkerId: (
                this.checkerId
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

            unhealthyTargets: (
                this
                .unhealthyTargets
            ),

            degradedTargets: (
                this
                .degradedTargets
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

    private simulateHealthCheck(
        target: (
            RuntimeHealthTarget
        ),
        request: (
            HealthCheckRequest
        ),
    ): HealthCheckResultItem {

        const latencyMs = (
            target.environment
            === DeploymentEnvironment
            .PRODUCTION
                ? 120
                : 45
        )

        const availability = (
            target.environment
            === DeploymentEnvironment
            .PRODUCTION
                ? 99.95
                : 99.5
        )

        const errorRate = (
            target.environment
            === DeploymentEnvironment
            .PRODUCTION
                ? 0.02
                : 0.2
        )

        let state = (
            HealthCheckState
            .HEALTHY
        )

        let risk = (
            HealthRiskLevel
            .LOW
        )

        let summary = (
            "Runtime health validation completed successfully."
        )

        let remediation: (
            string
            | undefined
        )

        if (
            request
            .validateLatency
            && latencyMs > 100
        ) {

            state = (
                HealthCheckState
                .DEGRADED
            )

            risk = (
                HealthRiskLevel
                .MEDIUM
            )

            summary = (
                "Latency threshold exceeded during runtime validation."
            )

            remediation = (
                "Investigate runtime resource saturation and downstream service dependencies."
            )
        }

        if (
            request
            .validateAvailability
            && availability < 99.9
        ) {

            state = (
                HealthCheckState
                .UNHEALTHY
            )

            risk = (
                HealthRiskLevel
                .HIGH
            )

            summary = (
                "Availability validation failed for runtime target."
            )

            remediation = (
                "Trigger rollback workflow and investigate infrastructure instability."
            )
        }

        const measurement: (
            HealthCheckMeasurement
        ) = {

            measurementId: (
                crypto.randomUUID()
            ),

            latencyMs,

            statusCode: (
                target
                .expectedStatus
            ),

            availability,

            errorRate,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }

        const resultId = (
            crypto.randomUUID()
        )

        const createdAt = (
            new Date()
            .toISOString()
        )

        return {

            resultId,

            target,

            state,

            risk,

            measurement,

            summary,

            remediation,

            createdAt,

            snapshot: () => {

                return {
                    resultId,

                    target: (
                        target.name
                    ),

                    state,

                    risk,

                    latencyMs,

                    availability,

                    createdAt,
                }
            },

            serialize: () => {

                return {
                    resultId,

                    target,

                    state,

                    risk,

                    measurement,

                    summary,

                    remediation,

                    createdAt,
                }
            },
        }
    }

    private createOperationalEvent(
        result: (
            HealthCheckResultItem
        ),
    ): DeploymentEvent {

        return createDeploymentEvent(
            crypto.randomUUID(),

            this.mapSeverity(
                result.risk,
            ),

            (
                `Health validation result for ${result.target.name}`
            ),

            result.summary,

            "health-checker",
        )
    }

    private mapSeverity(
        risk: (
            HealthRiskLevel
        ),
    ): OperationalSeverity {

        switch (
            risk
        ) {

            case (
                HealthRiskLevel
                .LOW
            ):

                return (
                    OperationalSeverity
                    .LOW
                )

            case (
                HealthRiskLevel
                .MEDIUM
            ):

                return (
                    OperationalSeverity
                    .MEDIUM
                )

            case (
                HealthRiskLevel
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


export function createHealthChecker(
): HealthChecker {

    const checker = (
        new HealthChecker()
    )

    checker.activate()

    return checker
}