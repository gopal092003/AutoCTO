/* =========================================================
 * AutoCTO SDK Types
 * ========================================================= */

/* =========================================================
 * Primitive Types
 * ========================================================= */

export type JsonPrimitive =
  | string
  | number
  | boolean
  | null;

export type JsonValue =
  | JsonPrimitive
  | JsonObject
  | JsonArray;

export interface JsonObject {
  [key: string]:
    | JsonValue
    | undefined;
}

export interface JsonArray
  extends Array<JsonValue> {}

/* =========================================================
 * SDK Config
 * ========================================================= */

export interface AutoCTOSdkConfig {
  apiKey: string;

  baseUrl?: string;

  timeoutMs?: number;

  retries?: number;

  headers?: Record<
    string,
    string
  >;

  websocketUrl?: string;

  debug?: boolean;
}

/* =========================================================
 * Pagination
 * ========================================================= */

export interface PaginationMeta {
  page: number;

  limit: number;

  total: number;

  totalPages: number;

  hasNextPage: boolean;

  hasPreviousPage: boolean;
}

export interface PaginatedResponse<
  T,
> {
  data: T[];

  meta: PaginationMeta;
}

/* =========================================================
 * API Response
 * ========================================================= */

export interface ApiSuccessResponse<
  T,
> {
  success: true;

  data: T;

  requestId?: string;

  timestamp: string;
}

export interface ApiErrorResponse {
  success: false;

  error: {
    code: string;

    message: string;

    details?: unknown;
  };

  requestId?: string;

  timestamp: string;
}

export type ApiResponse<T> =
  | ApiSuccessResponse<T>
  | ApiErrorResponse;

/* =========================================================
 * Base Models
 * ========================================================= */

export interface BaseEntity {
  id: string;

  createdAt: string;

  updatedAt: string;
}

export interface BaseQuery {
  page?: number;

  limit?: number;

  search?: string;

  sortBy?: string;

  sortOrder?:
    | "asc"
    | "desc";
}

/* =========================================================
 * Project Types
 * ========================================================= */

