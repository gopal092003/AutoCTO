/* =========================================================
 * AutoCTO Agent Schemas
 * ========================================================= */

import {
  z,
} from "zod";

/* =========================================================
 * Enums
 * ========================================================= */

export const agentStatusSchema =
  z.enum([
    "IDLE",
    "RUNNING",
    "FAILED",
    "DISABLED",
  ]);

export const agentProviderSchema =
  z.enum([
    "openai",
    "anthropic",
    "google",
    "mistral",
    "ollama",
    "custom",
  ]);

export const agentRoleSchema =
  z.enum([
    "planner",
    "developer",
    "reviewer",
    "researcher",
    "security",
    "devops",
    "tester",
    "manager",
    "assistant",
    "custom",
  ]);

export const memoryTypeSchema =
  z.enum([
    "short_term",
    "long_term",
    "vector",
    "episodic",
  ]);

/* =========================================================
 * Shared Validators
 * ========================================================= */

const cuidSchema =
  z
    .string()
    .regex(
      /^c[a-z0-9]{24}$/i,
      "Invalid CUID"
    );

const modelSchema =
  z
    .string()
    .min(
      2,
      "Model name is required"
    )
    .max(
      100,
      "Model name too long"
    );

/* =========================================================
 * Tool Schema
 * ========================================================= */

export const agentToolSchema =
  z.object({
    name:
      z
        .string()
        .min(1)
        .max(100),

    description:
      z
        .string()
        .max(1000)
        .optional(),

    enabled:
      z.boolean().default(
        true
      ),

    timeoutMs:
      z
        .number()
        .int()
        .positive()
        .max(300000)
        .default(30000),

    permissions:
      z
        .array(
          z.string()
        )
        .default([]),
  });

/* =========================================================
 * Memory Config
 * ========================================================= */

export const memoryConfigSchema =
  z.object({
    enabled:
      z.boolean().default(
        true
      ),

    type:
      memoryTypeSchema.default(
        "short_term"
      ),

    maxEntries:
      z
        .number()
        .int()
        .positive()
        .max(100000)
        .default(1000),

    retentionDays:
      z
        .number()
        .int()
        .positive()
        .max(3650)
        .default(30),
  });

/* =========================================================
 * Agent Configuration
 * ========================================================= */

export const agentConfigurationSchema =
  z.object({
    temperature:
      z
        .number()
        .min(0)
        .max(2)
        .default(0.7),

    maxTokens:
      z
        .number()
        .int()
        .positive()
        .max(200000)
        .default(4096),

    topP:
      z
        .number()
        .min(0)
        .max(1)
        .default(1),

    frequencyPenalty:
      z
        .number()
        .min(-2)
        .max(2)
        .default(0),

    presencePenalty:
      z
        .number()
        .min(-2)
        .max(2)
        .default(0),

    systemPrompt:
      z
        .string()
        .max(20000)
        .optional(),

    tools:
      z
        .array(
          agentToolSchema
        )
        .default([]),

    memory:
      memoryConfigSchema.default(
        {}
      ),

    streaming:
      z.boolean().default(
        true
      ),

    retries:
      z
        .number()
        .int()
        .min(0)
        .max(10)
        .default(3),

    timeoutMs:
      z
        .number()
        .int()
        .positive()
        .max(600000)
        .default(60000),
  });

/* =========================================================
 * Create Agent
 * ========================================================= */

export const createAgentSchema =
  z.object({
    name:
      z
        .string()
        .min(
          2,
          "Agent name must be at least 2 characters"
        )
        .max(
          100,
          "Agent name too long"
        ),

    description:
      z
        .string()
        .max(2000)
        .optional(),

    role:
      agentRoleSchema,

    provider:
      agentProviderSchema,

    model:
      modelSchema,

    workflowId:
      cuidSchema,

    configuration:
      agentConfigurationSchema,

    tags:
      z
        .array(
          z.string()
        )
        .max(20)
        .default([]),
  });

/* =========================================================
 * Update Agent
 * ========================================================= */

export const updateAgentSchema =
  z
    .object({
      name:
        z
          .string()
          .min(2)
          .max(100)
          .optional(),

      description:
        z
          .string()
          .max(2000)
          .optional(),

      role:
        agentRoleSchema.optional(),

      provider:
        agentProviderSchema.optional(),

      model:
        modelSchema.optional(),

      status:
        agentStatusSchema.optional(),

      configuration:
        agentConfigurationSchema.partial().optional(),

      tags:
        z
          .array(
            z.string()
          )
          .max(20)
          .optional(),
    })
    .refine(
      (data) =>
        Object.keys(data)
          .length > 0,
      {
        message:
          "At least one field must be updated",
      }
    );

/* =========================================================
 * Agent Execution
 * ========================================================= */

