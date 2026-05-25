/* =========================================================
 * AutoCTO Status Constants
 * ========================================================= */

/* =========================================================
 * Generic Statuses
 * ========================================================= */

export const GENERAL_STATUSES = {
  ACTIVE: "ACTIVE",
  INACTIVE: "INACTIVE",
  ENABLED: "ENABLED",
  DISABLED: "DISABLED",
  PENDING: "PENDING",
  PROCESSING: "PROCESSING",
  COMPLETED: "COMPLETED",
  FAILED: "FAILED",
  CANCELLED: "CANCELLED",
  ARCHIVED: "ARCHIVED",
} as const;

export type GeneralStatus =
  (typeof GENERAL_STATUSES)[keyof typeof GENERAL_STATUSES];

/* =========================================================
 * Project Statuses
 * ========================================================= */

export const PROJECT_STATUSES = {
  DRAFT: "DRAFT",

  PLANNING: "PLANNING",

  ARCHITECTING: "ARCHITECTING",

  DEVELOPING: "DEVELOPING",

  TESTING: "TESTING",

  SECURITY_REVIEW: "SECURITY_REVIEW",

  DEPLOYING: "DEPLOYING",

  RUNNING: "RUNNING",

  PAUSED: "PAUSED",

  FAILED: "FAILED",

  ARCHIVED: "ARCHIVED",
} as const;

export type ProjectStatus =
  (typeof PROJECT_STATUSES)[keyof typeof PROJECT_STATUSES];

/* =========================================================
 * Workflow Statuses
 * ========================================================= */

export const WORKFLOW_STATUSES = {
  DRAFT: "DRAFT",

  QUEUED: "QUEUED",

  RUNNING: "RUNNING",

  WAITING: "WAITING",

  PAUSED: "PAUSED",

  COMPLETED: "COMPLETED",

  FAILED: "FAILED",

  CANCELLED: "CANCELLED",

  ROLLED_BACK: "ROLLED_BACK",
} as const;

export type WorkflowStatus =
  (typeof WORKFLOW_STATUSES)[keyof typeof WORKFLOW_STATUSES];

/* =========================================================
 * Workflow Step Statuses
 * ========================================================= */

export const WORKFLOW_STEP_STATUSES = {
  PENDING: "PENDING",

  RUNNING: "RUNNING",

  WAITING: "WAITING",

  COMPLETED: "COMPLETED",

  FAILED: "FAILED",

  SKIPPED: "SKIPPED",

  CANCELLED: "CANCELLED",
} as const;

export type WorkflowStepStatus =
  (typeof WORKFLOW_STEP_STATUSES)[keyof typeof WORKFLOW_STEP_STATUSES];

/* =========================================================
 * Agent Statuses
 * ========================================================= */

export const AGENT_STATUSES = {
  IDLE: "IDLE",

  INITIALIZING: "INITIALIZING",

  PLANNING: "PLANNING",

  RUNNING: "RUNNING",

  WAITING: "WAITING",

  BLOCKED: "BLOCKED",

  RETRYING: "RETRYING",

  COMPLETED: "COMPLETED",

  FAILED: "FAILED",

  TERMINATED: "TERMINATED",
} as const;

export type AgentStatus =
  (typeof AGENT_STATUSES)[keyof typeof AGENT_STATUSES];

/* =========================================================
 * Agent Health Statuses
 * ========================================================= */

export const AGENT_HEALTH_STATUSES = {
  HEALTHY: "HEALTHY",

  DEGRADED: "DEGRADED",

  UNHEALTHY: "UNHEALTHY",
} as const;

export type AgentHealthStatus =
  (typeof AGENT_HEALTH_STATUSES)[keyof typeof AGENT_HEALTH_STATUSES];

/* =========================================================
 * Deployment Statuses
 * ========================================================= */

export const DEPLOYMENT_STATUSES = {
  PENDING: "PENDING",

  BUILDING: "BUILDING",

  DEPLOYING: "DEPLOYING",

  HEALTH_CHECKING: "HEALTH_CHECKING",

  SUCCESS: "SUCCESS",

  FAILED: "FAILED",

  ROLLED_BACK: "ROLLED_BACK",

  CANCELLED: "CANCELLED",
} as const;

export type DeploymentStatus =
  (typeof DEPLOYMENT_STATUSES)[keyof typeof DEPLOYMENT_STATUSES];

/* =========================================================
 * Sandbox Statuses
 * ========================================================= */

export const SANDBOX_STATUSES = {
  INITIALIZING: "INITIALIZING",

  READY: "READY",

  RUNNING: "RUNNING",

  PAUSED: "PAUSED",

  TERMINATED: "TERMINATED",

  FAILED: "FAILED",

  TIMEOUT: "TIMEOUT",

  ISOLATED: "ISOLATED",
} as const;

export type SandboxStatus =
  (typeof SANDBOX_STATUSES)[keyof typeof SANDBOX_STATUSES];

/* =========================================================
 * Policy Evaluation Statuses
 * ========================================================= */

export const POLICY_STATUSES = {
  ALLOWED: "ALLOWED",

  DENIED: "DENIED",

  REQUIRES_APPROVAL: "REQUIRES_APPROVAL",

  FLAGGED: "FLAGGED",
} as const;

