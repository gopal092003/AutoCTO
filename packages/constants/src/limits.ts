/* =========================================================
 * AutoCTO System Limits & Quotas
 * ========================================================= */

/* =========================================================
 * General Runtime Limits
 * ========================================================= */

export const GENERAL_LIMITS = {
  MAX_REQUEST_SIZE_MB: 25,

  MAX_RESPONSE_SIZE_MB: 50,

  MAX_CONCURRENT_REQUESTS: 1000,

  MAX_RETRY_ATTEMPTS: 5,

  DEFAULT_TIMEOUT_MS: 30000,

  MAX_TIMEOUT_MS: 300000,
} as const;

/* =========================================================
 * Authentication & Security
 * ========================================================= */

export const AUTH_LIMITS = {
  MAX_LOGIN_ATTEMPTS: 5,

  LOGIN_LOCKOUT_MINUTES: 15,

  PASSWORD_MIN_LENGTH: 12,

  PASSWORD_MAX_LENGTH: 128,

  JWT_EXPIRATION_SECONDS: 86400,

  REFRESH_TOKEN_EXPIRATION_SECONDS: 2592000,

  MFA_CODE_EXPIRATION_SECONDS: 300,

  API_KEY_LENGTH: 64,
} as const;

/* =========================================================
 * Organization Limits
 * ========================================================= */

export const ORGANIZATION_LIMITS = {
  MAX_ORGANIZATIONS_PER_USER: 10,

  MAX_MEMBERS_PER_ORGANIZATION: 500,

  MAX_PROJECTS_PER_ORGANIZATION: 1000,

  MAX_API_KEYS_PER_ORGANIZATION: 100,

  MAX_WEBHOOKS_PER_ORGANIZATION: 50,
} as const;

/* =========================================================
 * Project Limits
 * ========================================================= */

export const PROJECT_LIMITS = {
  MAX_PROJECT_NAME_LENGTH: 120,

  MAX_PROJECT_DESCRIPTION_LENGTH: 5000,

  MAX_PROJECT_TAGS: 25,

  MAX_ENVIRONMENTS_PER_PROJECT: 10,

  MAX_DEPLOYMENTS_PER_PROJECT: 10000,

  MAX_REPOSITORY_SIZE_MB: 5000,
} as const;

/* =========================================================
 * Workflow Limits
 * ========================================================= */

export const WORKFLOW_LIMITS = {
  MAX_WORKFLOWS_PER_PROJECT: 500,

  MAX_STEPS_PER_WORKFLOW: 1000,

  MAX_PARALLEL_STEPS: 50,

  MAX_WORKFLOW_EXECUTION_TIME_SECONDS: 86400,

  MAX_WORKFLOW_RETRIES: 10,

  MAX_CHECKPOINTS_PER_WORKFLOW: 100,

  MAX_WORKFLOW_EVENTS: 100000,
} as const;

/* =========================================================
 * Agent Limits
 * ========================================================= */

export const AGENT_LIMITS = {
  MAX_AGENTS_PER_PROJECT: 100,

  MAX_ACTIVE_AGENTS_PER_WORKFLOW: 25,

  MAX_AGENT_MEMORY_CONTEXT_TOKENS: 128000,

  MAX_AGENT_EXECUTION_TIME_SECONDS: 3600,

  MAX_AGENT_TOOL_CALLS_PER_RUN: 100,

  MAX_AGENT_RETRIES: 5,

  MAX_AGENT_CAPABILITIES: 100,
} as const;

/* =========================================================
 * AI / LLM Limits
 * ========================================================= */

export const AI_LIMITS = {
  MAX_PROMPT_TOKENS: 128000,

  MAX_COMPLETION_TOKENS: 32768,

  MAX_TOTAL_TOKENS_PER_REQUEST: 160000,

  MAX_AI_REQUESTS_PER_MINUTE: 500,

  MAX_AI_REQUESTS_PER_DAY: 100000,

  MAX_MODEL_FALLBACKS: 3,

  MAX_STREAMING_DURATION_SECONDS: 600,
} as const;

/* =========================================================
 * Cost Governance Limits
 * ========================================================= */

export const COST_LIMITS = {
  DEFAULT_DAILY_BUDGET_USD: 100,

  DEFAULT_MONTHLY_BUDGET_USD: 2000,

  MAX_MONTHLY_BUDGET_USD: 100000,

  COST_ALERT_THRESHOLD_PERCENT: 80,

  HARD_STOP_THRESHOLD_PERCENT: 100,
} as const;

/* =========================================================
 * Sandbox Runtime Limits
 * ========================================================= */

export const SANDBOX_LIMITS = {
  MAX_SANDBOX_CPU_CORES: 8,

  MAX_SANDBOX_MEMORY_MB: 16384,

  MAX_SANDBOX_DISK_MB: 20480,

  MAX_SANDBOX_RUNTIME_SECONDS: 1800,

  MAX_SANDBOX_PROCESSES: 100,

  MAX_SANDBOX_NETWORK_CONNECTIONS: 25,

  MAX_SANDBOX_FILE_DESCRIPTORS: 1024,
} as const;

/* =========================================================
 * Deployment Limits
 * ========================================================= */

export const DEPLOYMENT_LIMITS = {
  MAX_DEPLOYMENTS_PER_DAY: 500,

  MAX_BUILD_TIME_SECONDS: 3600,

  MAX_DEPLOYMENT_ARTIFACT_MB: 2048,

  MAX_ROLLBACK_HISTORY: 50,

  MAX_CUSTOM_DOMAINS_PER_PROJECT: 25,
} as const;

/* =========================================================
 * API Rate Limits
 * ========================================================= */

