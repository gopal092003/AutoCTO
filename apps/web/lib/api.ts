import pino from "pino";

export enum ApiRequestMethod {
  GET = "GET",

  POST = "POST",

  PUT = "PUT",

  PATCH = "PATCH",

  DELETE = "DELETE"
}

export enum ApiExecutionStatus {
  SUCCESS = "SUCCESS",

  FAILURE = "FAILURE",

  ESCALATED = "ESCALATED"
}

export interface ApiClientConfiguration {
  readonly baseUrl: string;

  readonly apiKey?: string;

  readonly timeoutMs?: number;

  readonly headers?: Record<
    string,
    string
  >;

  readonly deterministicMode?: boolean;

  readonly governanceValidation?: boolean;
}

export interface ApiRequestOptions<
  TRequestBody = unknown
> {
  readonly path: string;

  readonly method?: ApiRequestMethod;

  readonly body?: TRequestBody;

  readonly headers?: Record<
    string,
    string
  >;

  readonly signal?: AbortSignal;

  readonly timeoutMs?: number;

  readonly auditMetadata?: Record<
    string,
    string | number | boolean
  >;
}

export interface ApiResponse<
  TResponseData = unknown
> {
  readonly status: number;

  readonly ok: boolean;

  readonly data: TResponseData;

  readonly requestId?: string;

  readonly durationMs: number;

  readonly executionStatus: ApiExecutionStatus;

  readonly governanceValidated: boolean;

  readonly deterministic: boolean;
}

export interface ApiErrorPayload {
  readonly code?: string;

  readonly message: string;

  readonly details?: unknown;

  readonly requestId?: string;
}

export class ApiClientError extends Error {
  public readonly status: number;

  public readonly payload?:
    | ApiErrorPayload
    | undefined;

  public readonly requestId?:
    | string
    | undefined;

  public readonly executionStatus:
    ApiExecutionStatus;

  public constructor(
    message: string,

    status: number,

    executionStatus:
      ApiExecutionStatus,

    payload?: ApiErrorPayload
  ) {
    super(message);

    this.name =
      "ApiClientError";

    this.status = status;

    this.payload = payload;

    this.requestId =
      payload?.requestId;

    this.executionStatus =
      executionStatus;
  }

  public serialize(): Record<
    string,
    unknown
  > {
    return {
      name: this.name,

      message: this.message,

      status: this.status,

      requestId:
        this.requestId,

      executionStatus:
        this.executionStatus,

      payload:
        this.payload
    };
  }
}

const logger = pino({
  name: "autocto-web-api",

  level:
    process.env.LOG_LEVEL ??
    "info"
});

function createTimeoutSignal(
  timeoutMs: number
): AbortSignal {
  const controller =
    new AbortController();

  setTimeout(() => {
    controller.abort();
  }, timeoutMs);

  return controller.signal;
}

function mergeAbortSignals(
  primarySignal?: AbortSignal,

  secondarySignal?: AbortSignal
): AbortSignal | undefined {
  if (
    !primarySignal &&
    !secondarySignal
  ) {
    return undefined;
  }

  const controller =
    new AbortController();

  const abort = (): void => {
    controller.abort();
  };

  primarySignal?.addEventListener(
    "abort",
    abort
  );

  secondarySignal?.addEventListener(
    "abort",
    abort
  );

  return controller.signal;
}

export class AutoCTOApiClient {
  private readonly configuration: ApiClientConfiguration;

  public constructor(
    configuration: ApiClientConfiguration
  ) {
    this.configuration =
      configuration;
  }

