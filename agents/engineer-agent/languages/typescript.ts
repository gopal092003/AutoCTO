import crypto from "node:crypto"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"


export enum TypeScriptProjectType {

    SERVICE = "service",

    LIBRARY = "library",

    CLI = "cli",

    SDK = "sdk",

    WEB = "web",

    WORKER = "worker",

    INFRASTRUCTURE = (
        "infrastructure"
    ),
}


export enum TypeScriptValidationStatus {

    PENDING = "pending",

    VALID = "valid",

    INVALID = "invalid",

    DEGRADED = "degraded",

    FAILED = "failed",
}


export enum TypeScriptRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface TypeScriptDependency {

    dependencyId: string

    name: string

    version: string

    runtime: boolean

    rationale: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TypeScriptCompilerOptions {

    target: string

    module: string

    moduleResolution: string

    strict: boolean

    declaration: boolean

    sourceMap: boolean

    outDir: string

    rootDir: string

    isolatedModules: boolean

    skipLibCheck: boolean

    resolveJsonModule: boolean

    esModuleInterop: boolean

    metadata: Record<
        string,
        string
    >
}


export interface TypeScriptValidationIssue {

    issueId: string

    title: string

    severity: (
        TypeScriptRiskLevel
    )

    description: string

    mitigation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TypeScriptProjectBlueprint
    extends SnapshotSerializable {

    blueprintId: string

    name: string

    projectType: (
        TypeScriptProjectType
    )

    description: string

    runtimeVersion: string

    packageManager: string

    compilerOptions: (
        TypeScriptCompilerOptions
    )

    dependencies: (
        TypeScriptDependency[]
    )

    scripts: Record<
        string,
        string
    >

    lintingStrategy: string

    testingStrategy: string

    observabilityStrategy: string

    deploymentStrategy: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TypeScriptValidationResult
    extends SnapshotSerializable {

    validationId: string

    status: (
        TypeScriptValidationStatus
    )

    successful: boolean

    issues: (
        TypeScriptValidationIssue[]
    )

    validatedFiles: string[]

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface TypeScriptMetrics
    extends SnapshotSerializable {

    generatedBlueprints: number

    successfulValidations: number

    failedValidations: number

    averageValidationLatencyMs: number
}


export class TypeScriptLanguageSupport
    implements SnapshotSerializable {

    public readonly supportId: string

    public readonly createdAt: string

    public generatedBlueprints: number

    public successfulValidations: number

    public failedValidations: number

    public averageValidationLatencyMs: number

    public constructor() {

        this.supportId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.generatedBlueprints = 0

        this.successfulValidations = 0

        this.failedValidations = 0

        this.averageValidationLatencyMs = 0
    }

    public generateBlueprint(
        name: string,
        projectType: (
            TypeScriptProjectType
        ),
        description: string,
    ): TypeScriptProjectBlueprint {

        this.generatedBlueprints += 1

        const compilerOptions = (
            this
            .buildCompilerOptions(
                projectType,
            )
        )

        const dependencies = (
            this
            .buildDependencies(
                projectType,
            )
        )

        const scripts = (
            this
            .buildScripts(
                projectType,
            )
        )

        const blueprint: (
            TypeScriptProjectBlueprint
        ) = {

            blueprintId: (
                crypto.randomUUID()
            ),

            name,

            projectType,

            description,

            runtimeVersion: (
                "node >=20.0.0"
            ),

            packageManager: (
                "pnpm"
            ),

            compilerOptions,

            dependencies,

            scripts,

            lintingStrategy: (
                "ESLint + TypeScript strict mode enforcement"
            ),

            testingStrategy: (
                "Vitest with deterministic integration validation"
            ),

            observabilityStrategy: (
                "Structured logging with OpenTelemetry instrumentation"
            ),

            deploymentStrategy: (
                "Immutable build artifacts with staged rollout validation"
            ),

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),

            snapshot: () => {

                return {
                    blueprintId: (
                        blueprint
                        .blueprintId
                    ),

                    name,

                    projectType,

                    dependencyCount: (
                        dependencies
                        .length
                    ),

                    runtimeVersion: (
                        blueprint
                        .runtimeVersion
                    ),

                    createdAt: (
                        blueprint
                        .createdAt
                    ),
                }
            },

            serialize: () => {

                return {
                    blueprintId: (
                        blueprint
                        .blueprintId
                    ),

                    name,

                    projectType,

                    description,

                    runtimeVersion: (
                        blueprint
                        .runtimeVersion
                    ),

                    packageManager: (
                        blueprint
                        .packageManager
                    ),

                    compilerOptions,

                    dependencies,

                    scripts,

                    lintingStrategy: (
                        blueprint
                        .lintingStrategy
                    ),

                    testingStrategy: (
                        blueprint
                        .testingStrategy
                    ),

                    observabilityStrategy: (
                        blueprint
                        .observabilityStrategy
                    ),

                    deploymentStrategy: (
                        blueprint
                        .deploymentStrategy
                    ),

                    metadata: {},

                    createdAt: (
                        blueprint
                        .createdAt
                    ),
                }
            },
        }

        return blueprint
    }

    public async validateProject(
        filePaths: string[],
    ): Promise<
        TypeScriptValidationResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const issues: (
                TypeScriptValidationIssue[]
            ) = []

            for (
                const filePath
                of filePaths
            ) {

                if (
                    !filePath.endsWith(
                        ".ts",
                    )
                    && !filePath.endsWith(
                        ".tsx",
                    )
                ) {

                    issues.push(
                        this
                        .createIssue(
                            (
                                "Invalid TypeScript source file"
                            ),

                            TypeScriptRiskLevel
                            .HIGH,

                            (
                                `Unsupported file extension detected: ${filePath}`
                            ),

                            (
                                "Restrict validation inputs to .ts or .tsx files"
                            ),
                        ),
                    )
                }

                if (
                    filePath.includes(
                        "node_modules",
                    )
                ) {

                    issues.push(
                        this
                        .createIssue(
                            (
                                "Unsafe dependency validation scope"
                            ),

                            TypeScriptRiskLevel
                            .MEDIUM,

                            (
                                "Validation scope includes node_modules"
                            ),

                            (
                                "Restrict validation to workspace-owned files"
                            ),
                        ),
                    )
                }
            }

            const successful = (
                issues.length
                === 0
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            if (
                successful
            ) {

                this
                    .successfulValidations += 1

            } else {

                this
                    .failedValidations += 1
            }

            this.averageValidationLatencyMs = (
                (
                    this
                    .averageValidationLatencyMs
                    + latencyMs
                )
                / 2
            )

            const result: (
                TypeScriptValidationResult
            ) = {

                validationId: (
                    crypto.randomUUID()
                ),

                status: (
                    successful
                        ? (
                            TypeScriptValidationStatus
                            .VALID
                        )
                        : (
                            TypeScriptValidationStatus
                            .INVALID
                        )
                ),

                successful,

                issues,

                validatedFiles: (
                    filePaths
                ),

                latencyMs,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        validationId: (
                            result
                            .validationId
                        ),

                        successful,

                        issueCount: (
                            issues.length
                        ),

                        validatedFileCount: (
                            filePaths
                            .length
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
                        validationId: (
                            result
                            .validationId
                        ),

                        status: (
                            result
                            .status
                        ),

                        successful,

                        issues,

                        validatedFiles: (
                            filePaths
                        ),

                        latencyMs,

                        metadata: {},

                        createdAt: (
                            result
                            .createdAt
                        ),
                    }
                },
            }

            return result

        } catch (error) {

            this.failedValidations += 1

            return {
                validationId: (
                    crypto.randomUUID()
                ),

                status: (
                    TypeScriptValidationStatus
                    .FAILED
                ),

                successful: false,

                issues: [
                    this.createIssue(
                        (
                            "Unexpected TypeScript validation failure"
                        ),

                        TypeScriptRiskLevel
                        .CRITICAL,

                        (
                            error instanceof Error
                                ? error.message
                                : "Unknown validation failure"
                        ),

                        (
                            "Inspect validation execution context and retry deterministically"
                        ),
                    ),
                ],

                validatedFiles: (
                    filePaths
                ),

                latencyMs: (
                    performance.now()
                    - startedAt
                ),

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        successful: false,

                        validatedFileCount: (
                            filePaths
                            .length
                        ),

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },

                serialize: () => {

                    return {
                        successful: false,

                        validatedFiles: (
                            filePaths
                        ),

                        latencyMs: (
                            performance.now()
                            - startedAt
                        ),

                        metadata: {},

                        createdAt: (
                            new Date()
                            .toISOString()
                        ),
                    }
                },
            }
        }
    }

