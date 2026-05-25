/* =========================================================
 * AutoCTO SDK
 * ========================================================= */

/* =========================================================
 * Client
 * ========================================================= */

export {
  AutoCTOClient,
  createClient,
} from "./client";

/* =========================================================
 * Types
 * ========================================================= */

export type {
  JsonPrimitive,
  JsonValue,
  JsonObject,
  JsonArray,

  AutoCTOSdkConfig,

  PaginationMeta,
  PaginatedResponse,

  ApiSuccessResponse,
  ApiErrorResponse,
  ApiResponse,

  BaseEntity,
  BaseQuery,

  Project,
  CreateProjectInput,
  UpdateProjectInput,

  Workflow,
  WorkflowDefinition,
  WorkflowTrigger,
  WorkflowVariable,
  WorkflowStep,

  WorkflowExecution,
  WorkflowExecutionStep,

  Agent,
  AgentConfiguration,
  AgentTool,
  AgentExecution,

  Deployment,
  DeploymentConfiguration,

  EventMessage,

  WebSocketMessage,
  WebSocketSubscription,

  SdkHooks,

  RetryOptions,

  FileUploadResult,

  HealthCheckResult,

  Nullable,
  Optional,
  AsyncOrSync,
  Dictionary,
} from "./types";

/* =========================================================
 * Client Types
 * ========================================================= */

export type {
  RequestOptions,

  ExecuteWorkflowInput,

  ExecuteAgentInput,
} from "./client";

/* =========================================================
 * Version
 * ========================================================= */

export const SDK_NAME =
  "@autocto/sdk";

export const SDK_VERSION =
  "0.1.0";

/* =========================================================
 * Environment
 * ========================================================= */

export const SDK_RUNTIME =
  typeof window !==
  "undefined"
    ? "browser"
    : "node";

/* =========================================================
 * Utilities
 * ========================================================= */

export const buildApiUrl =
  (
    baseUrl: string,
    path: string
  ): string => {
    return new URL(
      path,
      baseUrl.endsWith(
        "/"
      )
        ? baseUrl
        : `${baseUrl}/`
    ).toString();
  };

export const isBrowser =
  (): boolean => {
    return (
      typeof window !==
      "undefined"
    );
  };

export const isNode =
  (): boolean => {
    return (
      typeof process !==
        "undefined" &&
      !!process.versions?.node
    );
  };

/* =========================================================
 * Errors
 * ========================================================= */

export class AutoCTOError extends Error {
  readonly code?: string;

  readonly status?: number;

  readonly details?: unknown;

  constructor(
    message: string,
    options?: {
      code?: string;

      status?: number;

      details?: unknown;
    }
  ) {
    super(message);

    this.name =
      "AutoCTOError";

    this.code =
      options?.code;

    this.status =
      options?.status;

    this.details =
      options?.details;
  }
}

export class AuthenticationError
  extends AutoCTOError {
  constructor(
    message =
      "Authentication failed"
  ) {
    super(
      message,
      {
        code:
          "AUTHENTICATION_ERROR",

        status: 401,
      }
    );

    this.name =
      "AuthenticationError";
  }
}

export class AuthorizationError
  extends AutoCTOError {
  constructor(
    message =
      "Authorization failed"
  ) {
    super(
      message,
      {
        code:
          "AUTHORIZATION_ERROR",

        status: 403,
      }
    );

    this.name =
      "AuthorizationError";
  }
}

export class ValidationError
  extends AutoCTOError {
  constructor(
    message =
      "Validation failed",
    details?: unknown
  ) {
    super(
      message,
      {
        code:
          "VALIDATION_ERROR",

        status: 400,

        details,
      }
    );

    this.name =
      "ValidationError";
  }
}

export class NotFoundError
  extends AutoCTOError {
  constructor(
    message =
      "Resource not found"
  ) {
    super(
      message,
      {
        code:
          "NOT_FOUND",

        status: 404,
      }
    );

    this.name =
      "NotFoundError";
  }
}

export class RateLimitError
  extends AutoCTOError {
  readonly retryAfter?: number;

  constructor(
    message =
      "Rate limit exceeded",
    retryAfter?: number
  ) {
    super(
      message,
      {
        code:
          "RATE_LIMITED",

        status: 429,
      }
    );

    this.retryAfter =
      retryAfter;

    this.name =
      "RateLimitError";
  }
}

export class InternalServerError
  extends AutoCTOError {
  constructor(
    message =
      "Internal server error"
  ) {
    super(
      message,
      {
        code:
          "INTERNAL_SERVER_ERROR",

        status: 500,
      }
    );

    this.name =
      "InternalServerError";
  }
}

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  AutoCTOClient:
    undefined,

  createClient:
    undefined,

  SDK_NAME,

  SDK_VERSION,

  SDK_RUNTIME,

  buildApiUrl,

  isBrowser,

  isNode,

  AutoCTOError,

  AuthenticationError,

  AuthorizationError,

  ValidationError,

  NotFoundError,

  RateLimitError,

  InternalServerError,
};