export type PolicyStatus =
  (typeof POLICY_STATUSES)[keyof typeof POLICY_STATUSES];

/* =========================================================
 * Audit Log Statuses
 * ========================================================= */

export const AUDIT_STATUSES = {
  SUCCESS: "SUCCESS",

  FAILED: "FAILED",

  WARNING: "WARNING",

  INFO: "INFO",
} as const;

export type AuditStatus =
  (typeof AUDIT_STATUSES)[keyof typeof AUDIT_STATUSES];

/* =========================================================
 * API Statuses
 * ========================================================= */

export const API_STATUSES = {
  SUCCESS: "SUCCESS",

  ERROR: "ERROR",

  FAIL: "FAIL",
} as const;

export type ApiStatus =
  (typeof API_STATUSES)[keyof typeof API_STATUSES];

/* =========================================================
 * Queue Job Statuses
 * ========================================================= */

export const JOB_STATUSES = {
  QUEUED: "QUEUED",

  ACTIVE: "ACTIVE",

  RETRYING: "RETRYING",

  COMPLETED: "COMPLETED",

  FAILED: "FAILED",

  STALLED: "STALLED",

  DELAYED: "DELAYED",
} as const;

export type JobStatus =
  (typeof JOB_STATUSES)[keyof typeof JOB_STATUSES];

/* =========================================================
 * Environment Statuses
 * ========================================================= */

export const ENVIRONMENT_STATUSES = {
  DEVELOPMENT: "DEVELOPMENT",

  STAGING: "STAGING",

  PRODUCTION: "PRODUCTION",
} as const;

export type EnvironmentStatus =
  (typeof ENVIRONMENT_STATUSES)[keyof typeof ENVIRONMENT_STATUSES];

/* =========================================================
 * Severity Levels
 * ========================================================= */

export const SEVERITY_LEVELS = {
  LOW: "LOW",

  MEDIUM: "MEDIUM",

  HIGH: "HIGH",

  CRITICAL: "CRITICAL",
} as const;

export type SeverityLevel =
  (typeof SEVERITY_LEVELS)[keyof typeof SEVERITY_LEVELS];

/* =========================================================
 * Priority Levels
 * ========================================================= */

export const PRIORITY_LEVELS = {
  LOW: "LOW",

  MEDIUM: "MEDIUM",

  HIGH: "HIGH",

  CRITICAL: "CRITICAL",
} as const;

export type PriorityLevel =
  (typeof PRIORITY_LEVELS)[keyof typeof PRIORITY_LEVELS];

/* =========================================================
 * Runtime States
 * ========================================================= */

export const RUNTIME_STATES = {
  STARTING: "STARTING",

  READY: "READY",

  BUSY: "BUSY",

  SCALING: "SCALING",

  DEGRADED: "DEGRADED",

  SHUTTING_DOWN: "SHUTTING_DOWN",

  OFFLINE: "OFFLINE",
} as const;

export type RuntimeState =
  (typeof RUNTIME_STATES)[keyof typeof RUNTIME_STATES];

/* =========================================================
 * Monitoring Statuses
 * ========================================================= */

export const MONITORING_STATUSES = {
  OPERATIONAL: "OPERATIONAL",

  PARTIAL_OUTAGE: "PARTIAL_OUTAGE",

  MAJOR_OUTAGE: "MAJOR_OUTAGE",

  MAINTENANCE: "MAINTENANCE",
} as const;

export type MonitoringStatus =
  (typeof MONITORING_STATUSES)[keyof typeof MONITORING_STATUSES];

/* =========================================================
 * Combined Export
 * ========================================================= */

export const STATUSES = {
  ...GENERAL_STATUSES,

  ...PROJECT_STATUSES,

  ...WORKFLOW_STATUSES,

  ...WORKFLOW_STEP_STATUSES,

  ...AGENT_STATUSES,

  ...AGENT_HEALTH_STATUSES,

  ...DEPLOYMENT_STATUSES,

  ...SANDBOX_STATUSES,

  ...POLICY_STATUSES,

  ...AUDIT_STATUSES,

  ...API_STATUSES,

  ...JOB_STATUSES,

  ...ENVIRONMENT_STATUSES,

  ...SEVERITY_LEVELS,

  ...PRIORITY_LEVELS,

  ...RUNTIME_STATES,

  ...MONITORING_STATUSES,
} as const;

/* =========================================================
 * Helper Utilities
 * ========================================================= */

export const isTerminalStatus = (
  status: string
): boolean => {
  return [
    "COMPLETED",
    "FAILED",
    "CANCELLED",
    "ROLLED_BACK",
    "TERMINATED",
    "ARCHIVED",
  ].includes(status);
};

export const isRunningStatus = (
  status: string
): boolean => {
  return [
    "RUNNING",
    "PROCESSING",
    "DEPLOYING",
    "BUILDING",
    "ACTIVE",
  ].includes(status);
};

export const isFailureStatus = (
  status: string
): boolean => {
  return [
    "FAILED",
    "UNHEALTHY",
    "DENIED",
    "TIMEOUT",
  ].includes(status);
};