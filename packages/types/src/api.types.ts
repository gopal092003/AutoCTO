/* =========================================================
 * AutoCTO API Types
 * ========================================================= */

export type ApiMethod =
  | "GET"
  | "POST"
  | "PUT"
  | "PATCH"
  | "DELETE";

export type ApiStatus =
  | "SUCCESS"
  | "ERROR"
  | "FAIL";

export type ApiErrorCode =
  | "VALIDATION_ERROR"
  | "UNAUTHORIZED"
  | "FORBIDDEN"
  | "NOT_FOUND"
  | "CONFLICT"
  | "RATE_LIMITED"
  | "INTERNAL_SERVER_ERROR"
  | "SERVICE_UNAVAILABLE"
  | "TIMEOUT"
  | "POLICY_VIOLATION"
  | "SANDBOX_VIOLATION";

export interface ApiRequestMetadata {
  requestId: string;

  timestamp: string;

  method: ApiMethod;

  path: string;

  userAgent?: string;

  ipAddress?: string;

  organizationId?: string;

  projectId?: string;

  authenticated: boolean;
}

export interface ApiPagination {
  page: number;

  limit: number;

  total: number;

  totalPages: number;

  hasNextPage: boolean;

  hasPreviousPage: boolean;
}

export interface ApiSuccessResponse<T = unknown> {
  status: "SUCCESS";

  data: T;

  metadata?: {
    requestId?: string;

    timestamp?: string;

    pagination?: ApiPagination;
  };
}

export interface ApiErrorResponse {
  status: "ERROR";

  error: {
    code: ApiErrorCode;

    message: string;

    details?: Record<string, unknown>;

    fieldErrors?: Record<string, string[]>;
  };

  metadata?: {
    requestId?: string;

    timestamp?: string;
  };
}

export interface ApiValidationError {
  field: string;

  message: string;

  code?: string;
}

export interface ApiHealthResponse {
  status:
    | "HEALTHY"
    | "DEGRADED"
    | "UNHEALTHY";

  service: string;

  version: string;

  uptimeSeconds: number;

  timestamp: string;

  dependencies?: Array<{
    name: string;

    status:
      | "HEALTHY"
      | "DEGRADED"
      | "UNHEALTHY";

    latencyMs?: number;
  }>;
}

export interface ApiRateLimit {
  limit: number;

  remaining: number;

  resetAt: string;
}

export interface ApiAuthToken {
  accessToken: string;

  refreshToken?: string;

  expiresIn: number;

  tokenType: "Bearer";
}

export interface ApiAuthenticatedUser {
  id: string;

  organizationId: string;

  email: string;

  username?: string;

  roles: string[];

  permissions: string[];
}

export interface ApiRequestContext {
  requestId: string;

  user?: ApiAuthenticatedUser;

  organizationId?: string;

  projectId?: string;

  rateLimit?: ApiRateLimit;
}

export interface ApiCursorPagination {
  cursor?: string;

  nextCursor?: string;

  previousCursor?: string;

  limit: number;
}

export interface ApiWebSocketMessage<T = unknown> {
  id: string;

  type:
    | "WORKFLOW_EVENT"
    | "AGENT_EVENT"
    | "DEPLOYMENT_EVENT"
    | "AUDIT_EVENT"
    | "SYSTEM_EVENT"
    | "ERROR";

  channel: string;

  timestamp: string;

  payload: T;
}

export interface ApiWebhookPayload<T = unknown> {
  id: string;

  event:
    | "PROJECT_CREATED"
    | "WORKFLOW_STARTED"
    | "WORKFLOW_COMPLETED"
    | "DEPLOYMENT_STARTED"
    | "DEPLOYMENT_COMPLETED"
    | "AGENT_FAILED";

  timestamp: string;

  organizationId: string;

  projectId?: string;

  data: T;
}

export interface ApiFileUpload {
  id: string;

  filename: string;

  mimeType: string;

  sizeBytes: number;

  url: string;

  uploadedAt: string;
}

export interface ApiAuditLog {
  id: string;

  actorId?: string;

  organizationId: string;

  projectId?: string;

  action: string;

  resource: string;

  status:
    | "SUCCESS"
    | "FAILED";

  timestamp: string;

  metadata?: Record<string, unknown>;
}

export interface ApiDeploymentResponse {
  deploymentId: string;

  environment:
    | "DEVELOPMENT"
    | "STAGING"
    | "PRODUCTION";

  status:
    | "PENDING"
    | "BUILDING"
    | "DEPLOYING"
    | "SUCCESS"
    | "FAILED";

  deploymentUrl?: string;

  logsUrl?: string;
}

export interface ApiPolicyViolation {
  policyId: string;

  policyName: string;

  severity:
    | "LOW"
    | "MEDIUM"
    | "HIGH"
    | "CRITICAL";

  message: string;

  blocked: boolean;
}

export interface ApiSandboxExecutionResult {
  executionId: string;

  success: boolean;

  stdout?: string;

  stderr?: string;

  exitCode?: number;

  durationMs: number;

  resourceUsage?: {
    cpuPercent?: number;

    memoryMb?: number;
  };
}

export type ApiResponse<T = unknown> =
  | ApiSuccessResponse<T>
  | ApiErrorResponse;