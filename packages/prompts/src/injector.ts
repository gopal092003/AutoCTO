/* =========================================================
 * AutoCTO Prompt Injector
 * ========================================================= */

import {
  nanoid,
} from "nanoid";

import {
  logger,
} from "@autocto/logger";

import {
  sanitizePrompt,
} from "@autocto/security/src/sanitizer";

import {
  renderPrompt,
  composePrompts,
  type RenderedPrompt,
} from "./engine";

/* =========================================================
 * Types
 * ========================================================= */

export interface PromptInjection {
  id: string;

  key: string;

  content: string;

  enabled: boolean;

  priority: number;

  createdAt: Date;
}

export interface InjectionContext {
  userId?: string;

  organizationId?: string;

  projectId?: string;

  workflowId?: string;

  environment?: string;

  role?: string;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface InjectOptions {
  sanitize?: boolean;

  separator?: string;

  dedupe?: boolean;
}

export interface InjectionRule {
  id: string;

  name: string;

  enabled: boolean;

  condition: (
    context: InjectionContext
  ) => boolean;

  content: string;

  priority: number;
}

/* =========================================================
 * Registries
 * ========================================================= */

const injectionRegistry =
  new Map<
    string,
    PromptInjection
  >();

const injectionRuleRegistry =
  new Map<
    string,
    InjectionRule
  >();

/* =========================================================
 * Utilities
 * ========================================================= */

const normalizePrompt =
  (
    value: string
  ): string => {
    return value
      .replace(
        /\r\n/g,
        "\n"
      )
      .trim();
  };

const dedupePrompts =
  (
    prompts: string[]
  ): string[] => {
    return [
      ...new Set(
        prompts.map(
          (
            prompt
          ) =>
            normalizePrompt(
              prompt
            )
        )
      ),
    ];
  };

/* =========================================================
 * Injection Management
 * ========================================================= */

export const registerInjection =
  (
    input: Omit<
      PromptInjection,
      | "id"
      | "createdAt"
    > & {
      id?: string;
    }
  ): PromptInjection => {
    const injection: PromptInjection =
      {
        id:
          input.id ??
          nanoid(),

        key:
          input.key,

        content:
          normalizePrompt(
            input.content
          ),

        enabled:
          input.enabled ??
          true,

        priority:
          input.priority ??
          0,

        createdAt:
          new Date(),
      };

    injectionRegistry.set(
      injection.id,
      injection
    );

    logger.info({
      message:
        "Prompt injection registered",

      injectionId:
        injection.id,

      key:
        injection.key,
    });

    return injection;
  };

export const removeInjection =
  (
    id: string
  ): boolean => {
    return injectionRegistry.delete(
      id
    );
  };

export const listInjections =
  (): PromptInjection[] => {
    return Array.from(
      injectionRegistry.values()
    ).sort(
      (
        a,
        b
      ) =>
        b.priority -
        a.priority
    );
  };

/* =========================================================
 * Rule Management
 * ========================================================= */

export const registerInjectionRule =
  (
    input: Omit<
      InjectionRule,
      "id"
    > & {
      id?: string;
    }
  ): InjectionRule => {
    const rule: InjectionRule =
      {
        id:
          input.id ??
          nanoid(),

        name:
          input.name,

        enabled:
          input.enabled ??
          true,

        condition:
          input.condition,

        content:
          normalizePrompt(
            input.content
          ),

        priority:
          input.priority ??
          0,
      };

    injectionRuleRegistry.set(
      rule.id,
      rule
    );

    logger.info({
      message:
        "Prompt injection rule registered",

      ruleId:
        rule.id,

      name:
        rule.name,
    });

    return rule;
  };

export const removeInjectionRule =
  (
    id: string
  ): boolean => {
    return injectionRuleRegistry.delete(
      id
    );
  };

export const listInjectionRules =
  (): InjectionRule[] => {
    return Array.from(
      injectionRuleRegistry.values()
    ).sort(
      (
        a,
        b
      ) =>
        b.priority -
        a.priority
    );
  };

/* =========================================================
 * Resolve Injections
 * ========================================================= */

export const resolveInjections =
  (
    context: InjectionContext = {}
  ): string[] => {
    const prompts: Array<{
      content: string;

      priority: number;
    }> = [];

    /**
     * Static Injections
     */

    for (const injection of injectionRegistry.values()) {
      if (
        injection.enabled
      ) {
        prompts.push({
          content:
            injection.content,

          priority:
            injection.priority,
        });
      }
    }

    /**
     * Dynamic Rules
     */

    for (const rule of injectionRuleRegistry.values()) {
      try {
        if (
          rule.enabled &&
          rule.condition(
            context
          )
        ) {
          prompts.push({
            content:
              rule.content,

            priority:
              rule.priority,
          });
        }
      } catch (error) {
        logger.error({
          message:
            "Injection rule evaluation failed",

          ruleId:
            rule.id,

          error,
        });
      }
    }

    return prompts
      .sort(
        (
          a,
          b
        ) =>
          b.priority -
          a.priority
      )
      .map(
        (
          item
        ) =>
          item.content
      );
  };

/* =========================================================
 * Inject Prompts
 * ========================================================= */

export const injectPrompts =
  (
    basePrompt: string,
    context: InjectionContext = {},
    options: InjectOptions = {}
  ): RenderedPrompt => {
    const resolved =
      resolveInjections(
        context
      );

    const prompts =
      options.dedupe !==
      false
        ? dedupePrompts(
            [
              ...resolved,

              basePrompt,
            ]
          )
        : [
            ...resolved,

            basePrompt,
          ];

    let content =
      composePrompts(
        prompts,
        options.separator ??
          "\n\n"
      );

    /**
     * Sanitize
     */

    if (
      options.sanitize !==
      false
    ) {
      content =
        sanitizePrompt(
          content
        );
    }

    return renderPrompt(
      content,
      {},
      {
        sanitize: false,
      }
    );
  };

/* =========================================================
 * Scoped Injection
 * ========================================================= */

export const injectScopedPrompt =
  (
    scope:
      | "system"
      | "workflow"
      | "agent"
      | "deployment",
    basePrompt: string,
    context: InjectionContext = {}
  ): RenderedPrompt => {
    return injectPrompts(
      basePrompt,
      {
        ...context,

        metadata: {
          ...context.metadata,

          scope,
        },
      }
    );
  };

/* =========================================================
 * Contextual Prompt Builder
 * ========================================================= */

export const buildContextPrompt =
  (
    context: InjectionContext
  ): string => {
    const sections: string[] =
      [];

    if (
      context.organizationId
    ) {
      sections.push(
        `Organization ID: ${context.organizationId}`
      );
    }

    if (
      context.projectId
    ) {
      sections.push(
        `Project ID: ${context.projectId}`
      );
    }

    if (
      context.workflowId
    ) {
      sections.push(
        `Workflow ID: ${context.workflowId}`
      );
    }

    if (
      context.environment
    ) {
      sections.push(
        `Environment: ${context.environment}`
      );
    }

    if (
      context.role
    ) {
      sections.push(
        `Role: ${context.role}`
      );
    }

    return sections.join(
      "\n"
    );
  };

/* =========================================================
 * Default Injections
 * ========================================================= */

registerInjection({
  key:
    "system.security",

  priority: 100,

  enabled: true,

  content: `
Follow security best practices.
Never expose secrets, tokens, API keys, or sensitive credentials.
Always validate inputs and sanitize outputs.
  `,
});

registerInjection({
  key:
    "system.production",

  priority: 90,

  enabled: true,

  content: `
Generate production-ready outputs.
Focus on scalability, observability, maintainability, and reliability.
  `,
});

registerInjectionRule({
  name:
    "production-environment",

  enabled: true,

  priority: 80,

  condition: (
    context
  ) =>
    context.environment ===
    "production",

  content: `
Environment is production.
Prioritize reliability, fault tolerance, monitoring, and rollback safety.
  `,
});

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  registerInjection,

  removeInjection,

  listInjections,

  registerInjectionRule,

  removeInjectionRule,

  listInjectionRules,

  resolveInjections,

  injectPrompts,

  injectScopedPrompt,

  buildContextPrompt,
};