  public async request<
    TResponseData = unknown,
    TRequestBody = unknown
  >({
    path,
    method = ApiRequestMethod.GET,
    body,
    headers,
    signal,
    timeoutMs,
    auditMetadata
  }: ApiRequestOptions<TRequestBody>): Promise<
    ApiResponse<TResponseData>
  > {
    const requestStartedAt =
      performance.now();

    const requestUrl =
      `${this.configuration.baseUrl}${path}`;

    const resolvedTimeoutMs =
      timeoutMs ??
      this.configuration
        .timeoutMs ??
      30000;

    const timeoutSignal =
      createTimeoutSignal(
        resolvedTimeoutMs
      );

    const mergedSignal =
      mergeAbortSignals(
        signal,
        timeoutSignal
      );

    const requestHeaders: Record<
      string,
      string
    > = {
      "Content-Type":
        "application/json",

      Accept:
        "application/json",

      ...this.configuration
        .headers,

      ...headers
    };

    if (
      this.configuration.apiKey
    ) {
      requestHeaders.Authorization = `Bearer ${this.configuration.apiKey}`;
    }

    logger.info({
      event:
        "api.request.started",

      method,

      requestUrl,

      deterministic:
        this.configuration
          .deterministicMode !==
        false,

      governanceValidation:
        this.configuration
          .governanceValidation !==
        false,

      auditMetadata
    });

    try {
      const response =
        await fetch(
          requestUrl,
          {
            method,

            headers:
              requestHeaders,

            body:
              body !== undefined
                ? JSON.stringify(
                    body
                  )
                : undefined,

            signal:
              mergedSignal,

            cache:
              "no-store"
          }
        );

      const requestId =
        response.headers.get(
          "x-request-id"
        ) ?? undefined;

      const responseText =
        await response.text();

      const responseData =
        responseText.length > 0
          ? JSON.parse(
              responseText
            )
          : null;

      const durationMs =
        performance.now() -
        requestStartedAt;

      if (!response.ok) {
        logger.error({
          event:
            "api.request.failed",

          method,

          requestUrl,

          status:
            response.status,

          requestId,

          durationMs
        });

        throw new ApiClientError(
          responseData?.message ??
            "API request failed.",

          response.status,

          ApiExecutionStatus.FAILURE,

          {
            code:
              responseData?.code,

            message:
              responseData?.message ??
              "API request failed.",

            details:
              responseData,

            requestId
          }
        );
      }

      logger.info({
        event:
          "api.request.completed",

        method,

        requestUrl,

        requestId,

        durationMs,

        status:
          response.status
      });

      return {
        status:
          response.status,

        ok: response.ok,

        data:
          responseData as TResponseData,

        requestId,

        durationMs,

        executionStatus:
          ApiExecutionStatus.SUCCESS,

        governanceValidated:
          this.configuration
            .governanceValidation !==
          false,

        deterministic:
          this.configuration
            .deterministicMode !==
          false
      };
    } catch (error) {
      const durationMs =
        performance.now() -
        requestStartedAt;

      if (
        error instanceof
        ApiClientError
      ) {
        throw error;
      }

      logger.error({
        event:
          "api.request.exception",

        requestUrl,

        durationMs,

        error
      });

      throw new ApiClientError(
        error instanceof Error
          ? error.message
          : "Unexpected API failure.",

        500,

        ApiExecutionStatus.ESCALATED,

        {
          message:
            error instanceof Error
              ? error.message
              : "Unexpected API failure."
        }
      );
    }
  }

  public get<
    TResponseData = unknown
  >(
    path: string,

    options?: Omit<
      ApiRequestOptions,
      "path" | "method"
    >
  ): Promise<
    ApiResponse<TResponseData>
  > {
    return this.request<
      TResponseData
    >({
      ...options,

      path,

      method:
        ApiRequestMethod.GET
    });
  }

  public post<
    TResponseData = unknown,
    TRequestBody = unknown
  >(
    path: string,

    body?: TRequestBody,

    options?: Omit<
      ApiRequestOptions<TRequestBody>,
      "path" | "method" | "body"
    >
  ): Promise<
    ApiResponse<TResponseData>
  > {
    return this.request<
      TResponseData,
      TRequestBody
    >({
      ...options,

      path,

      body,

      method:
        ApiRequestMethod.POST
    });
  }

  public put<
    TResponseData = unknown,
    TRequestBody = unknown
  >(
    path: string,

    body?: TRequestBody,

    options?: Omit<
      ApiRequestOptions<TRequestBody>,
      "path" | "method" | "body"
    >
  ): Promise<
    ApiResponse<TResponseData>
  > {
    return this.request<
      TResponseData,
      TRequestBody
    >({
      ...options,

      path,

      body,

      method:
        ApiRequestMethod.PUT
    });
  }

  public patch<
    TResponseData = unknown,
    TRequestBody = unknown
  >(
    path: string,

    body?: TRequestBody,

    options?: Omit<
      ApiRequestOptions<TRequestBody>,
      "path" | "method" | "body"
    >
  ): Promise<
    ApiResponse<TResponseData>
  > {
    return this.request<
      TResponseData,
      TRequestBody
    >({
      ...options,

      path,

      body,

      method:
        ApiRequestMethod.PATCH
    });
  }

  public delete<
    TResponseData = unknown
  >(
    path: string,

    options?: Omit<
      ApiRequestOptions,
      "path" | "method"
    >
  ): Promise<
    ApiResponse<TResponseData>
  > {
    return this.request<
      TResponseData
    >({
      ...options,

      path,

      method:
        ApiRequestMethod.DELETE
    });
  }

  public snapshot(): Record<
    string,
    unknown
  > {
    return {
      baseUrl:
        this.configuration
          .baseUrl,

      deterministicMode:
        this.configuration
          .deterministicMode !==
        false,

      governanceValidation:
        this.configuration
          .governanceValidation !==
        false,

      timeoutMs:
        this.configuration
          .timeoutMs
    };
  }
}

export const apiClient =
  new AutoCTOApiClient({
    baseUrl:
      process.env
        .NEXT_PUBLIC_API_BASE_URL ??
      "/api",

    timeoutMs: 30000,

    deterministicMode: true,

    governanceValidation: true
  });

export function createApiClient(
  configuration: ApiClientConfiguration
): AutoCTOApiClient {
  return new AutoCTOApiClient(
    configuration
  );
}