import crypto from "node:crypto"
import path from "node:path"

import {
    JsonObject,
    SnapshotSerializable,
} from "../../sdk/types.js"

import {
    EngineeringTask,
    EngineeringTaskType,
} from "../types.js"

import {
    TypeScriptLanguageSupport,
    TypeScriptProjectBlueprint,
    TypeScriptProjectType,
    createTypeScriptLanguageSupport,
} from "../languages/typescript.js"

import {
    PythonLanguageSupport,
    PythonProjectBlueprint,
    PythonProjectType,
    createPythonLanguageSupport,
} from "../languages/python.js"


export enum ScaffoldStatus {

    PENDING = "pending",

    ACTIVE = "active",

    COMPLETED = "completed",

    FAILED = "failed",

    DEGRADED = "degraded",
}


export enum ScaffoldLanguage {

    TYPESCRIPT = "typescript",

    PYTHON = "python",
}


export enum ScaffoldTemplateType {

    SERVICE = "service",

    API = "api",

    WORKER = "worker",

    SDK = "sdk",

    CLI = "cli",

    WEB = "web",

    LIBRARY = "library",
}


export enum ScaffoldRiskLevel {

    LOW = "low",

    MEDIUM = "medium",

    HIGH = "high",

    CRITICAL = "critical",
}


export interface ScaffoldFile {

    fileId: string

    relativePath: string

    language: string

    content: string

