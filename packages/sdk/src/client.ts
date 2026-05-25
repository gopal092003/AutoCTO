/* =========================================================
 * AutoCTO SDK Client
 * ========================================================= */

import ky, {
  type KyInstance,
  type Options,
} from "ky";

import EventEmitter from "eventemitter3";

import {
  nanoid,
} from "nanoid";

import type {
  ApiResponse,
  AutoCTOSdkConfig,
  Project,
  Workflow,
  WorkflowExecution,
  Agent,
  AgentExecution,
  Deployment,
  PaginatedResponse,
  WebSocketMessage,
  WebSocketSubscription,
  HealthCheckResult,
  CreateProjectInput,
  UpdateProjectInput,
  SdkHooks,
} from "./types";

/* =========================================================
 * Types
 * ========================================================= */

export interface RequestOptions
  extends Options {
  requestId?: string;
}

export interface ExecuteWorkflowInput {
  input?: Record<
    string,
    unknown
  >;

  variables?: Record<
    string,
    unknown
  >;

  async?: boolean;

  priority?:
    | "LOW"
    | "NORMAL"
    | "HIGH"
    | "CRITICAL";
}

export interface ExecuteAgentInput {
  prompt: string;

  context?: Record<
    string,
    unknown
  >;

  variables?: Record<
    string,
    unknown
  >;

  stream?: boolean;
}

/* =========================================================
 * SDK Client
 * ========================================================= */

export class AutoCTOClient {
  private readonly config: Required<AutoCTOSdkConfig>;

  private readonly http: KyInstance;

  private readonly events =
    new EventEmitter();

  private websocket?: WebSocket;

  private hooks?: SdkHooks;

  constructor(
    config: AutoCTOSdkConfig
  ) {
    this.config = {
      baseUrl:
        config.baseUrl ??
        "http://localhost:3000/api",

      websocketUrl:
        config.websocketUrl ??
        "ws://localhost:3000/ws",

      timeoutMs:
        config.timeoutMs ??
        30000,

      retries:
        config.retries ??
        3,

      headers:
        config.headers ??
        {},

      debug:
        config.debug ??
        false,

      apiKey:
        config.apiKey,
    };

    this.http = ky.create(
      {
        prefixUrl:
          this.config.baseUrl,

        timeout:
          this.config.timeoutMs,

        retry: {
          limit:
            this.config.retries,
        },

        headers: {
          Authorization:
            `Bearer ${this.config.apiKey}`,

          "Content-Type":
            "application/json",

          "X-SDK-Version":
            "0.1.0",

          ...this.config
            .headers,
        },

        hooks: {
          beforeRequest: [
            (
              request
            ) => {
              this.hooks?.onRequest?.(
                {
                  url:
                    request.url,

                  method:
                    request.method,

                  headers:
                    Object.fromEntries(
                      request.headers.entries()
                    ),
                }
              );
            },
          ],

          afterResponse: [
            async (
              _request,
              _options,
              response
            ) => {
              this.hooks?.onResponse?.(
                {
                  status:
                    response.status,

                  durationMs: 0,
                }
              );

              return response;
            },
          ],

          beforeError: [
            async (
              error
            ) => {
              this.hooks?.onError?.(
                error
              );

              return error;
            },
          ],
        },
      }
    );
  }

  /* ======================================================
   * Hooks
   * ====================================================== */

  setHooks(
    hooks: SdkHooks
  ): void {
    this.hooks =
      hooks;
  }

  /* ======================================================
   * Generic Request
   * ====================================================== */

  async request<T>(
    method: string,
    path: string,
    options?: RequestOptions
  ): Promise<T> {
    const requestId =
      options?.requestId ??
      nanoid();

    const response =
      await this.http(
        path,
        {
          ...options,

          method,

          headers: {
            "X-Request-ID":
              requestId,

            ...options?.headers,
          },
        }
      ).json<
        ApiResponse<T>
      >();

    if (
      !response.success
    ) {
      throw new Error(
        response.error.message
      );
    }

    return response.data;
  }

  /* ======================================================
   * Health
   * ====================================================== */

  async health(): Promise<HealthCheckResult> {
    return this.request(
      "GET",
      "health"
    );
  }

  /* ======================================================
   * Projects
   * ====================================================== */

  projects = {
    list: async (
      query?: Record<
        string,
        unknown
      >
    ): Promise<
      PaginatedResponse<Project>
    > => {
      return this.request(
        "GET",
        "projects",
        {
          searchParams:
            query,
        }
      );
    },

    get: async (
      projectId: string
    ): Promise<Project> => {
      return this.request(
        "GET",
        `projects/${projectId}`
      );
    },

    create: async (
      input: CreateProjectInput
    ): Promise<Project> => {
      return this.request(
        "POST",
        "projects",
        {
          json: input,
        }
      );
    },

    update: async (
      projectId: string,
      input: UpdateProjectInput
    ): Promise<Project> => {
      return this.request(
        "PATCH",
        `projects/${projectId}`,
        {
          json: input,
        }
      );
    },

    delete: async (
      projectId: string
    ): Promise<void> => {
      return this.request(
        "DELETE",
        `projects/${projectId}`
      );
    },
  };

  /* ======================================================
   * Workflows
   * ====================================================== */

