import {
    execFile,
} from "node:child_process"

import {
    promisify,
} from "node:util"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


const execFileAsync = promisify(
    execFile,
)


export enum ShellRunnerStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DEGRADED = "degraded",

    FAILED = "failed",

    DISABLED = "disabled",
}


export enum ShellExecutionStatus {

    SUCCESS = "success",

    FAILED = "failed",

    TIMEOUT = "timeout",

    BLOCKED = "blocked",
}


export enum ShellExecutionMode {

    RESTRICTED = "restricted",

    SANDBOX = "sandbox",

    PRIVILEGED = "privileged",
}


export interface ShellExecutionRequest {

    executionId: string

    command: string

    arguments: string[]

    workingDirectory?: string

    environmentVariables?: Record<
        string,
        string
    >

    timeoutMs?: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ShellExecutionResult
    extends SnapshotSerializable {

    successful: boolean

    executionStatus: (
        ShellExecutionStatus
    )

    command: string

    arguments: string[]

    exitCode: number

    stdout: string

    stderr: string

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ShellRunnerMetrics
    extends SnapshotSerializable {

    totalExecutions: number

    successfulExecutions: number

    failedExecutions: number

    blockedExecutions: number

    timeoutExecutions: number

    averageLatencyMs: number
}


export interface ShellRunnerConfiguration {

    executionMode: (
        ShellExecutionMode
    )

    timeoutMs: number

    allowedCommands: string[]

    blockedCommands: string[]

    environmentVariables: Record<
        string,
        string
    >
}


export class ShellRunner
    implements SnapshotSerializable {

    public readonly runnerId: string

    public readonly configuration: (
        ShellRunnerConfiguration
    )

    public readonly createdAt: string

    public status: (
        ShellRunnerStatus
    )

    public totalExecutions: number

    public successfulExecutions: number

    public failedExecutions: number

    public blockedExecutions: number

    public timeoutExecutions: number

    public averageLatencyMs: number

    public constructor(
        configuration: (
            ShellRunnerConfiguration
        ),
    ) {

        this.runnerId = (
            crypto.randomUUID()
        )

        this.configuration = (
            configuration
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            ShellRunnerStatus
            .PENDING
        )

        this.totalExecutions = 0

        this.successfulExecutions = 0

        this.failedExecutions = 0

        this.blockedExecutions = 0

        this.timeoutExecutions = 0

        this.averageLatencyMs = 0
    }

    public activate(): void {

        this.status = (
            ShellRunnerStatus
            .ACTIVE
        )
    }

    public degrade(): void {

        this.status = (
            ShellRunnerStatus
            .DEGRADED
        )
    }

    public fail(): void {

        this.status = (
            ShellRunnerStatus
            .FAILED
        )
    }

    public disable(): void {

        this.status = (
            ShellRunnerStatus
            .DISABLED
        )
    }

    public async execute(
        request: (
            ShellExecutionRequest
        ),
    ): Promise<
        ShellExecutionResult
    > {

        const startedAt = (
            performance.now()
        )

        this.totalExecutions += 1

        const validationResult = (
            this.validateCommand(
                request.command,
            )
        )

        if (
            !validationResult.allowed
        ) {

            this.blockedExecutions += 1

            return (
                this
                .buildExecutionResult(
                    false,
                    ShellExecutionStatus
                    .BLOCKED,
                    request,
                    -1,
                    "",
                    validationResult
                    .reason,
                    performance.now()
                    - startedAt,
                )
            )
        }

        try {

            const executionResult = (
                await execFileAsync(
                    request.command,
                    request.arguments,
                    {
                        cwd: (
                            request
                            .workingDirectory
                        ),

                        timeout: (
                            request
                            .timeoutMs
                            ?? this
                            .configuration
                            .timeoutMs
                        ),

                        env: {
                            ...process.env,

                            ...this
                            .configuration
                            .environmentVariables,

                            ...request
                            .environmentVariables,
                        },
                    },
                )
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.successfulExecutions += 1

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
                    true,
                    ShellExecutionStatus
                    .SUCCESS,
                    request,
                    0,
                    executionResult
                    .stdout,
                    executionResult
                    .stderr,
                    latencyMs,
                )
            )

        } catch (error) {

            this.failedExecutions += 1

            if (
                error instanceof Error
                && error.message
                    .includes(
                        "timed out",
                    )
            ) {

                this.timeoutExecutions += 1
            }

            this.fail()

            const latencyMs = (
                performance.now()
                - startedAt
            )

            return (
                this
                .buildExecutionResult(
                    false,
                    (
                        error instanceof Error
                        && error.message
                            .includes(
                                "timed out",
                            )
                    )
                        ? (
                            ShellExecutionStatus
                            .TIMEOUT
                        )
                        : (
                            ShellExecutionStatus
                            .FAILED
                        ),
                    request,
                    1,
                    "",
                    (
                        error instanceof Error
                            ? error.message
                            : "Unknown shell execution failure"
                    ),
                    latencyMs,
                )
            )
        }
    }

    public metrics(
    ): ShellRunnerMetrics {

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

            blockedExecutions: (
                this
                .blockedExecutions
            ),

            timeoutExecutions: (
                this
                .timeoutExecutions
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

                    blockedExecutions: (
                        this
                        .blockedExecutions
                    ),

                    timeoutExecutions: (
                        this
                        .timeoutExecutions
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

                    blockedExecutions: (
                        this
                        .blockedExecutions
                    ),

                    timeoutExecutions: (
                        this
                        .timeoutExecutions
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

            status: this.status,

            executionMode: (
                this
                .configuration
                .executionMode
            ),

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

            blockedExecutions: (
                this
                .blockedExecutions
            ),

            timeoutExecutions: (
                this
                .timeoutExecutions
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

    private validateCommand(
        command: string,
    ): {
        allowed: boolean

        reason: string
    } {

        if (
            this.configuration
            .blockedCommands
            .includes(
                command,
            )
        ) {

            return {
                allowed: false,

                reason: (
                    "Command blocked by policy"
                ),
            }
        }

        if (
            this.configuration
            .allowedCommands
            .length > 0
            && !this
                .configuration
                .allowedCommands
                .includes(
                    command,
                )
        ) {

            return {
                allowed: false,

                reason: (
                    "Command not allowlisted"
                ),
            }
        }

        return {
            allowed: true,

            reason: "allowed",
        }
    }

    private buildExecutionResult(
        successful: boolean,
        executionStatus: (
            ShellExecutionStatus
        ),
        request: (
            ShellExecutionRequest
        ),
        exitCode: number,
        stdout: string,
        stderr: string,
        latencyMs: number,
    ): ShellExecutionResult {

        return {
            successful,

            executionStatus,

            command: (
                request.command
            ),

            arguments: (
                request.arguments
            ),

            exitCode,

            stdout,

            stderr,

            latencyMs,

            metadata: {
                runnerId: (
                    this.runnerId
                ),

                executionMode: (
                    this
                    .configuration
                    .executionMode
                ),
            },

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    successful,

                    executionStatus,

                    command: (
                        request.command
                    ),

                    exitCode,

                    latencyMs,

                    metadata: {
                        runnerId: (
                            this
                            .runnerId
                        ),

                        executionMode: (
                            this
                            .configuration
                            .executionMode
                        ),
                    },

                    createdAt: (
                        new Date()
                        .toISOString()
                    ),
                }
            },

            serialize: () => {

                return {
                    successful,

                    executionStatus,

                    command: (
                        request.command
                    ),

                    arguments: (
                        request
                        .arguments
                    ),

                    exitCode,

                    stdout,

                    stderr,

                    latencyMs,

                    metadata: {
                        runnerId: (
                            this
                            .runnerId
                        ),

                        executionMode: (
                            this
                            .configuration
                            .executionMode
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


export function createShellExecutionRequest(
    command: string,
    argumentsList?: string[],
    metadata?: Record<
        string,
        string
    >,
): ShellExecutionRequest {

    return {
        executionId: (
            crypto.randomUUID()
        ),

        command,

        arguments: (
            argumentsList ?? []
        ),

        metadata: (
            metadata ?? {}
        ),

        createdAt: (
            new Date()
            .toISOString()
        ),
    }
}


export function createShellRunner(
    configuration?: Partial<
        ShellRunnerConfiguration
    >,
): ShellRunner {

    const runner = (
        new ShellRunner(
            {
                executionMode: (
                    configuration
                    ?.executionMode
                    ?? ShellExecutionMode
                    .RESTRICTED
                ),

                timeoutMs: (
                    configuration
                    ?.timeoutMs
                    ?? 300000
                ),

                allowedCommands: (
                    configuration
                    ?.allowedCommands
                    ?? [
                        "python",
                        "pytest",
                        "mypy",
                        "ruff",
                        "poetry",
                        "docker",
                        "kubectl",
                        "terraform",
                        "node",
                        "npm",
                    ]
                ),

                blockedCommands: (
                    configuration
                    ?.blockedCommands
                    ?? [
                        "rm",
                        "shutdown",
                        "reboot",
                        "mkfs",
                        "dd",
                        "sudo",
                    ]
                ),

                environmentVariables: (
                    configuration
                    ?.environmentVariables
                    ?? {}
                ),
            },
        )
    )

    runner.activate()

    return runner
}