export interface Project
  extends BaseEntity {
  name: string;

  slug: string;

  description?: string;

  repositoryUrl?: string;

  branch?: string;

  status:
    | "ACTIVE"
    | "ARCHIVED"
    | "DELETED";

  organizationId: string;

  ownerId: string;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface CreateProjectInput {
  name: string;

  slug: string;

  description?: string;

  repositoryUrl?: string;

  branch?: string;

  organizationId: string;

  ownerId: string;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface UpdateProjectInput {
  name?: string;

  description?: string;

  repositoryUrl?: string;

  branch?: string;

  status?:
    | "ACTIVE"
    | "ARCHIVED"
    | "DELETED";

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Workflow Types
 * ========================================================= */

export interface Workflow
  extends BaseEntity {
  name: string;

  description?: string;

  version: string;

  status:
    | "DRAFT"
    | "ACTIVE"
    | "PAUSED"
    | "FAILED"
    | "COMPLETED"
    | "ARCHIVED";

  projectId: string;

  createdById: string;

  definition: WorkflowDefinition;

  lastExecutedAt?: string;
}

export interface WorkflowDefinition {
  version: string;

  trigger: WorkflowTrigger;

  variables: WorkflowVariable[];

  steps: WorkflowStep[];

  parallel: boolean;

  timeoutMs: number;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface WorkflowTrigger {
  type:
    | "MANUAL"
    | "CRON"
    | "WEBHOOK"
    | "EVENT"
    | "API"
    | "SCHEDULED";

  cron?: string;

  enabled: boolean;

  timezone: string;
}

export interface WorkflowVariable {
  key: string;

  value: unknown;

  secret: boolean;

  description?: string;
}

export interface WorkflowStep {
  id: string;

  name: string;

  type:
    | "AGENT"
    | "HTTP"
    | "SCRIPT"
    | "CONDITION"
    | "DELAY"
    | "TRANSFORM"
    | "NOTIFICATION"
    | "DATABASE"
    | "QUEUE"
    | "CUSTOM";

  description?: string;

  enabled: boolean;

  timeoutMs: number;

  retryAttempts: number;

  retryDelayMs: number;

  dependsOn: string[];

  configuration: Record<
    string,
    unknown
  >;

  conditions: string[];

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Agent Types
 * ========================================================= */

export interface Agent
  extends BaseEntity {
  name: string;

  description?: string;

  role:
    | "planner"
    | "developer"
    | "reviewer"
    | "researcher"
    | "security"
    | "devops"
    | "tester"
    | "manager"
    | "assistant"
    | "custom";

  provider:
    | "openai"
    | "anthropic"
    | "google"
    | "mistral"
    | "ollama"
    | "custom";

  model: string;

  status:
    | "IDLE"
    | "RUNNING"
    | "FAILED"
    | "DISABLED";

  workflowId: string;

  configuration: AgentConfiguration;

  tags: string[];
}

export interface AgentConfiguration {
  temperature: number;

  maxTokens: number;

  topP: number;

  frequencyPenalty: number;

  presencePenalty: number;

  systemPrompt?: string;

  streaming: boolean;

  retries: number;

  timeoutMs: number;

  tools: AgentTool[];
}

export interface AgentTool {
  name: string;

  description?: string;

  enabled: boolean;

  timeoutMs: number;

  permissions: string[];
}

/* =========================================================
 * Deployment Types
 * ========================================================= */

export interface Deployment
  extends BaseEntity {
  projectId: string;

  createdById: string;

  environment:
    | "development"
    | "preview"
    | "staging"
    | "production";

  version: string;

  commitSha?: string;

  status:
    | "PENDING"
    | "BUILDING"
    | "DEPLOYING"
    | "SUCCESS"
    | "FAILED"
    | "ROLLED_BACK"
    | "CANCELLED";

  configuration: DeploymentConfiguration;

  metadata?: Record<
    string,
    unknown
  >;

  completedAt?: string;
}

export interface DeploymentConfiguration {
  provider:
    | "docker"
    | "kubernetes"
    | "aws"
    | "gcp"
    | "azure"
    | "vercel"
    | "railway"
    | "render"
    | "flyio"
    | "custom";

  strategy:
    | "rolling"
    | "blue_green"
    | "canary"
    | "recreate";

  buildCommand?: string;

  installCommand?: string;

  startCommand?: string;

  outputDirectory?: string;

  dockerfilePath?: string;

  autoRollback: boolean;
}

/* =========================================================
 * Execution Types
 * ========================================================= */

export interface WorkflowExecution {
  executionId: string;

  workflowId: string;

  status:
    | "PENDING"
    | "RUNNING"
    | "COMPLETED"
    | "FAILED"
    | "CANCELLED"
    | "TIMEOUT";

  startedAt: string;

  completedAt?: string;

  durationMs?: number;

  output?: unknown;

  error?: string;

  steps:
    WorkflowExecutionStep[];
}

export interface WorkflowExecutionStep {
  stepId: string;

  status:
    | "PENDING"
    | "RUNNING"
    | "COMPLETED"
    | "FAILED"
    | "CANCELLED"
    | "TIMEOUT";

  durationMs?: number;

  output?: unknown;

  error?: string;
}

export interface AgentExecution {
  executionId: string;

  agentId: string;

  success: boolean;

  output?: unknown;

  tokensUsed: number;

  latencyMs: number;

  estimatedCost: number;

  provider: string;

  model: string;

  createdAt: string;

  error?: string;
}

/* =========================================================
 * Event Types
 * ========================================================= */

export interface EventMessage<
  T = unknown,
> {
  id: string;

  type: string;

  source: string;

  priority:
    | "LOW"
    | "NORMAL"
    | "HIGH"
    | "CRITICAL";

  timestamp: string;

  payload: T;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * WebSocket Types
 * ========================================================= */

export interface WebSocketMessage<
  T = unknown,
> {
  event: string;

  data: T;

  timestamp: string;
}

export interface WebSocketSubscription {
  channel: string;

  filters?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * SDK Hooks
 * ========================================================= */

export interface SdkHooks {
  onRequest?: (
    request: {
      url: string;

      method: string;

      headers?: Record<
        string,
        string
      >;
    }
  ) => void;

  onResponse?: (
    response: {
      status: number;

      durationMs: number;
    }
  ) => void;

  onError?: (
    error: Error
  ) => void;
}

/* =========================================================
 * Retry Types
 * ========================================================= */

export interface RetryOptions {
  retries: number;

  retryDelayMs: number;

  retryCondition?: (
    error: Error
  ) => boolean;
}

/* =========================================================
 * File Upload Types
 * ========================================================= */

export interface FileUploadResult {
  id: string;

  filename: string;

  mimeType: string;

  size: number;

  url: string;

  uploadedAt: string;
}

/* =========================================================
 * Health Check
 * ========================================================= */

export interface HealthCheckResult {
  healthy: boolean;

  services: Record<
    string,
    {
      healthy: boolean;

      latencyMs?: number;
    }
  >;

  timestamp: string;
}

/* =========================================================
 * Utility Types
 * ========================================================= */

export type Nullable<T> =
  | T
  | null;

export type Optional<T> =
  | T
  | undefined;

export type AsyncOrSync<T> =
  | Promise<T>
  | T;

export type Dictionary<
  T = unknown,
> = Record<
  string,
  T
>;

/* =========================================================
 * Default Export
 * ========================================================= */

export default {};