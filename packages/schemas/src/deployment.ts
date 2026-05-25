/* =========================================================
 * AutoCTO Deployment Schemas
 * ========================================================= */

import {
  z,
} from "zod";

/* =========================================================
 * Enums
 * ========================================================= */

export const deploymentStatusSchema =
  z.enum([
    "PENDING",
    "BUILDING",
    "DEPLOYING",
    "SUCCESS",
    "FAILED",
    "ROLLED_BACK",
    "CANCELLED",
  ]);

export const deploymentEnvironmentSchema =
  z.enum([
    "development",
    "preview",
    "staging",
    "production",
  ]);

export const deploymentProviderSchema =
  z.enum([
    "docker",
    "kubernetes",
    "aws",
    "gcp",
    "azure",
    "vercel",
    "railway",
    "render",
    "flyio",
    "custom",
  ]);

export const deploymentStrategySchema =
  z.enum([
    "rolling",
    "blue_green",
    "canary",
    "recreate",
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

const semverSchema =
  z
    .string()
    .regex(
      /^v?\d+\.\d+\.\d+(-[\w.-]+)?$/,
      "Invalid semantic version"
    );

const commitShaSchema =
  z
    .string()
    .regex(
      /^[a-f0-9]{7,40}$/i,
      "Invalid commit SHA"
    );

/* =========================================================
 * Environment Variables
 * ========================================================= */

export const deploymentEnvVarSchema =
  z.object({
    key:
      z
        .string()
        .min(1)
        .max(100),

    value:
      z
        .string()
        .max(10000),

    secret:
      z.boolean().default(
        false
      ),
  });

/* =========================================================
 * Resource Limits
 * ========================================================= */

export const resourceLimitsSchema =
  z.object({
    cpu:
      z
        .string()
        .default("500m"),

    memory:
      z
        .string()
        .default("512Mi"),

    storage:
      z
        .string()
        .optional(),

    replicas:
      z
        .number()
        .int()
        .min(1)
        .max(100)
        .default(1),
  });

/* =========================================================
 * Health Check
 * ========================================================= */

export const healthCheckSchema =
  z.object({
    enabled:
      z.boolean().default(
        true
      ),

    path:
      z
        .string()
        .default("/health"),

    intervalSeconds:
      z
        .number()
        .int()
        .positive()
        .max(300)
        .default(30),

    timeoutSeconds:
      z
        .number()
        .int()
        .positive()
        .max(60)
        .default(10),

    retries:
      z
        .number()
        .int()
        .min(1)
        .max(20)
        .default(3),
  });

/* =========================================================
 * Deployment Configuration
 * ========================================================= */

export const deploymentConfigurationSchema =
  z.object({
    provider:
      deploymentProviderSchema,

    strategy:
      deploymentStrategySchema.default(
        "rolling"
      ),

    buildCommand:
      z
        .string()
        .max(500)
        .optional(),

    installCommand:
      z
        .string()
        .max(500)
        .optional(),

    startCommand:
      z
        .string()
        .max(500)
        .optional(),

    outputDirectory:
      z
        .string()
        .max(300)
        .optional(),

    dockerfilePath:
      z
        .string()
        .max(300)
        .optional(),

    environmentVariables:
      z
        .array(
          deploymentEnvVarSchema
        )
        .default([]),

    resources:
      resourceLimitsSchema.default(
        {}
      ),

    healthCheck:
      healthCheckSchema.default(
        {}
      ),

    autoRollback:
      z.boolean().default(
        true
      ),

    rollbackVersion:
      z
        .string()
        .optional(),
  });

/* =========================================================
 * Create Deployment
 * ========================================================= */

export const createDeploymentSchema =
  z.object({
    projectId:
      cuidSchema,

    createdById:
      cuidSchema,

    environment:
      deploymentEnvironmentSchema,

    version:
      semverSchema,

    commitSha:
      commitShaSchema.optional(),

    configuration:
      deploymentConfigurationSchema,

    metadata:
      z
        .record(
          z.string(),
          z.unknown()
        )
        .optional(),
  });

/* =========================================================
 * Update Deployment
 * ========================================================= */

export const updateDeploymentSchema =
  z
    .object({
      status:
        deploymentStatusSchema.optional(),

      configuration:
        deploymentConfigurationSchema.partial().optional(),

      metadata:
        z
          .record(
            z.string(),
            z.unknown()
          )
          .optional(),

      completedAt:
        z.date().optional(),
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
 * Rollback Deployment
 * ========================================================= */

export const rollbackDeploymentSchema =
  z.object({
    deploymentId:
      cuidSchema,

    rollbackToVersion:
      semverSchema,

    reason:
      z
        .string()
        .max(1000)
        .optional(),

    force:
      z.boolean().default(
        false
      ),
  });

/* =========================================================
 * Deployment Query
 * ========================================================= */

export const deploymentQuerySchema =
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

    projectId:
      cuidSchema.optional(),

    environment:
      deploymentEnvironmentSchema.optional(),

    status:
      deploymentStatusSchema.optional(),

    provider:
      deploymentProviderSchema.optional(),

    createdById:
      cuidSchema.optional(),

    sortBy:
      z
        .enum([
          "createdAt",
          "updatedAt",
          "version",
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
 * Deployment Logs
 * ========================================================= */

export const deploymentLogSchema =
  z.object({
    timestamp:
      z.date(),

    level:
      z.enum([
        "INFO",
        "WARN",
        "ERROR",
        "DEBUG",
      ]),

    message:
      z.string(),

    metadata:
      z
        .record(
          z.string(),
          z.unknown()
        )
        .optional(),
  });

/* =========================================================
 * Deployment Metrics
 * ========================================================= */

export const deploymentMetricsSchema =
  z.object({
    deploymentId:
      cuidSchema,

    durationMs:
      z.number(),

    cpuUsage:
      z.number().nullable(),

    memoryUsage:
      z.number().nullable(),

    networkUsage:
      z.number().nullable(),

    restartCount:
      z.number().int(),

    healthStatus:
      z.enum([
        "HEALTHY",
        "UNHEALTHY",
        "DEGRADED",
      ]),
  });

/* =========================================================
 * Deployment Response
 * ========================================================= */

export const deploymentResponseSchema =
  z.object({
    id:
      cuidSchema,

    projectId:
      cuidSchema,

    createdById:
      cuidSchema,

    environment:
      deploymentEnvironmentSchema,

    version:
      z.string(),

    commitSha:
      z.string().nullable(),

    status:
      deploymentStatusSchema,

    configuration:
      deploymentConfigurationSchema,

    metadata:
      z
        .record(
          z.string(),
          z.unknown()
        )
        .nullable(),

    createdAt:
      z.date(),

    updatedAt:
      z.date(),

    completedAt:
      z.date().nullable(),
  });

/* =========================================================
 * Types
 * ========================================================= */

export type DeploymentStatus =
  z.infer<
    typeof deploymentStatusSchema
  >;

export type DeploymentEnvironment =
  z.infer<
    typeof deploymentEnvironmentSchema
  >;

export type DeploymentProvider =
  z.infer<
    typeof deploymentProviderSchema
  >;

export type DeploymentStrategy =
  z.infer<
    typeof deploymentStrategySchema
  >;

export type DeploymentEnvVar =
  z.infer<
    typeof deploymentEnvVarSchema
  >;

export type ResourceLimits =
  z.infer<
    typeof resourceLimitsSchema
  >;

export type HealthCheck =
  z.infer<
    typeof healthCheckSchema
  >;

export type DeploymentConfiguration =
  z.infer<
    typeof deploymentConfigurationSchema
  >;

export type CreateDeploymentInput =
  z.infer<
    typeof createDeploymentSchema
  >;

export type UpdateDeploymentInput =
  z.infer<
    typeof updateDeploymentSchema
  >;

export type RollbackDeploymentInput =
  z.infer<
    typeof rollbackDeploymentSchema
  >;

export type DeploymentQueryInput =
  z.infer<
    typeof deploymentQuerySchema
  >;

export type DeploymentLog =
  z.infer<
    typeof deploymentLogSchema
  >;

export type DeploymentMetrics =
  z.infer<
    typeof deploymentMetricsSchema
  >;

export type DeploymentResponse =
  z.infer<
    typeof deploymentResponseSchema
  >;

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  deploymentStatusSchema,

  deploymentEnvironmentSchema,

  deploymentProviderSchema,

  deploymentStrategySchema,

  deploymentEnvVarSchema,

  resourceLimitsSchema,

  healthCheckSchema,

  deploymentConfigurationSchema,

  createDeploymentSchema,

  updateDeploymentSchema,

  rollbackDeploymentSchema,

  deploymentQuerySchema,

  deploymentLogSchema,

  deploymentMetricsSchema,

  deploymentResponseSchema,
};