export const API_RATE_LIMITS = {
  PUBLIC_API_REQUESTS_PER_MINUTE: 60,

  AUTHENTICATED_REQUESTS_PER_MINUTE: 600,

  WEBHOOK_REQUESTS_PER_MINUTE: 300,

  ADMIN_API_REQUESTS_PER_MINUTE: 1000,

  WEBSOCKET_CONNECTIONS_PER_USER: 20,
} as const;

/* =========================================================
 * Queue & Worker Limits
 * ========================================================= */

export const QUEUE_LIMITS = {
  MAX_QUEUE_JOBS: 100000,

  MAX_JOB_PAYLOAD_MB: 10,

  MAX_JOB_RETRIES: 10,

  MAX_CONCURRENT_WORKERS: 200,

  JOB_RETENTION_HOURS: 72,
} as const;

/* =========================================================
 * Storage Limits
 * ========================================================= */

export const STORAGE_LIMITS = {
  MAX_FILE_UPLOAD_MB: 500,

  MAX_TOTAL_STORAGE_PER_ORG_GB: 1000,

  MAX_LOG_RETENTION_DAYS: 365,

  MAX_AUDIT_RETENTION_DAYS: 2555,

  MAX_SNAPSHOT_RETENTION: 1000,
} as const;

/* =========================================================
 * Monitoring & Observability Limits
 * ========================================================= */

export const OBSERVABILITY_LIMITS = {
  MAX_METRICS_PER_SERVICE: 10000,

  MAX_LOG_EVENTS_PER_MINUTE: 100000,

  MAX_TRACE_RETENTION_DAYS: 30,

  MAX_ALERT_RULES_PER_ORG: 500,

  MAX_DASHBOARDS_PER_ORG: 100,
} as const;

/* =========================================================
 * Security Limits
 * ========================================================= */

export const SECURITY_LIMITS = {
  MAX_SECRET_SCAN_FILES: 100000,

  MAX_SBOM_COMPONENTS: 50000,

  MAX_POLICY_RULES: 10000,

  MAX_SECURITY_FINDINGS: 100000,

  MAX_APPROVAL_WAIT_SECONDS: 86400,
} as const;

/* =========================================================
 * Realtime Limits
 * ========================================================= */

export const REALTIME_LIMITS = {
  MAX_WEBSOCKET_CONNECTIONS: 100000,

  MAX_EVENTS_PER_SECOND: 50000,

  MAX_ROOM_SUBSCRIPTIONS_PER_CLIENT: 100,

  HEARTBEAT_INTERVAL_MS: 30000,

  CONNECTION_TIMEOUT_MS: 60000,
} as const;

/* =========================================================
 * Kubernetes & Infrastructure Limits
 * ========================================================= */

export const INFRASTRUCTURE_LIMITS = {
  MAX_K8S_PODS_PER_NAMESPACE: 1000,

  MAX_K8S_SERVICES_PER_NAMESPACE: 500,

  MAX_INGRESS_RULES: 1000,

  MAX_TERRAFORM_STATE_SIZE_MB: 50,

  MAX_CLUSTER_NODES: 500,
} as const;

/* =========================================================
 * Git Repository Limits
 * ========================================================= */

export const REPOSITORY_LIMITS = {
  MAX_REPOSITORY_BRANCHES: 1000,

  MAX_COMMITS_PER_DAY: 10000,

  MAX_PULL_REQUESTS: 5000,

  MAX_FILE_SIZE_MB: 100,

  MAX_MONOREPO_SIZE_GB: 20,
} as const;

/* =========================================================
 * Documentation Limits
 * ========================================================= */

export const DOCUMENTATION_LIMITS = {
  MAX_README_LENGTH: 50000,

  MAX_API_DOC_PAGES: 5000,

  MAX_ADR_DOCUMENTS: 1000,

  MAX_MARKDOWN_RENDER_SIZE_MB: 20,
} as const;

/* =========================================================
 * Evaluation & Benchmark Limits
 * ========================================================= */

export const EVALUATION_LIMITS = {
  MAX_EVALUATION_RUNS_PER_DAY: 1000,

  MAX_BENCHMARK_DURATION_SECONDS: 7200,

  MAX_TEST_CASES_PER_EVALUATION: 10000,
} as const;

/* =========================================================
 * Combined Export
 * ========================================================= */

export const LIMITS = {
  ...GENERAL_LIMITS,

  ...AUTH_LIMITS,

  ...ORGANIZATION_LIMITS,

  ...PROJECT_LIMITS,

  ...WORKFLOW_LIMITS,

  ...AGENT_LIMITS,

  ...AI_LIMITS,

  ...COST_LIMITS,

  ...SANDBOX_LIMITS,

  ...DEPLOYMENT_LIMITS,

  ...API_RATE_LIMITS,

  ...QUEUE_LIMITS,

  ...STORAGE_LIMITS,

  ...OBSERVABILITY_LIMITS,

  ...SECURITY_LIMITS,

  ...REALTIME_LIMITS,

  ...INFRASTRUCTURE_LIMITS,

  ...REPOSITORY_LIMITS,

  ...DOCUMENTATION_LIMITS,

  ...EVALUATION_LIMITS,
} as const;

/* =========================================================
 * Helper Utilities
 * ========================================================= */

export const bytesToMb = (
  bytes: number
): number => {
  return bytes / (1024 * 1024);
};

export const mbToBytes = (
  mb: number
): number => {
  return mb * 1024 * 1024;
};

export const isBudgetExceeded = (
  current: number,
  limit: number
): boolean => {
  return current >= limit;
};

export const calculateUsagePercentage = (
  current: number,
  limit: number
): number => {
  if (limit === 0) {
    return 0;
  }

  return Math.min(
    (current / limit) * 100,
    100
  );
};