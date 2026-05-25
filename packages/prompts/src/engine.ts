/* =========================================================
 * AutoCTO Prompt Engine
 * ========================================================= */

import Handlebars from "handlebars";

import {
  nanoid,
} from "nanoid";

import {
  logger,
} from "@autocto/logger";

import {
  sanitizePrompt,
} from "@autocto/security/src/sanitizer";

/* =========================================================
 * Types
 * ========================================================= */

export interface PromptTemplate {
  id: string;

  name: string;

  description?: string;

  version: string;

  content: string;

  tags?: string[];

  createdAt: Date;

  updatedAt: Date;
}

export interface RenderPromptOptions {
  sanitize?: boolean;

  strict?: boolean;

  trim?: boolean;
}

export interface RenderedPrompt {
  id: string;

  templateId?: string;

  content: string;

  variables: Record<
    string,
    unknown
  >;

  renderedAt: Date;

  tokensEstimated: number;
}

export interface PromptChainStep {
  name: string;

  template: string;

  variables?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Prompt Registry
 * ========================================================= */

const promptRegistry =
  new Map<
    string,
    PromptTemplate
  >();

/* =========================================================
 * Handlebars Helpers
 * ========================================================= */

Handlebars.registerHelper(
  "uppercase",
  (
    value: string
  ) => value.toUpperCase()
);

Handlebars.registerHelper(
  "lowercase",
  (
    value: string
  ) => value.toLowerCase()
);

Handlebars.registerHelper(
  "json",
  (
    value: unknown
  ) =>
    JSON.stringify(
      value,
      null,
      2
    )
);

Handlebars.registerHelper(
  "default",
  (
    value: unknown,
    fallback: unknown
  ) =>
    value ??
    fallback
);

Handlebars.registerHelper(
  "eq",
  (
    a: unknown,
    b: unknown
  ) => a === b
);

/* =========================================================
 * Utilities
 * ========================================================= */

export const estimateTokens =
  (
    text: string
  ): number => {
    return Math.ceil(
      text.length / 4
    );
  };

const normalizeContent =
  (
    content: string,
    trim = true
  ): string => {
    const normalized =
      content.replace(
        /\r\n/g,
        "\n"
      );

    return trim
      ? normalized.trim()
      : normalized;
  };

/* =========================================================
 * Template Management
 * ========================================================= */

export const registerTemplate =
  (
    input: Omit<
      PromptTemplate,
      | "id"
      | "createdAt"
      | "updatedAt"
    > & {
      id?: string;
    }
  ): PromptTemplate => {
    const template: PromptTemplate =
      {
        id:
          input.id ??
          nanoid(),

        name:
          input.name,

        description:
          input.description,

        version:
          input.version,

        content:
          normalizeContent(
            input.content
          ),

        tags:
          input.tags ??
          [],

        createdAt:
          new Date(),

        updatedAt:
          new Date(),
      };

    promptRegistry.set(
      template.id,
      template
    );

    logger.info({
      message:
        "Prompt template registered",

      templateId:
        template.id,

      name:
        template.name,
    });

    return template;
  };

export const getTemplate =
  (
    id: string
  ): PromptTemplate | null => {
    return (
      promptRegistry.get(
        id
      ) ?? null
    );
  };

export const getTemplateByName =
  (
    name: string
  ): PromptTemplate | null => {
    for (const template of promptRegistry.values()) {
      if (
        template.name ===
        name
      ) {
        return template;
      }
    }

    return null;
  };

export const listTemplates =
  (): PromptTemplate[] => {
    return Array.from(
      promptRegistry.values()
    );
  };

export const removeTemplate =
  (
    id: string
  ): boolean => {
    return promptRegistry.delete(
      id
    );
  };

/* =========================================================
 * Prompt Rendering
 * ========================================================= */

export const renderPrompt =
  (
    templateContent: string,
    variables: Record<
      string,
      unknown
    > = {},
    options: RenderPromptOptions = {}
  ): RenderedPrompt => {
    try {
      const compiled =
        Handlebars.compile(
          templateContent,
          {
            strict:
              options.strict ??
              false,

            noEscape: true,
          }
        );

      let rendered =
        compiled(
          variables
        );

      /**
       * Normalize
       */

      rendered =
        normalizeContent(
          rendered,
          options.trim ??
            true
        );

      /**
       * Sanitize
       */

      if (
        options.sanitize !==
        false
      ) {
        rendered =
          sanitizePrompt(
            rendered
          );
      }

      return {
        id: nanoid(),

        content:
          rendered,

        variables,

        renderedAt:
          new Date(),

        tokensEstimated:
          estimateTokens(
            rendered
          ),
      };
    } catch (error) {
      logger.error({
        message:
          "Prompt rendering failed",

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Render Registered Template
 * ========================================================= */

export const renderTemplate =
  (
    templateId: string,
    variables: Record<
      string,
      unknown
    > = {},
    options?: RenderPromptOptions
  ): RenderedPrompt => {
    const template =
      getTemplate(
        templateId
      );

    if (!template) {
      throw new Error(
        `Prompt template not found: ${templateId}`
      );
    }

    const rendered =
      renderPrompt(
        template.content,
        variables,
        options
      );

    return {
      ...rendered,

      templateId:
        template.id,
    };
  };

/* =========================================================
 * Prompt Chains
 * ========================================================= */

export const renderPromptChain =
  async (
    steps: PromptChainStep[],
    globalVariables: Record<
      string,
      unknown
    > = {}
  ): Promise<
    RenderedPrompt[]
  > => {
    const results: RenderedPrompt[] =
      [];

    for (const step of steps) {
      const rendered =
        renderPrompt(
          step.template,
          {
            ...globalVariables,

            ...step.variables,
          }
        );

      results.push(
        rendered
      );
    }

    return results;
  };

/* =========================================================
 * Prompt Composition
 * ========================================================= */

export const composePrompts =
  (
    prompts: Array<
      string | RenderedPrompt
    >,
    separator = "\n\n"
  ): string => {
    return prompts
      .map(
        (
          prompt
        ) =>
          typeof prompt ===
          "string"
            ? prompt
            : prompt.content
      )
      .join(separator)
      .trim();
  };

/* =========================================================
 * System Prompt Builder
 * ========================================================= */

export const buildSystemPrompt =
  (
    sections: Array<{
      title: string;

      content: string;
    }>
  ): string => {
    return sections
      .map(
        (
          section
        ) =>
          `# ${section.title}\n${section.content}`
      )
      .join("\n\n")
      .trim();
  };

/* =========================================================
 * Prompt Versioning
 * ========================================================= */

export const cloneTemplate =
  (
    templateId: string,
    version: string
  ): PromptTemplate => {
    const template =
      getTemplate(
        templateId
      );

    if (!template) {
      throw new Error(
        `Template not found: ${templateId}`
      );
    }

    return registerTemplate(
      {
        name:
          template.name,

        description:
          template.description,

        content:
          template.content,

        tags:
          template.tags,

        version,
      }
    );
  };

/* =========================================================
 * Validation
 * ========================================================= */

export const validateTemplate =
  (
    content: string
  ): {
    valid: boolean;

    errors: string[];
  } => {
    const errors: string[] =
      [];

    try {
      Handlebars.parse(
        content
      );
    } catch (error) {
      errors.push(
        error instanceof
          Error
          ? error.message
          : "Unknown Handlebars parsing error"
      );
    }

    return {
      valid:
        errors.length ===
        0,

      errors,
    };
  };

/* =========================================================
 * Default Templates
 * ========================================================= */

registerTemplate({
  name:
    "system.assistant",

  version: "1.0.0",

  content: `
You are AutoCTO AI Assistant.

You help users manage software projects, workflows, deployments, and AI agents.

Always provide:
- accurate technical responses
- production-ready code
- security-first recommendations
- concise explanations
  `,

  tags: [
    "system",
    "assistant",
  ],
});

registerTemplate({
  name:
    "agent.code-review",

  version: "1.0.0",

  content: `
Review the following code carefully.

Focus on:
- bugs
- performance
- security vulnerabilities
- scalability
- maintainability
- production readiness

Code:
{{code}}
  `,

  tags: [
    "agent",
    "review",
  ],
});

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  registerTemplate,

  getTemplate,

  getTemplateByName,

  listTemplates,

  removeTemplate,

  renderPrompt,

  renderTemplate,

  renderPromptChain,

  composePrompts,

  buildSystemPrompt,

  cloneTemplate,

  validateTemplate,

  estimateTokens,
};