export const agentExecutionSchema =
  z.object({
    agentId:
      cuidSchema,

    prompt:
      z
        .string()
        .min(
          1,
          "Prompt is required"
        )
        .max(
          100000,
          "Prompt too large"
        ),

    context:
      z
        .record(
          z.string(),
          z.unknown()
        )
        .optional(),

    variables:
      z
        .record(
          z.string(),
          z.unknown()
        )
        .optional(),

    stream:
      z.boolean().default(
        false
      ),

    priority:
      z
        .enum([
          "LOW",
          "NORMAL",
          "HIGH",
          "CRITICAL",
        ])
        .default(
          "NORMAL"
        ),
  });

/* =========================================================
 * Batch Execution
 * ========================================================= */

export const batchAgentExecutionSchema =
  z.object({
    agentIds:
      z
        .array(
          cuidSchema
        )
        .min(1)
        .max(100),

    prompt:
      z
        .string()
        .min(1)
        .max(100000),

    context:
      z
        .record(
          z.string(),
          z.unknown()
        )
        .optional(),

    parallel:
      z.boolean().default(
        true
      ),
  });

/* =========================================================
 * Agent Query
 * ========================================================= */

export const agentQuerySchema =
  z.object({
    page:
      z.coerce
        .number()
        .int()
        .positive()
        .default(1),

    limit:
      z.coerce
        .number()
        .int()
        .positive()
        .max(100)
        .default(20),

    search:
      z
        .string()
        .max(200)
        .optional(),

    status:
      agentStatusSchema.optional(),

    provider:
      agentProviderSchema.optional(),

    role:
      agentRoleSchema.optional(),

    workflowId:
      cuidSchema.optional(),

    sortBy:
      z
        .enum([
          "createdAt",
          "updatedAt",
          "name",
        ])
        .default(
          "createdAt"
        ),

    sortOrder:
      z
        .enum([
          "asc",
          "desc",
        ])
        .default(
          "desc"
        ),
  });

/* =========================================================
 * Agent Metrics
 * ========================================================= */

export const agentMetricsSchema =
  z.object({
    agentId:
      cuidSchema,

    totalExecutions:
      z.number().int(),

    successfulExecutions:
      z.number().int(),

    failedExecutions:
      z.number().int(),

    averageLatencyMs:
      z.number(),

    averageTokenUsage:
      z.number(),

    estimatedCost:
      z.number(),

    lastExecutionAt:
      z.date().nullable(),
  });

/* =========================================================
 * Agent Response
 * ========================================================= */

export const agentResponseSchema =
  z.object({
    id: cuidSchema,

    name: z.string(),

    description:
      z.string().nullable(),

    role:
      agentRoleSchema,

    provider:
      agentProviderSchema,

    model:
      z.string(),

    status:
      agentStatusSchema,

    workflowId:
      cuidSchema,

    configuration:
      agentConfigurationSchema,

    tags:
      z.array(
        z.string()
      ),

    createdAt:
      z.date(),

    updatedAt:
      z.date(),
  });

/* =========================================================
 * Execution Result
 * ========================================================= */

export const executionResultSchema =
  z.object({
    executionId:
      cuidSchema,

    success:
      z.boolean(),

    output:
      z.unknown(),

    tokensUsed:
      z.number().int(),

    latencyMs:
      z.number(),

    estimatedCost:
      z.number(),

    provider:
      agentProviderSchema,

    model:
      z.string(),

    createdAt:
      z.date(),

    error:
      z.string().nullable(),
  });

/* =========================================================
 * Types
 * ========================================================= */

export type AgentStatus =
  z.infer<
    typeof agentStatusSchema
  >;

export type AgentProvider =
  z.infer<
    typeof agentProviderSchema
  >;

export type AgentRole =
  z.infer<
    typeof agentRoleSchema
  >;

export type MemoryType =
  z.infer<
    typeof memoryTypeSchema
  >;

export type AgentTool =
  z.infer<
    typeof agentToolSchema
  >;

export type MemoryConfig =
  z.infer<
    typeof memoryConfigSchema
  >;

export type AgentConfiguration =
  z.infer<
    typeof agentConfigurationSchema
  >;

export type CreateAgentInput =
  z.infer<
    typeof createAgentSchema
  >;

export type UpdateAgentInput =
  z.infer<
    typeof updateAgentSchema
  >;

export type AgentExecutionInput =
  z.infer<
    typeof agentExecutionSchema
  >;

export type BatchAgentExecutionInput =
  z.infer<
    typeof batchAgentExecutionSchema
  >;

export type AgentQueryInput =
  z.infer<
    typeof agentQuerySchema
  >;

export type AgentMetrics =
  z.infer<
    typeof agentMetricsSchema
  >;

export type AgentResponse =
  z.infer<
    typeof agentResponseSchema
  >;

export type ExecutionResult =
  z.infer<
    typeof executionResultSchema
  >;

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  agentStatusSchema,

  agentProviderSchema,

  agentRoleSchema,

  memoryTypeSchema,

  agentToolSchema,

  memoryConfigSchema,

  agentConfigurationSchema,

  createAgentSchema,

  updateAgentSchema,

  agentExecutionSchema,

  batchAgentExecutionSchema,

  agentQuerySchema,

  agentMetricsSchema,

  agentResponseSchema,

  executionResultSchema,
};