/* =========================================================
 * AutoCTO OpenTelemetry Instrumentation
 * ========================================================= */

import {
  context,
  propagation,
  trace,
  type Attributes,
  type Span,
} from "@opentelemetry/api";

import {
  logger,
} from "@autocto/logger";

import {
  meter,
  trackApiRequest,
  trackEstimatedCost,
} from "./metrics";

import {
  tracer,
} from "./tracer";

/* =========================================================
 * Types
 * ========================================================= */

export interface InstrumentationContext {
  requestId?: string;

  organizationId?: string;

  projectId?: string;

  workflowId?: string;

  agentId?: string;

  deploymentId?: string;

  userId?: string;

  service?: string;

  environment?: string;

  [key: string]:
    | unknown
    | undefined;
}

export interface InstrumentationOptions {
  attributes?: Attributes;

  recordExceptions?: boolean;

  logErrors?: boolean;

  capturePerformance?: boolean;
}

export interface InstrumentedExecutionResult<
  T = unknown
> {
  success: boolean;

  data?: T;

  error?: unknown;

  durationMs: number;
}

/* =========================================================
 * Metrics
 * ========================================================= */

const executionCounter =
  meter.createCounter(
    "autocto_instrumented_executions_total",
    {
      description:
        "Total instrumented executions",
    }
  );

const executionDurationHistogram =
  meter.createHistogram(
    "autocto_instrumented_execution_duration_ms",
    {
      description:
        "Instrumented execution duration",

      unit: "ms",
    }
  );

/* =========================================================
 * Span Attribute Helpers
 * ========================================================= */

export const setSpanAttributes =
  (
    span: Span,
    attributes?: Attributes
  ): void => {
    if (!attributes) {
      return;
    }

    Object.entries(
      attributes
    ).forEach(
      ([key, value]) => {
        if (
          value !==
          undefined
        ) {
          span.setAttribute(
            key,
            value
          );
        }
      }
    );
  };

export const setContextAttributes =
  (
    span: Span,
    contextData?: InstrumentationContext
  ): void => {
    if (!contextData) {
      return;
    }

    const mappedAttributes: Attributes =
      {
        ...(contextData.requestId && {
          "request.id":
            contextData.requestId,
        }),

        ...(contextData.organizationId && {
          "organization.id":
            contextData.organizationId,
        }),

        ...(contextData.projectId && {
          "project.id":
            contextData.projectId,
        }),

        ...(contextData.workflowId && {
          "workflow.id":
            contextData.workflowId,
        }),

        ...(contextData.agentId && {
          "agent.id":
            contextData.agentId,
        }),

        ...(contextData.deploymentId && {
          "deployment.id":
            contextData.deploymentId,
        }),

        ...(contextData.userId && {
          "user.id":
            contextData.userId,
        }),

        ...(contextData.service && {
          "service.name":
            contextData.service,
        }),

        ...(contextData.environment && {
          "deployment.environment":
            contextData.environment,
        }),
      };

    setSpanAttributes(
      span,
      mappedAttributes
    );
  };

/* =========================================================
 * Generic Instrumentation Wrapper
 * ========================================================= */

export const instrument =
  async <T>(
    operationName: string,
    fn: (
      span: Span
    ) => Promise<T>,
    contextData?: InstrumentationContext,
    options: InstrumentationOptions = {}
  ): Promise<T> => {
    const span =
      tracer.startSpan(
        operationName
      );

    const startedAt =
      performance.now();

    setContextAttributes(
      span,
      contextData
    );

    setSpanAttributes(
      span,
      options.attributes
    );

    executionCounter.add(1, {
      operation:
        operationName,
    });

    try {
      return await context.with(
        trace.setSpan(
          context.active(),
          span
        ),
        async () => {
          const result =
            await fn(span);

          span.setStatus({
            code: 1,
          });

          return result;
        }
      );
    } catch (error) {
      if (
        options.recordExceptions !==
        false
      ) {
        span.recordException(
          error as Error
        );
      }

      span.setStatus({
        code: 2,

        message:
          error instanceof Error
            ? error.message
            : "Unknown error",
      });

      if (
        options.logErrors !==
        false
      ) {
        logger.error({
          message:
            "Instrumentation execution failed",

          operation:
            operationName,

          error,

          context:
            contextData,
        });
      }

      throw error;
    } finally {
      const durationMs =
        performance.now() -
        startedAt;

      if (
        options.capturePerformance !==
        false
      ) {
        executionDurationHistogram.record(
          durationMs,
          {
            operation:
              operationName,
          }
        );
      }

      span.setAttribute(
        "execution.duration_ms",
        durationMs
      );

      span.end();
    }
  };

/* =========================================================
 * Safe Instrumentation
 * ========================================================= */

export const safeInstrument =
  async <T>(
    operationName: string,
    fn: (
      span: Span
    ) => Promise<T>,
    contextData?: InstrumentationContext,
    options?: InstrumentationOptions
  ): Promise<
    InstrumentedExecutionResult<T>
  > => {
    const startedAt =
      performance.now();

    try {
      const data =
        await instrument(
          operationName,
          fn,
          contextData,
          options
        );

      return {
        success: true,

        data,

        durationMs:
          performance.now() -
          startedAt,
      };
    } catch (error) {
      return {
        success: false,

        error,

        durationMs:
          performance.now() -
          startedAt,
      };
    }
  };

/* =========================================================
 * API Instrumentation
 * ========================================================= */