    public metrics(
    ): TypeScriptMetrics {

        return {
            generatedBlueprints: (
                this
                .generatedBlueprints
            ),

            successfulValidations: (
                this
                .successfulValidations
            ),

            failedValidations: (
                this
                .failedValidations
            ),

            averageValidationLatencyMs: (
                this
                .averageValidationLatencyMs
            ),

            snapshot: () => {

                return {
                    generatedBlueprints: (
                        this
                        .generatedBlueprints
                    ),

                    successfulValidations: (
                        this
                        .successfulValidations
                    ),

                    failedValidations: (
                        this
                        .failedValidations
                    ),

                    averageValidationLatencyMs: (
                        this
                        .averageValidationLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    generatedBlueprints: (
                        this
                        .generatedBlueprints
                    ),

                    successfulValidations: (
                        this
                        .successfulValidations
                    ),

                    failedValidations: (
                        this
                        .failedValidations
                    ),

                    averageValidationLatencyMs: (
                        this
                        .averageValidationLatencyMs
                    ),
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            supportId: (
                this.supportId
            ),

            generatedBlueprints: (
                this
                .generatedBlueprints
            ),

            successfulValidations: (
                this
                .successfulValidations
            ),

            failedValidations: (
                this
                .failedValidations
            ),

            averageValidationLatencyMs: (
                this
                .averageValidationLatencyMs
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

    private buildCompilerOptions(
        projectType: (
            TypeScriptProjectType
        ),
    ): TypeScriptCompilerOptions {

        return {
            target: "ES2022",

            module: (
                projectType
                === TypeScriptProjectType
                .WEB
                    ? "ESNext"
                    : "NodeNext"
            ),

            moduleResolution: (
                projectType
                === TypeScriptProjectType
                .WEB
                    ? "Bundler"
                    : "NodeNext"
            ),

            strict: true,

            declaration: true,

            sourceMap: true,

            outDir: "dist",

            rootDir: "src",

            isolatedModules: true,

            skipLibCheck: true,

            resolveJsonModule: true,

            esModuleInterop: true,

            metadata: {},
        }
    }

    private buildDependencies(
        projectType: (
            TypeScriptProjectType
        ),
    ): TypeScriptDependency[] {

        const dependencies: (
            TypeScriptDependency[]
        ) = []

        dependencies.push(
            this.createDependency(
                "typescript",
                "^5.7.3",
                false,
                (
                    "Primary language compiler and type system"
                ),
            ),
        )

        dependencies.push(
            this.createDependency(
                "zod",
                "^3.24.2",
                true,
                (
                    "Runtime schema validation and type inference"
                ),
            ),
        )

        dependencies.push(
            this.createDependency(
                "pino",
                "^9.6.0",
                true,
                (
                    "Structured operational logging"
                ),
            ),
        )

        dependencies.push(
            this.createDependency(
                "vitest",
                "^3.0.8",
                false,
                (
                    "Deterministic testing framework"
                ),
            ),
        )

        if (
            projectType
            === TypeScriptProjectType
            .WEB
        ) {

            dependencies.push(
                this.createDependency(
                    "react",
                    "^19.0.0",
                    true,
                    (
                        "Composable frontend rendering framework"
                    ),
                ),
            )
        }

        return dependencies
    }

    private buildScripts(
        projectType: (
            TypeScriptProjectType
        ),
    ): Record<
        string,
        string
    > {

        return {
            build: (
                "tsc -p tsconfig.json"
            ),

            dev: (
                "tsx watch src/index.ts"
            ),

            lint: (
                "eslint src --ext .ts,.tsx"
            ),

            typecheck: (
                "tsc --noEmit"
            ),

            test: (
                "vitest run"
            ),

            clean: (
                "rm -rf dist coverage"
            ),

            start: (
                projectType
                === TypeScriptProjectType
                .WEB
                    ? "next start"
                    : "node dist/index.js"
            ),
        }
    }

    private createDependency(
        name: string,
        version: string,
        runtime: boolean,
        rationale: string,
    ): TypeScriptDependency {

        return {
            dependencyId: (
                crypto.randomUUID()
            ),

            name,

            version,

            runtime,

            rationale,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }

    private createIssue(
        title: string,
        severity: (
            TypeScriptRiskLevel
        ),
        description: string,
        mitigation: string,
    ): TypeScriptValidationIssue {

        return {
            issueId: (
                crypto.randomUUID()
            ),

            title,

            severity,

            description,

            mitigation,

            metadata: {},

            createdAt: (
                new Date()
                .toISOString()
            ),
        }
    }
}


export function createTypeScriptLanguageSupport(
): TypeScriptLanguageSupport {

    return (
        new TypeScriptLanguageSupport()
    )
}