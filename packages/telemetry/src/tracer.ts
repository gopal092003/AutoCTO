/* =========================================================
 * AutoCTO OpenTelemetry Tracer
 * ========================================================= */

import {
  context,
  diag,
  DiagConsoleLogger,
  DiagLogLevel,
  metrics,
  propagation,
  trace,
  type Span,
  type SpanStatusCode,
  type Tracer,
} from "@opentelemetry/api";

import {
  getNodeAutoInstrumentations,
} from "@opentelemetry/auto-instrumentations-node";

import {
  OTLPMetricExporter,
} from "@opentelemetry/exporter-metrics-otlp-http";

import {
  OTLPTraceExporter,
} from "@opentelemetry/exporter-trace-otlp-http";

import {
  PrometheusExporter,
} from "@opentelemetry/exporter-prometheus";

import {
  resourceFromAttributes,
} from "@opentelemetry/resources";

import {
  MeterProvider,
  PeriodicExportingMetricReader,
} from "@opentelemetry/sdk-metrics";

import {
  NodeSDK,
} from "@opentelemetry/sdk-node";

import {
  BatchSpanProcessor,
} from "@opentelemetry/sdk-trace-base";

import {
  ATTR_SERVICE_NAME,
  ATTR_SERVICE_VERSION,
  SEMRESATTRS_DEPLOYMENT_ENVIRONMENT,
} from "@opentelemetry/semantic-conventions";

import {
  logger,
} from "@autocto/logger";

/* =========================================================
 * Environment
 * ========================================================= */

const SERVICE_NAME =
  process.env.OTEL_SERVICE_NAME ??
  "autocto";

const SERVICE_VERSION =
  process.env.npm_package_version ??
  "0.1.0";

const NODE_ENV =
  process.env.NODE_ENV ??
  "development";

const OTEL_EXPORTER_OTLP_ENDPOINT =
  process.env
    .OTEL_EXPORTER_OTLP_ENDPOINT ??
  "http://localhost:4318";

const ENABLE_PROMETHEUS =
  process.env
    .ENABLE_PROMETHEUS ===
  "true";

const PROMETHEUS_PORT =
  Number(
    process.env
      .PROMETHEUS_PORT ??
      9464
  );

const TRACE_SAMPLE_RATIO =
  Number(
    process.env
      .OTEL_TRACE_SAMPLE_RATIO ??
      1
  );

/* =========================================================
 * Diagnostics
 * ========================================================= */

if (
  NODE_ENV !==
  "production"
) {
  diag.setLogger(
    new DiagConsoleLogger(),
    DiagLogLevel.ERROR
  );
}

/* =========================================================
 * Resource
 * ========================================================= */

const resource =
  resourceFromAttributes({
    [ATTR_SERVICE_NAME]:
      SERVICE_NAME,

    [ATTR_SERVICE_VERSION]:
      SERVICE_VERSION,

    [SEMRESATTRS_DEPLOYMENT_ENVIRONMENT]:
      NODE_ENV,
  });

/* =========================================================
 * Trace Exporter
 * ========================================================= */

const traceExporter =
  new OTLPTraceExporter({
    url: `${OTEL_EXPORTER_OTLP_ENDPOINT}/v1/traces`,
  });

/* =========================================================
 * Metric Exporter
 * ========================================================= */

const metricExporter =
  new OTLPMetricExporter({
    url: `${OTEL_EXPORTER_OTLP_ENDPOINT}/v1/metrics`,
  });

/* =========================================================
 * Metrics Provider
 * ========================================================= */

const meterProvider =
  new MeterProvider({
    resource,
  });

meterProvider.addMetricReader(
  new PeriodicExportingMetricReader(
    {
      exporter:
        metricExporter,

      exportIntervalMillis: 10000,
    }
  )
);

/* =========================================================
 * Prometheus Exporter
 * ========================================================= */

