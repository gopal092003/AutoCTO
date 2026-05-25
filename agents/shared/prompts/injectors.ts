import { readFile } from "node:fs/promises"

import YAML from "yaml"

import {
    JsonObject,
} from "../../sdk/types.js"


export enum PromptInjectorStatus {

    PENDING = "pending",

    ACTIVE = "active",

    DISABLED = "disabled",

    FAILED = "failed",
}


export enum PromptInjectionStrategy {

    APPEND = "append",

    PREPEND = "prepend",

    MERGE = "merge",

    OVERRIDE = "override",
}


export interface PromptSection {

    sectionId: string

    sectionName: string

    content: string

    enabled: boolean

    metadata: Record<
        string,
        string
    >
}


export interface PromptInjectionResult {

    successful: boolean

    strategy: (
        PromptInjectionStrategy
    )

    sectionsInjected: number

    output: string

    metadata: Record<
        string,
        string
    >

    snapshot(): JsonObject

    serialize(): JsonObject
}


export class PromptInjector {

    public readonly injectorId: string

    public readonly promptsPath: string

    public readonly createdAt: string

    public status: (
        PromptInjectorStatus
    )

    public totalLoads: number

    public failedLoads: number

    public injectedPrompts: number

    public constructor(
        promptsPath: string,
    ) {

        this.injectorId = (
            crypto.randomUUID()
        )

        this.promptsPath = (
            promptsPath
        )

        this.createdAt = (
            new Date()
            .toISOString()
        )

        this.status = (
            PromptInjectorStatus
            .PENDING
        )

        this.totalLoads = 0

        this.failedLoads = 0

        this.injectedPrompts = 0
    }

    public activate(): void {

        this.status = (
            PromptInjectorStatus
            .ACTIVE
        )
    }

    public disable(): void {

        this.status = (
            PromptInjectorStatus
            .DISABLED
        )
    }

    public fail(): void {

        this.status = (
            PromptInjectorStatus
            .FAILED
        )
    }

    public async loadPrompt(
        relativePath: string,
    ): Promise<JsonObject> {

        this.totalLoads += 1

        try {

            const absolutePath = (
                `${this.promptsPath}/${relativePath}`
            )

            const promptContent = (
                await readFile(
                    absolutePath,
                    {
                        encoding: "utf-8",
                    },
                )
            )

            const parsedContent = (
                YAML.parse(
                    promptContent,
                ) as JsonObject
            )

            return parsedContent

        } catch (error) {

            this.failedLoads += 1

            this.fail()

            throw error
        }
    }

    public async injectPromptSections(
        basePrompt: string,
        sections: PromptSection[],
        strategy: (
            PromptInjectionStrategy
        ),
    ): Promise<
        PromptInjectionResult
    > {

        const enabledSections = (
            sections.filter(
                (
                    section,
                ) => {

                    return (
                        section.enabled
                    )
                },
            )
        )

        let output = basePrompt

        if (
            strategy
            === PromptInjectionStrategy
            .PREPEND
        ) {

            const prependedContent = (
                enabledSections
                .map(
                    (
                        section,
                    ) => {

                        return (
                            section
                            .content
                        )
                    },
                )
                .join("\n\n")
            )

            output = (
                prependedContent
                + "\n\n"
                + basePrompt
            )
        }

        else if (
            strategy
            === PromptInjectionStrategy
            .APPEND
        ) {

            const appendedContent = (
                enabledSections
                .map(
                    (
                        section,
                    ) => {

                        return (
                            section
                            .content
                        )
                    },
                )
                .join("\n\n")
            )

            output = (
                basePrompt
                + "\n\n"
                + appendedContent
            )
        }

        else if (
            strategy
            === PromptInjectionStrategy
            .MERGE
        ) {

            const mergedContent = (
                enabledSections
                .map(
                    (
                        section,
                    ) => {

                        return [
                            `# ${section.sectionName}`,
                            "",
                            section.content,
                        ].join(
                            "\n",
                        )
                    },
                )
                .join("\n\n")
            )

            output = [
                basePrompt,
                "",
                mergedContent,
            ].join(
                "\n",
            )
        }

        else if (
            strategy
            === PromptInjectionStrategy
            .OVERRIDE
        ) {

            output = (
                enabledSections
                .map(
                    (
                        section,
                    ) => {

                        return (
                            section
                            .content
                        )
                    },
                )
                .join("\n\n")
            )
        }

        this.injectedPrompts += 1

        return {
            successful: true,

            strategy,

            sectionsInjected: (
                enabledSections
                .length
            ),

            output,

            metadata: {
                injectorId: (
                    this.injectorId
                ),
            },

            snapshot: () => {

                return {
                    successful: true,

                    strategy,

                    sectionsInjected: (
                        enabledSections
                        .length
                    ),

                    outputLength: (
                        output.length
                    ),

                    metadata: {
                        injectorId: (
                            this
                            .injectorId
                        ),
                    },
                }
            },

            serialize: () => {

                return {
                    successful: true,

                    strategy,

                    sectionsInjected: (
                        enabledSections
                        .length
                    ),

                    output,

                    metadata: {
                        injectorId: (
                            this
                            .injectorId
                        ),
                    },
                }
            },
        }
    }

    public snapshot(): JsonObject {

        return {
            injectorId: (
                this.injectorId
            ),

            promptsPath: (
                this.promptsPath
            ),

            status: this.status,

            totalLoads: (
                this.totalLoads
            ),

            failedLoads: (
                this.failedLoads
            ),

            injectedPrompts: (
                this.injectedPrompts
            ),

            createdAt: (
                this.createdAt
            ),
        }
    }

    public serialize(): JsonObject {

        return this.snapshot()
    }
}


export function createPromptSection(
    sectionName: string,
    content: string,
    metadata?: Record<
        string,
        string
    >,
): PromptSection {

    return {
        sectionId: (
            crypto.randomUUID()
        ),

        sectionName,

        content,

        enabled: true,

        metadata: (
            metadata ?? {}
        ),
    }
}


export function createPromptInjector(
    promptsPath: string,
): PromptInjector {

    const injector = (
        new PromptInjector(
            promptsPath,
        )
    )

    injector.activate()

    return injector
}