  workflows = {
    list: async (
      query?: Record<
        string,
        unknown
      >
    ): Promise<
      PaginatedResponse<Workflow>
    > => {
      return this.request(
        "GET",
        "workflows",
        {
          searchParams:
            query,
        }
      );
    },

    get: async (
      workflowId: string
    ): Promise<Workflow> => {
      return this.request(
        "GET",
        `workflows/${workflowId}`
      );
    },

    create: async (
      input: Partial<Workflow>
    ): Promise<Workflow> => {
      return this.request(
        "POST",
        "workflows",
        {
          json: input,
        }
      );
    },

    execute: async (
      workflowId: string,
      input?: ExecuteWorkflowInput
    ): Promise<WorkflowExecution> => {
      return this.request(
        "POST",
        `workflows/${workflowId}/execute`,
        {
          json: input,
        }
      );
    },

    executions: async (
      workflowId: string
    ): Promise<
      WorkflowExecution[]
    > => {
      return this.request(
        "GET",
        `workflows/${workflowId}/executions`
      );
    },
  };

  /* ======================================================
   * Agents
   * ====================================================== */

  agents = {
    list: async (
      query?: Record<
        string,
        unknown
      >
    ): Promise<
      PaginatedResponse<Agent>
    > => {
      return this.request(
        "GET",
        "agents",
        {
          searchParams:
            query,
        }
      );
    },

    get: async (
      agentId: string
    ): Promise<Agent> => {
      return this.request(
        "GET",
        `agents/${agentId}`
      );
    },

    execute: async (
      agentId: string,
      input: ExecuteAgentInput
    ): Promise<AgentExecution> => {
      return this.request(
        "POST",
        `agents/${agentId}/execute`,
        {
          json: input,
        }
      );
    },
  };

  /* ======================================================
   * Deployments
   * ====================================================== */

  deployments = {
    list: async (
      query?: Record<
        string,
        unknown
      >
    ): Promise<
      PaginatedResponse<Deployment>
    > => {
      return this.request(
        "GET",
        "deployments",
        {
          searchParams:
            query,
        }
      );
    },

    get: async (
      deploymentId: string
    ): Promise<Deployment> => {
      return this.request(
        "GET",
        `deployments/${deploymentId}`
      );
    },

    create: async (
      input: Partial<Deployment>
    ): Promise<Deployment> => {
      return this.request(
        "POST",
        "deployments",
        {
          json: input,
        }
      );
    },

    rollback: async (
      deploymentId: string
    ): Promise<void> => {
      return this.request(
        "POST",
        `deployments/${deploymentId}/rollback`
      );
    },
  };

  /* ======================================================
   * Events
   * ====================================================== */

  eventsApi = {
    publish: async (
      event: Record<
        string,
        unknown
      >
    ): Promise<void> => {
      return this.request(
        "POST",
        "events",
        {
          json: event,
        }
      );
    },
  };

  /* ======================================================
   * WebSocket
   * ====================================================== */

  connect(): void {
    if (
      this.websocket
    ) {
      return;
    }

    this.websocket =
      new WebSocket(
        this.config
          .websocketUrl,
        [
          "autocto",
          this.config.apiKey,
        ]
      );

    this.websocket.onopen =
      () => {
        this.events.emit(
          "connected"
        );
      };

    this.websocket.onclose =
      () => {
        this.events.emit(
          "disconnected"
        );
      };

    this.websocket.onerror =
      (
        event
      ) => {
        this.events.emit(
          "error",
          event
        );
      };

    this.websocket.onmessage =
      (
        message
      ) => {
        try {
          const parsed =
            JSON.parse(
              message.data
            ) as WebSocketMessage;

          this.events.emit(
            parsed.event,
            parsed.data
          );

          this.events.emit(
            "message",
            parsed
          );
        } catch (error) {
          this.events.emit(
            "error",
            error
          );
        }
      };
  }

  disconnect(): void {
    this.websocket?.close();

    this.websocket =
      undefined;
  }

  subscribe(
    subscription: WebSocketSubscription
  ): void {
    if (
      !this.websocket
    ) {
      this.connect();
    }

    this.websocket?.send(
      JSON.stringify({
        action:
          "subscribe",

        ...subscription,
      })
    );
  }

  unsubscribe(
    channel: string
  ): void {
    this.websocket?.send(
      JSON.stringify({
        action:
          "unsubscribe",

        channel,
      })
    );
  }

  on<T = unknown>(
    event: string,
    listener: (
      payload: T
    ) => void
  ): void {
    this.events.on(
      event,
      listener
    );
  }

  off<T = unknown>(
    event: string,
    listener: (
      payload: T
    ) => void
  ): void {
    this.events.off(
      event,
      listener
    );
  }

  once<T = unknown>(
    event: string,
    listener: (
      payload: T
    ) => void
  ): void {
    this.events.once(
      event,
      listener
    );
  }

  /* ======================================================
   * Utilities
   * ====================================================== */

  getConfig(): Required<AutoCTOSdkConfig> {
    return {
      ...this.config,
    };
  }

  isConnected(): boolean {
    return (
      this.websocket
        ?.readyState ===
      WebSocket.OPEN
    );
  }

  destroy(): void {
    this.disconnect();

    this.events.removeAllListeners();
  }
}

/* =========================================================
 * Factory
 * ========================================================= */

export const createClient =
  (
    config: AutoCTOSdkConfig
  ): AutoCTOClient => {
    return new AutoCTOClient(
      config
    );
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default AutoCTOClient;