if (
  ENABLE_PROMETHEUS
) {
  const prometheusExporter =
    new PrometheusExporter(
      {
        port: PROMETHEUS_PORT,
      },
      () => {
        logger.info({
          message:
            "Prometheus metrics exporter started",

          port:
            PROMETHEUS_PORT,
        });
      }
    );

  meterProvider.addMetricReader(
    prometheusExporter
  );
}

/* =========================================================
 * OpenTelemetry SDK
 * ========================================================= */

export const telemetrySdk =
  new NodeSDK({
    resource,

    spanProcessor:
      new BatchSpanProcessor(
        traceExporter
      ),

    instrumentations: [
      getNodeAutoInstrumentations(
        {
          "@opentelemetry/instrumentation-fs":
            {
              enabled: false,
            },

          "@opentelemetry/instrumentation-http":
            {
              enabled: true,
            },

          "@opentelemetry/instrumentation-express":
            {
              enabled: true,
            },

          "@opentelemetry/instrumentation-pg":
            {
              enabled: true,
            },

          "@opentelemetry/instrumentation-redis":
            {
              enabled: true,
            },
        }
      ),
    ],
  });

/* =========================================================
 * Tracer
 * ========================================================= */

export const tracer: Tracer =
  trace.getTracer(
    SERVICE_NAME,
    SERVICE_VERSION
  );

/* =========================================================
 * Meter
 * ========================================================= */

export const meter =
  metrics.getMeter(
    SERVICE_NAME,
    SERVICE_VERSION
  );

/* =========================================================
 * Metrics
 * ========================================================= */

export const workflowCounter =
  meter.createCounter(
    "autocto_workflows_total",
    {
      description:
        "Total workflow executions",
    }
  );

export const workflowDurationHistogram =
  meter.createHistogram(
    "autocto_workflow_duration_ms",
    {
      description:
        "Workflow execution duration",

      unit: "ms",
    }
  );

export const agentExecutionCounter =
  meter.createCounter(
    "autocto_agent_executions_total",
    {
      description:
        "Total agent executions",
    }
  );

export const agentExecutionDurationHistogram =
  meter.createHistogram(
    "autocto_agent_execution_duration_ms",
    {
      description:
        "Agent execution duration",

      unit: "ms",
    }
  );

export const tokenUsageCounter =
  meter.createCounter(
    "autocto_token_usage_total",
    {
      description:
        "Total AI token usage",
    }
  );

export const deploymentCounter =
  meter.createCounter(
    "autocto_deployments_total",
    {
      description:
        "Total deployments",
    }
  );

export const apiRequestCounter =
  meter.createCounter(
    "autocto_api_requests_total",
    {
      description:
        "Total API requests",
    }
  );

export const apiRequestDurationHistogram =
  meter.createHistogram(
    "autocto_api_request_duration_ms",
    {
      description:
        "API request duration",

      unit: "ms",
    }
  );

/* =========================================================
 * Tracing Helpers
 * ========================================================= */

export interface TraceMetadata {
  [key: string]:
    | string
    | number
    | boolean
    | undefined;
}

export const startSpan = (
  name: string,
  metadata?: TraceMetadata
): Span => {
  const span =
    tracer.startSpan(name);

  if (metadata) {
    Object.entries(
      metadata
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
  }

  return span;
};

export const withSpan =
  async <T>(
    name: string,
    fn: (
      span: Span
    ) => Promise<T>,
    metadata?: TraceMetadata
  ): Promise<T> => {
    const span =
      startSpan(
        name,
        metadata
      );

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
            code: 1 as SpanStatusCode,
          });

          return result;
        }
      );
    } catch (error) {
      if (
        error instanceof Error
      ) {
        span.recordException(
          error
        );

        span.setStatus({
          code: 2 as SpanStatusCode,

          message:
            error.message,
        });
      }

      throw error;
    } finally {
      span.end();
    }
  };