export const instrumentApiRequest =
  async <T>(
    method: string,
    route: string,
    fn: () => Promise<T>,
    metadata?: {
      requestId?: string;

      userId?: string;

      organizationId?: string;
    }
  ): Promise<T> => {
    const startedAt =
      performance.now();

    try {
      const result =
        await instrument(
          `api:${method}:${route}`,
          async (
            span
          ) => {
            span.setAttributes({
              "http.method":
                method,

              "http.route":
                route,
            });

            return fn();
          },
          {
            requestId:
              metadata?.requestId,

            userId:
              metadata?.userId,

            organizationId:
              metadata?.organizationId,
          }
        );

      trackApiRequest(
        method,
        route,
        200,
        performance.now() -
          startedAt
      );

      return result;
    } catch (error) {
      trackApiRequest(
        method,
        route,
        500,
        performance.now() -
          startedAt
      );

      throw error;
    }
  };

/* =========================================================
 * Workflow Instrumentation
 * ========================================================= */

export const instrumentWorkflow =
  async <T>(
    workflowId: string,
    fn: () => Promise<T>,
    metadata?: {
      projectId?: string;

      organizationId?: string;
    }
  ): Promise<T> => {
    return instrument(
      `workflow:${workflowId}`,
      async (
        span
      ) => {
        span.setAttributes({
          "workflow.id":
            workflowId,
        });

        return fn();
      },
      {
        workflowId,

        projectId:
          metadata?.projectId,

        organizationId:
          metadata?.organizationId,
      }
    );
  };

/* =========================================================
 * Agent Instrumentation
 * ========================================================= */

export const instrumentAgent =
  async <T>(
    agentId: string,
    fn: () => Promise<T>,
    metadata?: {
      workflowId?: string;

      projectId?: string;
    }
  ): Promise<T> => {
    return instrument(
      `agent:${agentId}`,
      async (
        span
      ) => {
        span.setAttributes({
          "agent.id":
            agentId,
        });

        return fn();
      },
      {
        agentId,

        workflowId:
          metadata?.workflowId,

        projectId:
          metadata?.projectId,
      }
    );
  };

/* =========================================================
 * Deployment Instrumentation
 * ========================================================= */

export const instrumentDeployment =
  async <T>(
    deploymentId: string,
    environment: string,
    fn: () => Promise<T>
  ): Promise<T> => {
    return instrument(
      `deployment:${deploymentId}`,
      async (
        span
      ) => {
        span.setAttributes({
          "deployment.id":
            deploymentId,

          "deployment.environment":
            environment,
        });

        return fn();
      },
      {
        deploymentId,

        environment,
      }
    );
  };

/* =========================================================
 * AI Provider Instrumentation
 * ========================================================= */

export const instrumentAiCall =
  async <T>(
    provider: string,
    model: string,
    fn: () => Promise<T>,
    metadata?: {
      tokenUsage?: number;

      estimatedCostUsd?: number;
    }
  ): Promise<T> => {
    return instrument(
      `ai:${provider}:${model}`,
      async (
        span
      ) => {
        span.setAttributes({
          "ai.provider":
            provider,

          "ai.model":
            model,
        });

        const result =
          await fn();

        if (
          metadata?.tokenUsage !==
          undefined
        ) {
          span.setAttribute(
            "ai.token_usage",
            metadata.tokenUsage
          );
        }

        if (
          metadata?.estimatedCostUsd !==
          undefined
        ) {
          span.setAttribute(
            "ai.estimated_cost_usd",
            metadata.estimatedCostUsd
          );

          trackEstimatedCost(
            metadata.estimatedCostUsd,
            provider
          );
        }

        return result;
      }
    );
  };

/* =========================================================
 * Queue Job Instrumentation
 * ========================================================= */

export const instrumentQueueJob =
  async <T>(
    queue: string,
    jobName: string,
    fn: () => Promise<T>
  ): Promise<T> => {
    return instrument(
      `queue:${queue}:${jobName}`,
      async (
        span
      ) => {
        span.setAttributes({
          "queue.name":
            queue,

          "job.name":
            jobName,
        });

        return fn();
      }
    );
  };

/* =========================================================
 * Span Event Helpers
 * ========================================================= */

export const addSpanEvent = (
  span: Span,
  name: string,
  attributes?: Attributes
): void => {
  span.addEvent(
    name,
    attributes
  );
};

export const addSpanError = (
  span: Span,
  error: unknown
): void => {
  if (
    error instanceof Error
  ) {
    span.recordException(
      error
    );

    span.addEvent(
      "error",
      {
        "error.name":
          error.name,

        "error.message":
          error.message,
      }
    );
  }
};

/* =========================================================
 * Trace Propagation
 * ========================================================= */

export const injectContextHeaders =
  (): Record<
    string,
    string
  > => {
    const headers: Record<
      string,
      string
    > = {};

    propagation.inject(
      context.active(),
      headers
    );

    return headers;
  };

export const getActiveSpan =
  (): Span | undefined => {
    return trace.getSpan(
      context.active()
    );
  };

export const getTraceContext =
  (): {
    traceId?: string;

    spanId?: string;
  } => {
    const span =
      getActiveSpan();

    if (!span) {
      return {};
    }

    const spanContext =
      span.spanContext();

    return {
      traceId:
        spanContext.traceId,

      spanId:
        spanContext.spanId,
    };
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {
  instrument,

  safeInstrument,

  instrumentApiRequest,

  instrumentWorkflow,

  instrumentAgent,

  instrumentDeployment,

  instrumentAiCall,

  instrumentQueueJob,

  addSpanEvent,

  addSpanError,

  getTraceContext,
};