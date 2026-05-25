/* =========================================================
 * AutoCTO Queue Types
 * ========================================================= */

/* =========================================================
 * Queue Priorities
 * ========================================================= */

export enum QueuePriority {
  LOW = 1,

  NORMAL = 5,

  HIGH = 10,

  CRITICAL = 20,
}

/* =========================================================
 * Queue Status
 * ========================================================= */

export enum QueueJobStatus {
  WAITING = "WAITING",

  ACTIVE = "ACTIVE",

  COMPLETED = "COMPLETED",

  FAILED = "FAILED",

  DELAYED = "DELAYED",

  PAUSED = "PAUSED",

  STALLED = "STALLED",
}

/* =========================================================
 * Base Queue Job
 * ========================================================= */

export interface BaseQueueJob {
  id?: string;

  organizationId?: string;

  userId?: string;

  correlationId?: string;

  createdAt?: string;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Workflow Queue Jobs
 * ========================================================= */

export interface WorkflowExecutionJob
  extends BaseQueueJob {
  workflowId: string;

  projectId: string;

  executionId?: string;

  input?: Record<
    string,
    unknown
  >;
}

export interface WorkflowRetryJob
  extends BaseQueueJob {
  workflowId: string;

  executionId: string;

  retryCount: number;

  reason?: string;
}

/* =========================================================
 * Agent Queue Jobs
 * ========================================================= */

export interface AgentExecutionJob
  extends BaseQueueJob {
  agentId: string;

  workflowId?: string;

  prompt: string;

  context?: Record<
    string,
    unknown
  >;

  model?: string;

  provider?: string;
}

export interface AgentBatchExecutionJob
  extends BaseQueueJob {
  jobs: AgentExecutionJob[];

  batchId: string;
}

/* =========================================================
 * Deployment Queue Jobs
 * ========================================================= */

export interface DeploymentJob
  extends BaseQueueJob {
  deploymentId: string;

  projectId: string;

  environment: string;

  version: string;

  commitSha?: string;
}

export interface RollbackJob
  extends BaseQueueJob {
  deploymentId: string;

  rollbackToVersion: string;

  reason?: string;
}

/* =========================================================
 * Notification Queue Jobs
 * ========================================================= */

export interface NotificationJob
  extends BaseQueueJob {
  type:
    | "EMAIL"
    | "SLACK"
    | "DISCORD"
    | "WEBHOOK";

  recipient: string;

  subject?: string;

  message: string;

  template?: string;

  variables?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Audit Queue Jobs
 * ========================================================= */

export interface AuditLogJob
  extends BaseQueueJob {
  action: string;

  resource: string;

  resourceId?: string;

  payload?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Telemetry Queue Jobs
 * ========================================================= */

export interface TelemetryJob
  extends BaseQueueJob {
  metric: string;

  value: number;

  tags?: Record<
    string,
    string
  >;

  timestamp?: string;
}

/* =========================================================
 * Cache Queue Jobs
 * ========================================================= */

export interface CacheWarmupJob
  extends BaseQueueJob {
  cacheKey: string;

  ttlSeconds?: number;

  source: string;
}

export interface CacheInvalidationJob
  extends BaseQueueJob {
  keys?: string[];

  patterns?: string[];

  tags?: string[];
}

/* =========================================================
 * Security Queue Jobs
 * ========================================================= */

export interface SecurityScanJob
  extends BaseQueueJob {
  projectId?: string;

  repositoryUrl?: string;

  branch?: string;

  scanType:
    | "SECRET_SCAN"
    | "DEPENDENCY_SCAN"
    | "STATIC_ANALYSIS";
}

export interface RateLimitResetJob
  extends BaseQueueJob {
  identifier: string;

  resetAt: string;
}

/* =========================================================
 * Scheduled Queue Jobs
 * ========================================================= */

export interface ScheduledJob
  extends BaseQueueJob {
  cron: string;

  timezone?: string;

  enabled?: boolean;

  jobType: string;

  payload?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Queue Metrics
 * ========================================================= */

export interface QueueMetrics {
  queue: string;

  waiting: number;

  active: number;

  completed: number;

  failed: number;

  delayed: number;

  paused: number;

  throughputPerMinute?: number;

  averageProcessingMs?: number;
}

/* =========================================================
 * Queue Worker Config
 * ========================================================= */

export interface QueueWorkerConfig {
  concurrency?: number;

  retries?: number;

  retryDelayMs?: number;

  removeOnComplete?: boolean | number;

  removeOnFail?: boolean | number;

  timeoutMs?: number;
}

/* =========================================================
 * Queue Event
 * ========================================================= */

export interface QueueEvent<
  T = unknown,
> {
  event:
    | "JOB_CREATED"
    | "JOB_STARTED"
    | "JOB_COMPLETED"
    | "JOB_FAILED"
    | "JOB_RETRIED"
    | "JOB_CANCELLED";

  queue: string;

  jobId: string;

  timestamp: string;

  payload?: T;

  error?: string;
}

/* =========================================================
 * Queue Retry Policy
 * ========================================================= */

export interface RetryPolicy {
  attempts: number;

  delayMs: number;

  backoff?:
    | "fixed"
    | "exponential";

  maxDelayMs?: number;
}

/* =========================================================
 * Queue Rate Limit
 * ========================================================= */

export interface QueueRateLimit {
  max: number;

  durationMs: number;
}

/* =========================================================
 * Queue Health
 * ========================================================= */

export interface QueueHealthStatus {
  healthy: boolean;

  latencyMs: number;

  connectedWorkers: number;

  activeQueues: number;
}

/* =========================================================
 * Queue Names
 * ========================================================= */

export const QUEUE_NAMES = {
  WORKFLOW_EXECUTION:
    "workflow.execution",

  WORKFLOW_RETRY:
    "workflow.retry",

  AGENT_EXECUTION:
    "agent.execution",

  AGENT_BATCH:
    "agent.batch",

  DEPLOYMENT:
    "deployment",

  ROLLBACK:
    "deployment.rollback",

  NOTIFICATIONS:
    "notifications",

  AUDIT_LOGS:
    "audit.logs",

  TELEMETRY:
    "telemetry",

  CACHE_WARMUP:
    "cache.warmup",

  CACHE_INVALIDATION:
    "cache.invalidation",

  SECURITY_SCAN:
    "security.scan",

  RATE_LIMIT_RESET:
    "rate-limit.reset",

  SCHEDULED_TASKS:
    "scheduled.tasks",
} as const;

/* =========================================================
 * Queue Topics
 * ========================================================= */

export const QUEUE_TOPICS = {
  AUTH:
    "auth.events",

  PROJECTS:
    "project.events",

  WORKFLOWS:
    "workflow.events",

  AGENTS:
    "agent.events",

  DEPLOYMENTS:
    "deployment.events",

  NOTIFICATIONS:
    "notification.events",

  AUDIT:
    "audit.events",

  TELEMETRY:
    "telemetry.events",
} as const;

/* =========================================================
 * Queue Utilities
 * ========================================================= */

export const isRetryableError =
  (
    error: unknown
  ): boolean => {
    if (
      !(error instanceof Error)
    ) {
      return false;
    }

    const retryableMessages =
      [
        "timeout",
        "rate limit",
        "network",
        "connection",
        "temporarily unavailable",
      ];

    return retryableMessages.some(
      (message) =>
        error.message
          .toLowerCase()
          .includes(message)
    );
  };

export const createCorrelationId =
  (): string => {
    return crypto.randomUUID();
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  QUEUE_NAMES,

  QUEUE_TOPICS,

  QueuePriority,

  QueueJobStatus,

  isRetryableError,

  createCorrelationId,
};