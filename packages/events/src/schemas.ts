/* =========================================================
 * AutoCTO Event Schemas
 * ========================================================= */

import {
  z,
} from "zod";

/* =========================================================
 * Event Types
 * ========================================================= */

export const eventTypeSchema =
  z.enum([
    /**
     * Auth
     */
    "auth.login",

    "auth.logout",

    "auth.registered",

    "auth.password_reset",

    /**
     * Projects
     */
    "project.created",

    "project.updated",

    "project.deleted",

    /**
     * Workflows
     */
    "workflow.created",

    "workflow.updated",

    "workflow.executed",

    "workflow.failed",

    /**
     * Agents
     */
    "agent.created",

    "agent.updated",

    "agent.executed",

    "agent.failed",

    /**
     * Deployments
     */
    "deployment.started",

    "deployment.completed",

    "deployment.failed",

    "deployment.rollback",

    /**
     * Notifications
     */
    "notification.sent",

    "notification.failed",

    /**
     * System
     */
    "system.error",

    "system.warning",

    "system.healthcheck",
  ]);

/* =========================================================
 * Event Source
 * ========================================================= */

export const eventSourceSchema =
  z.enum([
    "api",

    "worker",

    "scheduler",

    "webhook",

    "system",

    "cli",

    "internal",
  ]);

/* =========================================================
 * Event Priority
 * ========================================================= */