    executable: boolean

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ScaffoldIssue {

    issueId: string

    title: string

    severity: (
        ScaffoldRiskLevel
    )

    description: string

    mitigation: string

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ScaffoldProject
    extends SnapshotSerializable {

    scaffoldId: string

    projectName: string

    template: (
        ScaffoldTemplateType
    )

    language: (
        ScaffoldLanguage
    )

    rootDirectory: string

    files: (
        ScaffoldFile[]
    )

    blueprint: (
        | TypeScriptProjectBlueprint
        | PythonProjectBlueprint
    )

    issues: (
        ScaffoldIssue[]
    )

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ScaffoldResult
    extends SnapshotSerializable {

    resultId: string

    successful: boolean

    project?: (
        ScaffoldProject
    )

    latencyMs: number

    metadata: Record<
        string,
        string
    >

    createdAt: string
}


export interface ScaffolderMetrics
    extends SnapshotSerializable {

    totalProjectsGenerated: number

    successfulProjectsGenerated: number

    failedProjectsGenerated: number

    averageLatencyMs: number
}


export class ProjectScaffolder
    implements SnapshotSerializable {

    public readonly scaffolderId: string

    public readonly createdAt: string

    public status: (
        ScaffoldStatus
    )

    public totalProjectsGenerated: number

    public successfulProjectsGenerated: number

    public failedProjectsGenerated: number

    public averageLatencyMs: number

    private readonly typescript: (
        TypeScriptLanguageSupport
    )

    private readonly python: (
        PythonLanguageSupport
    )

    public constructor() {

        this.scaffolderId = (
            crypto.randomUUID()
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            ScaffoldStatus
            .PENDING
        )

        this.totalProjectsGenerated = 0

        this.successfulProjectsGenerated = 0

        this.failedProjectsGenerated = 0

        this.averageLatencyMs = 0

        this.typescript = (
            createTypeScriptLanguageSupport()
        )

        this.python = (
            createPythonLanguageSupport()
        )
    }

    public activate(): void {

        this.status = (
            ScaffoldStatus
            .ACTIVE
        )
    }

    public fail(): void {

        this.status = (
            ScaffoldStatus
            .FAILED
        )
    }

    public async scaffoldProject(
        task: EngineeringTask,
        rootDirectory: string,
        language: (
            ScaffoldLanguage
        ),
        template: (
            ScaffoldTemplateType
        ),
    ): Promise<
        ScaffoldResult
    > {

        const startedAt = (
            performance.now()
        )

        try {

            const sanitizedRoot = (
                this
                .sanitizeRootDirectory(
                    rootDirectory,
                )
            )

            const blueprint = (
                language
                === ScaffoldLanguage
                .TYPESCRIPT
                    ? (
                        this
                        .typescript
                        .generateBlueprint(
                            task.title,
                            this
                            .mapTypeScriptProjectType(
                                template,
                            ),
                            task.description,
                        )
                    )
                    : (
                        this
                        .python
                        .generateBlueprint(
                            task.title,
                            this
                            .mapPythonProjectType(
                                template,
                            ),
                            task.description,
                        )
                    )
            )

            const files = (
                language
                === ScaffoldLanguage
                .TYPESCRIPT
                    ? (
                        this
                        .buildTypeScriptFiles(
                            sanitizedRoot,
                            blueprint
                            as TypeScriptProjectBlueprint,
                            template,
                        )
                    )
                    : (
                        this
                        .buildPythonFiles(
                            sanitizedRoot,
                            blueprint
                            as PythonProjectBlueprint,
                            template,
                        )
                    )
            )

            const issues = (
                this
                .validateScaffold(
                    sanitizedRoot,
                    files,
                )
            )

            const successful = (
                issues.length
                === 0
            )

            const latencyMs = (
                performance.now()
                - startedAt
            )

            this.totalProjectsGenerated += 1

            if (
                successful
            ) {

                this
                    .successfulProjectsGenerated += 1

                this.status = (
                    ScaffoldStatus
                    .COMPLETED
                )

            } else {

                this
                    .failedProjectsGenerated += 1

                this.status = (
                    ScaffoldStatus
                    .DEGRADED
                )
            }

            this.averageLatencyMs = (
                (
                    this
                    .averageLatencyMs
                    + latencyMs
                )
                / 2
            )

            const project: (
                ScaffoldProject
            ) = {

                scaffoldId: (
                    crypto.randomUUID()
                ),

                projectName: (
                    task.title
                ),

                template,

                language,

                rootDirectory: (
                    sanitizedRoot
                ),

                files,

                blueprint,

                issues,

                metadata: {
                    taskId: (
                        task.taskId
                    ),
                },

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        scaffoldId: (
                            project
                            .scaffoldId
                        ),

                        projectName: (
                            project
                            .projectName
                        ),

                        template,

                        language,

                        fileCount: (
                            files.length
                        ),

                        issueCount: (
                            issues.length
                        ),

                        createdAt: (
                            project
                            .createdAt
                        ),
                    }
                },

                serialize: () => {

                    return {
                        scaffoldId: (
                            project
                            .scaffoldId
                        ),

                        projectName: (
                            project
                            .projectName
                        ),

                        template,

                        language,

                        rootDirectory: (
                            project
                            .rootDirectory
                        ),

                        files,

                        blueprint: (
                            blueprint
                            .serialize()
                        ),

                        issues,

                        metadata: (
                            project
                            .metadata
                        ),

                        createdAt: (
                            project
                            .createdAt
                        ),
                    }
                },
            }

            const result: (
                ScaffoldResult
            ) = {

                resultId: (
                    crypto.randomUUID()
                ),

                successful,

                project,

                latencyMs,

                metadata: {},

                createdAt: (
                    new Date()
                    .toISOString()
                ),

                snapshot: () => {

                    return {
                        resultId: (
                            result
                            .resultId
                        ),

                        successful,

                        fileCount: (
                            files.length
                        ),

                        issueCount: (
                            issues.length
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
                        resultId: (
                            result
                            .resultId
                        ),

                        successful,

                        project: (
                            project
                            .serialize()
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

            this.failedProjectsGenerated += 1

            this.fail()

            return {
                resultId: (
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
                            : "Unknown scaffolding failure",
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

                        createdAt: (
                            new Date()
                            .toISOString()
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
                                    : "Unknown scaffolding failure",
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

    public metrics(
    ): ScaffolderMetrics {

        return {
            totalProjectsGenerated: (
                this
                .totalProjectsGenerated
            ),

            successfulProjectsGenerated: (
                this
                .successfulProjectsGenerated
            ),

            failedProjectsGenerated: (
                this
                .failedProjectsGenerated
            ),

            averageLatencyMs: (
                this
                .averageLatencyMs
            ),

            snapshot: () => {

                return {
                    totalProjectsGenerated: (
                        this
                        .totalProjectsGenerated
                    ),

                    successfulProjectsGenerated: (
                        this
                        .successfulProjectsGenerated
                    ),

                    failedProjectsGenerated: (
                        this
                        .failedProjectsGenerated
                    ),

                    averageLatencyMs: (
                        this
                        .averageLatencyMs
                    ),
                }
            },

            serialize: () => {

                return {
                    totalProjectsGenerated: (
                        this
                        .totalProjectsGenerated
                    ),

                    successfulProjectsGenerated: (
                        this
                        .successfulProjectsGenerated
                    ),

                    failedProjectsGenerated: (
                        this
                        .failedProjectsGenerated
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
            scaffolderId: (
                this.scaffolderId
            ),

            status: this.status,

            totalProjectsGenerated: (
                this
                .totalProjectsGenerated
            ),

            successfulProjectsGenerated: (
                this
                .successfulProjectsGenerated
            ),

            failedProjectsGenerated: (
                this
                .failedProjectsGenerated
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

    private sanitizeRootDirectory(
        rootDirectory: string,
    ): string {

        const normalized = (
            path.posix.normalize(
                rootDirectory,
            )
        )

        if (
            normalized.includes(
                "..",
            )
        ) {

            throw new Error(
                (
                    "Unsafe scaffold root directory traversal detected"
                ),
            )
        }

        return normalized
    }

    private validateScaffold(
        rootDirectory: string,
        files: (
            ScaffoldFile[]
        ),
    ): ScaffoldIssue[] {

        const issues: (
            ScaffoldIssue[]
        ) = []

        if (
            files.length === 0
        ) {

            issues.push(
                this.createIssue(
                    (
                        "Empty scaffold artifact set"
                    ),

                    ScaffoldRiskLevel
                    .HIGH,

                    (
                        "No scaffold files were generated"
                    ),

                    (
                        "Validate template generation logic"
                    ),
                ),
            )
        }

        for (
            const file
            of files
        ) {

            const resolved = (
                path.posix.join(
                    rootDirectory,
                    file.relativePath,
                )
            )

            if (
                resolved.includes(
                    "..",
                )
            ) {

                issues.push(
                    this.createIssue(
                        (
                            "Unsafe scaffold file path"
                        ),

                        ScaffoldRiskLevel
                        .CRITICAL,

                        (
                            `Unsafe file path detected: ${file.relativePath}`
                        ),

                        (
                            "Restrict file generation to workspace-owned directories"
                        ),
                    ),
                )
            }
        }

        return issues
    }

    private buildTypeScriptFiles(
        rootDirectory: string,
        blueprint: (
            TypeScriptProjectBlueprint
        ),
        template: (
            ScaffoldTemplateType
        ),
    ): ScaffoldFile[] {

        return [
            this.createFile(
                "package.json",
                "json",
                JSON.stringify(
                    {
                        name: (
                            blueprint.name
                            .toLowerCase()
                            .replaceAll(
                                " ",
                                "-",
                            )
                        ),

                        version: "0.1.0",

                        private: true,

                        type: "module",

                        scripts: (
                            blueprint
                            .scripts
                        ),
                    },
                    null,
                    2,
                ),
            ),

            this.createFile(
                "tsconfig.json",
                "json",
                JSON.stringify(
                    blueprint
                    .compilerOptions,
                    null,
                    2,
                ),
            ),

            this.createFile(
                "src/index.ts",
                "typescript",
                (
                    template
                    === ScaffoldTemplateType
                    .API
                        ? (
                            [
                                "export async function bootstrap(): Promise<void> {",
                                "    console.log(\"API service initialized\")",
                                "}",
                                "",
                                "void bootstrap()",
                            ]
                            .join(
                                "\n",
                            )
                        )
                        : (
                            [
                                "export function main(): void {",
                                "    console.log(\"Project scaffold initialized\")",
                                "}",
                                "",
                                "main()",
                            ]
                            .join(
                                "\n",
                            )
                        )
                ),
            ),
        ]
    }

    private buildPythonFiles(
        rootDirectory: string,
        blueprint: (
            PythonProjectBlueprint
        ),
        template: (
            ScaffoldTemplateType
        ),
    ): ScaffoldFile[] {

        return [
            this.createFile(
                "pyproject.toml",
                "toml",
                (
                    [
                        "[project]",
                        `name = "${blueprint.name.toLowerCase().replaceAll(" ", "-")}"`,
                        "version = \"0.1.0\"",
                        "requires-python = \">=3.12\"",
                    ]
                    .join(
                        "\n",
                    )
                ),
            ),

            this.createFile(
                "src/main.py",
                "python",
                (
                    template
                    === ScaffoldTemplateType
                    .API
                        ? (
                            [
                                "from fastapi import FastAPI",
                                "",
                                "app = FastAPI()",
                                "",
                                "@app.get(\"/health\")",
                                "async def health() -> dict[str, str]:",
                                "    return {\"status\": \"ok\"}",
                            ]
                            .join(
                                "\n",
                            )
                        )
                        : (
                            [
                                "def main() -> None:",
                                "    print(\"Project scaffold initialized\")",
                                "",
                                "",
                                "if __name__ == \"__main__\":",
                                "    main()",
                            ]
                            .join(
                                "\n",
                            )
                        )
                ),
            ),
        ]
    }

    private createFile(
        relativePath: string,
        language: string,
        content: string,
        executable?: boolean,
    ): ScaffoldFile {

        return {
            fileId: (
                crypto.randomUUID()
            ),

            relativePath,

            language,

            content,

            executable: (
                executable
                ?? false
            ),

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
            ScaffoldRiskLevel
        ),
        description: string,
        mitigation: string,
    ): ScaffoldIssue {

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

    private mapTypeScriptProjectType(
        template: (
            ScaffoldTemplateType
        ),
    ): TypeScriptProjectType {

        switch (
            template
        ) {

            case (
                ScaffoldTemplateType
                .API
            ):

                return (
                    TypeScriptProjectType
                    .SERVICE
                )

            case (
                ScaffoldTemplateType
                .SDK
            ):

                return (
                    TypeScriptProjectType
                    .SDK
                )

            case (
                ScaffoldTemplateType
                .WEB
            ):

                return (
                    TypeScriptProjectType
                    .WEB
                )

            case (
                ScaffoldTemplateType
                .CLI
            ):

                return (
                    TypeScriptProjectType
                    .CLI
                )

            default:

                return (
                    TypeScriptProjectType
                    .LIBRARY
                )
        }
    }

    private mapPythonProjectType(
        template: (
            ScaffoldTemplateType
        ),
    ): PythonProjectType {

        switch (
            template
        ) {

            case (
                ScaffoldTemplateType
                .API
            ):

                return (
                    PythonProjectType
                    .SERVICE
                )

            case (
                ScaffoldTemplateType
                .WORKER
            ):

                return (
                    PythonProjectType
                    .WORKER
                )

            case (
                ScaffoldTemplateType
                .CLI
            ):

                return (
                    PythonProjectType
                    .CLI
                )

            default:

                return (
                    PythonProjectType
                    .LIBRARY
                )
        }
    }
}


export function createProjectScaffolder(
): ProjectScaffolder {

    const scaffolder = (
        new ProjectScaffolder()
    )

    scaffolder.activate()

    return scaffolder
}