/* =========================================================
 * Workflow Tracing
 * ========================================================= */

export const traceWorkflow =
  async <T>(
    workflowId: string,
    fn: () => Promise<T>
  ): Promise<T> => {
    return withSpan(
      `workflow:${workflowId}`,
      async (
        span
      ) => {
        span.setAttribute(
          "workflow.id",
          workflowId
        );

        workflowCounter.add(
          1
        );

        const start =
          performance.now();

        try {
          const result =
            await fn();

          workflowDurationHistogram.record(
            performance.now() -
              start
          );

          return result;
        } catch (error) {
          span.recordException(
            error as Error
          );

          throw error;
        }
      }
    );
  };

/* =========================================================
 * Agent Tracing
 * ========================================================= */

export const traceAgent =
  async <T>(
    agentId: string,
    fn: () => Promise<T>
  ): Promise<T> => {
    return withSpan(
      `agent:${agentId}`,
      async (
        span
      ) => {
        span.setAttribute(
          "agent.id",
          agentId
        );

        agentExecutionCounter.add(
          1
        );

        const start =
          performance.now();

        try {
          const result =
            await fn();

          agentExecutionDurationHistogram.record(
            performance.now() -
              start
          );

          return result;
        } catch (error) {
          span.recordException(
            error as Error
          );

          throw error;
        }
      }
    );
  };

/* =========================================================
 * Token Usage Tracking
 * ========================================================= */

export const trackTokenUsage =
  (
    tokens: number,
    provider?: string,
    model?: string
  ): void => {
    tokenUsageCounter.add(
      tokens,
      {
        provider:
          provider ??
          "unknown",

        model:
          model ??
          "unknown",
      }
    );
  };

/* =========================================================
 * API Metrics
 * ========================================================= */

export const trackApiRequest =
  (
    method: string,
    route: string,
    statusCode: number,
    durationMs: number
  ): void => {
    apiRequestCounter.add(
      1,
      {
        method,

        route,

        status_code:
          statusCode,
      }
    );

    apiRequestDurationHistogram.record(
      durationMs,
      {
        method,

        route,

        status_code:
          statusCode,
      }
    );
  };

/* =========================================================
 * Propagation Helpers
 * ========================================================= */

export const injectTraceHeaders =
  (
    headers: Record<
      string,
      string
    >
  ): Record<
    string,
    string
  > => {
    propagation.inject(
      context.active(),
      headers
    );

    return headers;
  };

export const getCurrentTraceId =
  (): string | undefined => {
    const span =
      trace.getSpan(
        context.active()
      );

    return span
      ?.spanContext()
      .traceId;
  };

export const getCurrentSpanId =
  (): string | undefined => {
    const span =
      trace.getSpan(
        context.active()
      );

    return span
      ?.spanContext()
      .spanId;
  };

/* =========================================================
 * Initialization
 * ========================================================= */

let initialized = false;

export const initializeTelemetry =
  async (): Promise<void> => {
    if (initialized) {
      return;
    }

    try {
      await telemetrySdk.start();

      initialized = true;

      logger.info({
        message:
          "Telemetry initialized",

        service:
          SERVICE_NAME,

        environment:
          NODE_ENV,

        endpoint:
          OTEL_EXPORTER_OTLP_ENDPOINT,

        prometheus:
          ENABLE_PROMETHEUS,

        traceSampleRatio:
          TRACE_SAMPLE_RATIO,
      });
    } catch (error) {
      logger.error({
        message:
          "Failed to initialize telemetry",

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Shutdown
 * ========================================================= */

export const shutdownTelemetry =
  async (): Promise<void> => {
    try {
      await telemetrySdk.shutdown();

      logger.info({
        message:
          "Telemetry shutdown completed",
      });
    } catch (error) {
      logger.error({
        message:
          "Telemetry shutdown failed",

        error,
      });

      throw error;
    }
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default tracer;