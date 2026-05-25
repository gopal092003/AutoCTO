/* =========================================================
 * AutoCTO Workflow Schemas
 * ========================================================= */

import {
  z,
} from "zod";

/* =========================================================
 * Enums
 * ========================================================= */

export const workflowStatusSchema =
  z.enum([
    "DRAFT",
    "ACTIVE",
    "PAUSED",
    "FAILED",
    "COMPLETED",
    "ARCHIVED",
  ]);

export const workflowTriggerSchema =
  z.enum([
    "MANUAL",
    "CRON",
    "WEBHOOK",
    "EVENT",
    "API",
    "SCHEDULED",
  ]);

export const workflowStepTypeSchema =
  z.enum([
    "AGENT",
    "HTTP",
    "SCRIPT",
    "CONDITION",
    "DELAY",
    "TRANSFORM",
    "NOTIFICATION",
    "DATABASE",
    "QUEUE",
    "CUSTOM",
  ]);

export const workflowExecutionStatusSchema =
  z.enum([
    "PENDING",
    "RUNNING",
    "COMPLETED",
    "FAILED",
    "CANCELLED",
    "TIMEOUT",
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

const cronSchema =
  z
    .string()
    .regex(
      /^(\*|([0-5]?\d))(\/\d+)?(\s+(\*|([01]?\d|2[0-3]))(\/\d+)?){4}$/,
      "Invalid cron expression"
    );

/* =========================================================
 * Workflow Variables
 * ========================================================= */

export const workflowVariableSchema =
  z.object({
    key:
      z
        .string()
        .min(1)
        .max(100),

    value:
      z.unknown(),

    secret:
      z.boolean().default(
        false
      ),

    description:
      z
        .string()
        .max(500)
        .optional(),
  });

/* =========================================================
 * Workflow Step
 * ========================================================= */

export const workflowStepSchema =
  z.object({
    id:
      z
        .string()
        .min(1)
        .max(100),

    name:
      z
        .string()
        .min(2)
        .max(100),

    description:
      z
        .string()
        .max(1000)
        .optional(),

    type:
      workflowStepTypeSchema,

    enabled:
      z.boolean().default(
        true
      ),

    timeoutMs:
      z
        .number()
        .int()
        .positive()
        .max(3600000)
        .default(300000),

    retryAttempts:
      z
        .number()
        .int()
        .min(0)
        .max(10)
        .default(3),

    retryDelayMs:
      z
        .number()
        .int()
        .min(0)
        .max(600000)
        .default(1000),

    dependsOn:
      z
        .array(
          z.string()
        )
        .default([]),

    configuration:
      z.record(
        z.string(),
        z.unknown()
      ),

    conditions:
      z
        .array(
          z.string()
        )
        .default([]),

    metadata:
      z
        .record(
          z.string(),
          z.unknown()
        )
        .optional(),
  });

/* =========================================================
 * Workflow Trigger Config
 * ========================================================= */

export const workflowTriggerConfigSchema =
  z.object({
    type:
      workflowTriggerSchema,

    cron:
      cronSchema.optional(),

    webhookSecret:
      z
        .string()
        .min(8)
        .optional(),

    eventName:
      z
        .string()
        .max(200)
        .optional(),

    enabled:
      z.boolean().default(
        true
      ),

    timezone:
      z
        .string()
        .max(100)
        .default("UTC"),
  });

/* =========================================================
 * Workflow Definition
 * ========================================================= */

export const workflowDefinitionSchema =
  z.object({
    version:
      z
        .string()
        .default("1.0.0"),

    trigger:
      workflowTriggerConfigSchema,

    variables:
      z
        .array(
          workflowVariableSchema
        )
        .default([]),

    steps:
      z
        .array(
          workflowStepSchema
        )
        .min(
          1,
          "Workflow must contain at least one step"
        ),

    parallel:
      z.boolean().default(
        false
      ),

    timeoutMs:
      z
        .number()
        .int()
        .positive()
        .max(86400000)
        .default(3600000),

    metadata:
      z
        .record(
          z.string(),
          z.unknown()
        )
        .optional(),
  });

/* =========================================================
 * Create Workflow
 * ========================================================= */

export const createWorkflowSchema =
  z.object({
    name:
      z
        .string()
        .min(
          2,
          "Workflow name must be at least 2 characters"
        )
        .max(
          100,
          "Workflow name too long"
        ),

    description:
      z
        .string()
        .max(2000)
        .optional(),

    projectId:
      cuidSchema,

    createdById:
      cuidSchema,

    definition:
      workflowDefinitionSchema,

    version:
      z
        .string()
        .default("1.0.0"),
  });

/* =========================================================
 * Update Workflow
 * ========================================================= */

export const updateWorkflowSchema =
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

      status:
        workflowStatusSchema.optional(),

      definition:
        workflowDefinitionSchema.partial().optional(),

      version:
        z
          .string()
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
 * Execute Workflow
 * ========================================================= */

export const executeWorkflowSchema =
  z.object({
    workflowId:
      cuidSchema,

    input:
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

    async:
      z.boolean().default(
        true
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

    correlationId:
      z
        .string()
        .max(200)
        .optional(),
  });

/* =========================================================
 * Workflow Query
 * ========================================================= */

export const workflowQuerySchema =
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
      workflowStatusSchema.optional(),

    trigger:
      workflowTriggerSchema.optional(),

    projectId:
      cuidSchema.optional(),

    createdById:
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
 * Workflow Execution Result
 * ========================================================= */

export const workflowExecutionResultSchema =
  z.object({
    executionId:
      cuidSchema,

    workflowId:
      cuidSchema,

    status:
      workflowExecutionStatusSchema,

    startedAt:
      z.date(),

    completedAt:
      z.date().nullable(),

    durationMs:
      z.number().nullable(),

    output:
      z.unknown().nullable(),

    error:
      z.string().nullable(),

    steps:
      z.array(
        z.object({
          stepId:
            z.string(),

          status:
            workflowExecutionStatusSchema,

          durationMs:
            z.number().nullable(),

          output:
            z.unknown().nullable(),

          error:
            z.string().nullable(),
        })
      ),
  });

/* =========================================================
 * Workflow Metrics
 * ========================================================= */

export const workflowMetricsSchema =
  z.object({
    workflowId:
      cuidSchema,

    totalExecutions:
      z.number().int(),

    successfulExecutions:
      z.number().int(),

    failedExecutions:
      z.number().int(),

    averageExecutionTimeMs:
      z.number(),

    lastExecutedAt:
      z.date().nullable(),

    activeExecutions:
      z.number().int(),
  });

/* =========================================================
 * Workflow Response
 * ========================================================= */

export const workflowResponseSchema =
  z.object({
    id:
      cuidSchema,

    name:
      z.string(),

    description:
      z.string().nullable(),

    version:
      z.string(),

    status:
      workflowStatusSchema,

    projectId:
      cuidSchema,

    createdById:
      cuidSchema,

    definition:
      workflowDefinitionSchema,

    createdAt:
      z.date(),

    updatedAt:
      z.date(),

    lastExecutedAt:
      z.date().nullable(),
  });

/* =========================================================
 * Types
 * ========================================================= */

export type WorkflowStatus =
  z.infer<
    typeof workflowStatusSchema
  >;

export type WorkflowTrigger =
  z.infer<
    typeof workflowTriggerSchema
  >;

export type WorkflowStepType =
  z.infer<
    typeof workflowStepTypeSchema
  >;

export type WorkflowExecutionStatus =
  z.infer<
    typeof workflowExecutionStatusSchema
  >;

export type WorkflowVariable =
  z.infer<
    typeof workflowVariableSchema
  >;

export type WorkflowStep =
  z.infer<
    typeof workflowStepSchema
  >;

export type WorkflowTriggerConfig =
  z.infer<
    typeof workflowTriggerConfigSchema
  >;

export type WorkflowDefinition =
  z.infer<
    typeof workflowDefinitionSchema
  >;

export type CreateWorkflowInput =
  z.infer<
    typeof createWorkflowSchema
  >;

export type UpdateWorkflowInput =
  z.infer<
    typeof updateWorkflowSchema
  >;

export type ExecuteWorkflowInput =
  z.infer<
    typeof executeWorkflowSchema
  >;

export type WorkflowQueryInput =
  z.infer<
    typeof workflowQuerySchema
  >;

export type WorkflowExecutionResult =
  z.infer<
    typeof workflowExecutionResultSchema
  >;

export type WorkflowMetrics =
  z.infer<
    typeof workflowMetricsSchema
  >;

export type WorkflowResponse =
  z.infer<
    typeof workflowResponseSchema
  >;

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  workflowStatusSchema,

  workflowTriggerSchema,

  workflowStepTypeSchema,

  workflowExecutionStatusSchema,

  workflowVariableSchema,

  workflowStepSchema,

  workflowTriggerConfigSchema,

  workflowDefinitionSchema,

  createWorkflowSchema,

  updateWorkflowSchema,

  executeWorkflowSchema,

  workflowQuerySchema,

  workflowExecutionResultSchema,

  workflowMetricsSchema,

  workflowResponseSchema,
};