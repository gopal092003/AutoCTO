/* =========================================================
 * AutoCTO Project Schemas
 * ========================================================= */

import {
  z,
} from "zod";

/* =========================================================
 * Enums
 * ========================================================= */

export const projectStatusSchema =
  z.enum([
    "ACTIVE",
    "ARCHIVED",
    "DELETED",
  ]);

export const deploymentEnvironmentSchema =
  z.enum([
    "development",
    "staging",
    "production",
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

const slugSchema =
  z
    .string()
    .min(
      3,
      "Slug must be at least 3 characters"
    )
    .max(
      50,
      "Slug must not exceed 50 characters"
    )
    .regex(
      /^[a-z0-9-]+$/,
      "Slug must contain only lowercase letters, numbers, and hyphens"
    );

const repositoryUrlSchema =
  z
    .string()
    .url(
      "Invalid repository URL"
    )
    .refine(
      (url) =>
        url.includes(
          "github.com"
        ) ||
        url.includes(
          "gitlab.com"
        ) ||
        url.includes(
          "bitbucket.org"
        ),
      {
        message:
          "Only GitHub, GitLab, and Bitbucket repositories are supported",
      }
    );

/* =========================================================
 * Project Metadata
 * ========================================================= */

export const projectMetadataSchema =
  z.object({
    framework:
      z.string().optional(),

    language:
      z.string().optional(),

    runtime:
      z.string().optional(),

    tags:
      z
        .array(
          z.string()
        )
        .default([]),

    repositoryProvider:
      z
        .enum([
          "github",
          "gitlab",
          "bitbucket",
        ])
        .optional(),

    ciProvider:
      z
        .enum([
          "github-actions",
          "gitlab-ci",
          "jenkins",
          "circleci",
          "other",
        ])
        .optional(),

    deploymentProvider:
      z
        .enum([
          "vercel",
          "aws",
          "gcp",
          "azure",
          "docker",
          "kubernetes",
          "other",
        ])
        .optional(),

    autoDeploy:
      z.boolean().default(
        false
      ),

    observabilityEnabled:
      z.boolean().default(
        true
      ),
  });

/* =========================================================
 * Create Project
 * ========================================================= */

export const createProjectSchema =
  z.object({
    name:
      z
        .string()
        .min(
          2,
          "Project name must be at least 2 characters"
        )
        .max(
          100,
          "Project name must not exceed 100 characters"
        ),

    slug: slugSchema,

    description:
      z
        .string()
        .max(
          2000,
          "Description must not exceed 2000 characters"
        )
        .optional(),

    repositoryUrl:
      repositoryUrlSchema.optional(),

    branch:
      z
        .string()
        .min(
          1
        )
        .max(
          100
        )
        .default(
          "main"
        ),

    organizationId:
      cuidSchema,

    ownerId:
      cuidSchema,

    metadata:
      projectMetadataSchema.optional(),
  });

/* =========================================================
 * Update Project
 * ========================================================= */

export const updateProjectSchema =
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

      repositoryUrl:
        repositoryUrlSchema.optional(),

      branch:
        z
          .string()
          .min(1)
          .max(100)
          .optional(),

      status:
        projectStatusSchema.optional(),

      metadata:
        projectMetadataSchema.partial().optional(),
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
 * Project Query
 * ========================================================= */

export const projectQuerySchema =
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
      projectStatusSchema.optional(),

    ownerId:
      cuidSchema.optional(),

    organizationId:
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
 * Project Params
 * ========================================================= */

export const projectIdParamsSchema =
  z.object({
    projectId:
      cuidSchema,
  });

/* =========================================================
 * Repository Sync
 * ========================================================= */

export const repositorySyncSchema =
  z.object({
    projectId:
      cuidSchema,

    repositoryUrl:
      repositoryUrlSchema,

    branch:
      z
        .string()
        .min(1)
        .max(100)
        .default(
          "main"
        ),

    accessToken:
      z
        .string()
        .min(10)
        .optional(),

    webhookSecret:
      z
        .string()
        .min(8)
        .optional(),
  });

/* =========================================================
 * Deployment Config
 * ========================================================= */

export const deploymentConfigSchema =
  z.object({
    environment:
      deploymentEnvironmentSchema,

    buildCommand:
      z
        .string()
        .min(1)
        .max(500),

    outputDirectory:
      z
        .string()
        .min(1)
        .max(300),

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

    environmentVariables:
      z
        .record(
          z.string(),
          z.string()
        )
        .default({}),

    healthCheckUrl:
      z
        .string()
        .url()
        .optional(),

    replicas:
      z
        .number()
        .int()
        .min(1)
        .max(100)
        .default(1),

    autoRollback:
      z.boolean().default(
        true
      ),
  });

/* =========================================================
 * Project Response
 * ========================================================= */

export const projectResponseSchema =
  z.object({
    id: cuidSchema,

    name: z.string(),

    slug: z.string(),

    description:
      z.string().nullable(),

    repositoryUrl:
      z.string().nullable(),

    branch:
      z.string().nullable(),

    status:
      projectStatusSchema,

    metadata:
      projectMetadataSchema.nullable(),

    organizationId:
      cuidSchema,

    ownerId:
      cuidSchema,

    createdAt:
      z.date(),

    updatedAt:
      z.date(),
  });

/* =========================================================
 * Project Metrics
 * ========================================================= */

export const projectMetricsSchema =
  z.object({
    projectId:
      cuidSchema,

    deployments:
      z.number().int(),

    successfulDeployments:
      z.number().int(),

    failedDeployments:
      z.number().int(),

    workflows:
      z.number().int(),

    agents:
      z.number().int(),

    averageDeploymentTimeMs:
      z.number(),

    lastDeploymentAt:
      z.date().nullable(),
  });

/* =========================================================
 * Types
 * ========================================================= */

export type ProjectStatus =
  z.infer<
    typeof projectStatusSchema
  >;

export type DeploymentEnvironment =
  z.infer<
    typeof deploymentEnvironmentSchema
  >;

export type ProjectMetadata =
  z.infer<
    typeof projectMetadataSchema
  >;

export type CreateProjectInput =
  z.infer<
    typeof createProjectSchema
  >;

export type UpdateProjectInput =
  z.infer<
    typeof updateProjectSchema
  >;

export type ProjectQueryInput =
  z.infer<
    typeof projectQuerySchema
  >;

export type ProjectIdParams =
  z.infer<
    typeof projectIdParamsSchema
  >;

export type RepositorySyncInput =
  z.infer<
    typeof repositorySyncSchema
  >;

export type DeploymentConfigInput =
  z.infer<
    typeof deploymentConfigSchema
  >;

export type ProjectResponse =
  z.infer<
    typeof projectResponseSchema
  >;

export type ProjectMetrics =
  z.infer<
    typeof projectMetricsSchema
  >;

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  projectStatusSchema,

  deploymentEnvironmentSchema,

  projectMetadataSchema,

  createProjectSchema,

  updateProjectSchema,

  projectQuerySchema,

  projectIdParamsSchema,

  repositorySyncSchema,

  deploymentConfigSchema,

  projectResponseSchema,

  projectMetricsSchema,
};