export const eventPrioritySchema =
  z.enum([
    "LOW",

    "NORMAL",

    "HIGH",

    "CRITICAL",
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

const uuidSchema =
  z.string().uuid();

/* =========================================================
 * Event Metadata
 * ========================================================= */

export const eventMetadataSchema =
  z.object({
    requestId:
      uuidSchema.optional(),

    correlationId:
      z
        .string()
        .max(200)
        .optional(),

    userAgent:
      z
        .string()
        .max(1000)
        .optional(),

    ipAddress:
      z
        .string()
        .max(100)
        .optional(),

    tags:
      z
        .array(
          z.string()
        )
        .default([]),

    retries:
      z
        .number()
        .int()
        .min(0)
        .default(0),
  });

/* =========================================================
 * Base Event
 * ========================================================= */

export const baseEventSchema =
  z.object({
    id:
      uuidSchema.default(
        crypto.randomUUID
      ),

    type:
      eventTypeSchema,

    source:
      eventSourceSchema.default(
        "internal"
      ),

    priority:
      eventPrioritySchema.default(
        "NORMAL"
      ),

    timestamp:
      z
        .date()
        .default(
          () => new Date()
        ),

    organizationId:
      cuidSchema.optional(),

    userId:
      cuidSchema.optional(),

    metadata:
      eventMetadataSchema.default(
        {}
      ),
  });

/* =========================================================
 * Auth Events
 * ========================================================= */

export const authEventPayloadSchema =
  z.object({
    email:
      z
        .string()
        .email(),

    provider:
      z
        .string()
        .optional(),

    success:
      z.boolean(),

    reason:
      z
        .string()
        .optional(),
  });

/* =========================================================
 * Project Events
 * ========================================================= */

export const projectEventPayloadSchema =
  z.object({
    projectId:
      cuidSchema,

    name:
      z.string(),

    slug:
      z.string(),

    repositoryUrl:
      z
        .string()
        .url()
        .optional(),
  });

/* =========================================================
 * Workflow Events
 * ========================================================= */

export const workflowEventPayloadSchema =
  z.object({
    workflowId:
      cuidSchema,

    executionId:
      cuidSchema.optional(),

    status:
      z.string(),

    durationMs:
      z.number().optional(),

    error:
      z
        .string()
        .optional(),
  });

/* =========================================================
 * Agent Events
 * ========================================================= */

export const agentEventPayloadSchema =
  z.object({
    agentId:
      cuidSchema,

    provider:
      z.string(),

    model:
      z.string(),

    tokensUsed:
      z
        .number()
        .optional(),

    latencyMs:
      z
        .number()
        .optional(),

    success:
      z.boolean(),
  });

/* =========================================================
 * Deployment Events
 * ========================================================= */

export const deploymentEventPayloadSchema =
  z.object({
    deploymentId:
      cuidSchema,

    projectId:
      cuidSchema,

    environment:
      z.string(),

    version:
      z.string(),

    status:
      z.string(),

    durationMs:
      z
        .number()
        .optional(),
  });

/* =========================================================
 * Notification Events
 * ========================================================= */

export const notificationEventPayloadSchema =
  z.object({
    channel:
      z.enum([
        "EMAIL",
        "SLACK",
        "DISCORD",
        "WEBHOOK",
      ]),

    recipient:
      z.string(),

    success:
      z.boolean(),

    error:
      z
        .string()
        .optional(),
  });

/* =========================================================
 * System Events
 * ========================================================= */

export const systemEventPayloadSchema =
  z.object({
    service:
      z.string(),

    level:
      z.enum([
        "INFO",
        "WARN",
        "ERROR",
        "FATAL",
      ]),

    message:
      z.string(),

    stack:
      z
        .string()
        .optional(),
  });

/* =========================================================
 * Generic Event
 * ========================================================= */

export const genericEventSchema =
  baseEventSchema.extend({
    payload:
      z.record(
        z.string(),
        z.unknown()
      ),
  });

/* =========================================================
 * Typed Events
 * ========================================================= */

export const authEventSchema =
  baseEventSchema.extend({
    type:
      z.enum([
        "auth.login",
        "auth.logout",
        "auth.registered",
        "auth.password_reset",
      ]),

    payload:
      authEventPayloadSchema,
  });

export const projectEventSchema =
  baseEventSchema.extend({
    type:
      z.enum([
        "project.created",
        "project.updated",
        "project.deleted",
      ]),

    payload:
      projectEventPayloadSchema,
  });

export const workflowEventSchema =
  baseEventSchema.extend({
    type:
      z.enum([
        "workflow.created",
        "workflow.updated",
        "workflow.executed",
        "workflow.failed",
      ]),

    payload:
      workflowEventPayloadSchema,
  });

export const agentEventSchema =
  baseEventSchema.extend({
    type:
      z.enum([
        "agent.created",
        "agent.updated",
        "agent.executed",
        "agent.failed",
      ]),

    payload:
      agentEventPayloadSchema,
  });

export const deploymentEventSchema =
  baseEventSchema.extend({
    type:
      z.enum([
        "deployment.started",
        "deployment.completed",
        "deployment.failed",
        "deployment.rollback",
      ]),

    payload:
      deploymentEventPayloadSchema,
  });

export const notificationEventSchema =
  baseEventSchema.extend({
    type:
      z.enum([
        "notification.sent",
        "notification.failed",
      ]),

    payload:
      notificationEventPayloadSchema,
  });

export const systemEventSchema =
  baseEventSchema.extend({
    type:
      z.enum([
        "system.error",
        "system.warning",
        "system.healthcheck",
      ]),

    payload:
      systemEventPayloadSchema,
  });

/* =========================================================
 * Event Bus Message
 * ========================================================= */

export const eventBusMessageSchema =
  z.object({
    topic:
      z
        .string()
        .min(1)
        .max(200),

    partition:
      z
        .number()
        .int()
        .min(0)
        .optional(),

    key:
      z
        .string()
        .max(200)
        .optional(),

    event:
      genericEventSchema,
  });

/* =========================================================
 * Event Subscription
 * ========================================================= */

export const eventSubscriptionSchema =
  z.object({
    id:
      uuidSchema,

    topic:
      z.string(),

    consumerGroup:
      z
        .string()
        .max(200),

    enabled:
      z.boolean().default(
        true
      ),

    retryAttempts:
      z
        .number()
        .int()
        .min(0)
        .default(3),

    deadLetterQueue:
      z.boolean().default(
        true
      ),
  });

/* =========================================================
 * Event Metrics
 * ========================================================= */

export const eventMetricsSchema =
  z.object({
    topic:
      z.string(),

    published:
      z.number().int(),

    consumed:
      z.number().int(),

    failed:
      z.number().int(),

    averageLatencyMs:
      z.number(),

    throughputPerMinute:
      z.number(),
  });

/* =========================================================
 * Types
 * ========================================================= */

export type EventType =
  z.infer<
    typeof eventTypeSchema
  >;

export type EventSource =
  z.infer<
    typeof eventSourceSchema
  >;

export type EventPriority =
  z.infer<
    typeof eventPrioritySchema
  >;

export type EventMetadata =
  z.infer<
    typeof eventMetadataSchema
  >;

export type BaseEvent =
  z.infer<
    typeof baseEventSchema
  >;

export type GenericEvent =
  z.infer<
    typeof genericEventSchema
  >;

export type AuthEvent =
  z.infer<
    typeof authEventSchema
  >;

export type ProjectEvent =
  z.infer<
    typeof projectEventSchema
  >;

export type WorkflowEvent =
  z.infer<
    typeof workflowEventSchema
  >;

export type AgentEvent =
  z.infer<
    typeof agentEventSchema
  >;

export type DeploymentEvent =
  z.infer<
    typeof deploymentEventSchema
  >;

export type NotificationEvent =
  z.infer<
    typeof notificationEventSchema
  >;

export type SystemEvent =
  z.infer<
    typeof systemEventSchema
  >;

export type EventBusMessage =
  z.infer<
    typeof eventBusMessageSchema
  >;

export type EventSubscription =
  z.infer<
    typeof eventSubscriptionSchema
  >;

export type EventMetrics =
  z.infer<
    typeof eventMetricsSchema
  >;

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  eventTypeSchema,

  eventSourceSchema,

  eventPrioritySchema,

  eventMetadataSchema,

  baseEventSchema,

  genericEventSchema,

  authEventSchema,

  projectEventSchema,

  workflowEventSchema,

  agentEventSchema,

  deploymentEventSchema,

  notificationEventSchema,

  systemEventSchema,

  eventBusMessageSchema,

  eventSubscriptionSchema,

  eventMetricsSchema,
};