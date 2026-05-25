/* =========================================================
 * AutoCTO Metrics Utilities
 * ========================================================= */

import {
  metrics,
  ValueType,
  type Attributes,
  type Counter,
  type Histogram,
  type Meter,
  type ObservableGauge,
  type UpDownCounter,
} from "@opentelemetry/api";

/* =========================================================
 * Environment
 * ========================================================= */

const SERVICE_NAME =
  process.env.OTEL_SERVICE_NAME ??
  "autocto";

const SERVICE_VERSION =
  process.env.npm_package_version ??
  "0.1.0";

/* =========================================================
 * Meter
 * ========================================================= */

export const meter: Meter =
  metrics.getMeter(
    SERVICE_NAME,
    SERVICE_VERSION
  );

/* =========================================================
 * Metric Registry
 * ========================================================= */

export interface MetricRegistry {
  counters: Map<
    string,
    Counter
  >;

  histograms: Map<
    string,
    Histogram
  >;

  gauges: Map<
    string,
    ObservableGauge
  >;

  upDownCounters: Map<
    string,
    UpDownCounter
  >;
}

const registry: MetricRegistry =
  {
    counters: new Map(),

    histograms:
      new Map(),

    gauges: new Map(),

    upDownCounters:
      new Map(),
  };

/* =========================================================
 * Counter Helpers
 * ========================================================= */

export const createCounter = (
  name: string,
  description?: string
): Counter => {
  if (
    registry.counters.has(
      name
    )
  ) {
    return registry.counters.get(
      name
    ) as Counter;
  }

  const counter =
    meter.createCounter(
      name,
      {
        description,
      }
    );

  registry.counters.set(
    name,
    counter
  );

  return counter;
};

export const incrementCounter =
  (
    name: string,
    value = 1,
    attributes?: Attributes
  ): void => {
    const counter =
      createCounter(name);

    counter.add(
      value,
      attributes
    );
  };

/* =========================================================
 * Histogram Helpers
 * ========================================================= */

export const createHistogram =
  (
    name: string,
    description?: string,
    unit?: string
  ): Histogram => {
    if (
      registry.histograms.has(
        name
      )
    ) {
      return registry.histograms.get(
        name
      ) as Histogram;
    }

    const histogram =
      meter.createHistogram(
        name,
        {
          description,

          unit,
        }
      );

    registry.histograms.set(
      name,
      histogram
    );

    return histogram;
  };

export const recordHistogram =
  (
    name: string,
    value: number,
    attributes?: Attributes
  ): void => {
    const histogram =
      createHistogram(
        name
      );

    histogram.record(
      value,
      attributes
    );
  };

/* =========================================================
 * Gauge Helpers
 * ========================================================= */

export const createGauge = (
  name: string,
  callback: () => number,
  description?: string
): ObservableGauge => {
  if (
    registry.gauges.has(
      name
    )
  ) {
    return registry.gauges.get(
      name
    ) as ObservableGauge;
  }

  const gauge =
    meter.createObservableGauge(
      name,
      {
        description,

        valueType:
          ValueType.INT,
      }
    );

  gauge.addCallback(
    (
      observableResult
    ) => {
      observableResult.observe(
        callback()
      );
    }
  );

  registry.gauges.set(
    name,
    gauge
  );

  return gauge;
};

/* =========================================================
 * UpDown Counter Helpers
 * ========================================================= */

export const createUpDownCounter =
  (
    name: string,
    description?: string
  ): UpDownCounter => {
    if (
      registry.upDownCounters.has(
        name
      )
    ) {
      return registry.upDownCounters.get(
        name
      ) as UpDownCounter;
    }

    const counter =
      meter.createUpDownCounter(
        name,
        {
          description,
        }
      );

    registry.upDownCounters.set(
      name,
      counter
    );

    return counter;
  };

export const updateUpDownCounter =
  (
    name: string,
    value: number,
    attributes?: Attributes
  ): void => {
    const counter =
      createUpDownCounter(
        name
      );

    counter.add(
      value,
      attributes
    );
  };

/* =========================================================
 * Standard AutoCTO Metrics
 * ========================================================= */

export const metricsRegistry = {
  /**
   * API Metrics
   */

  apiRequests:
    createCounter(
      "autocto_api_requests_total",
      "Total API requests"
    ),

  apiErrors:
    createCounter(
      "autocto_api_errors_total",
      "Total API errors"
    ),

  apiLatency:
    createHistogram(
      "autocto_api_latency_ms",
      "API request latency",
      "ms"
    ),

  /**
   * Workflow Metrics
   */

  workflowsStarted:
    createCounter(
      "autocto_workflows_started_total",
      "Total workflows started"
    ),

  workflowsCompleted:
    createCounter(
      "autocto_workflows_completed_total",
      "Total workflows completed"
    ),

  workflowsFailed:
    createCounter(
      "autocto_workflows_failed_total",
      "Total workflows failed"
    ),

  workflowDuration:
    createHistogram(
      "autocto_workflow_duration_ms",
      "Workflow duration",
      "ms"
    ),

  /**
   * Agent Metrics
   */

  agentExecutions:
    createCounter(
      "autocto_agent_executions_total",
      "Total agent executions"
    ),

  agentFailures:
    createCounter(
      "autocto_agent_failures_total",
      "Total agent failures"
    ),

  agentExecutionDuration:
    createHistogram(
      "autocto_agent_execution_duration_ms",
      "Agent execution duration",
      "ms"
    ),

  activeAgents:
    createUpDownCounter(
      "autocto_active_agents",
      "Currently active agents"
    ),

  /**
   * Deployment Metrics
   */

  deploymentsStarted:
    createCounter(
      "autocto_deployments_started_total",
      "Total deployments started"
    ),

  deploymentsSuccessful:
    createCounter(
      "autocto_deployments_successful_total",
      "Total successful deployments"
    ),

  deploymentsFailed:
    createCounter(
      "autocto_deployments_failed_total",
      "Total failed deployments"
    ),

  deploymentDuration:
    createHistogram(
      "autocto_deployment_duration_ms",
      "Deployment duration",
      "ms"
    ),

  /**
   * AI Metrics
   */

  tokenUsage:
    createCounter(
      "autocto_ai_tokens_total",
      "Total AI token usage"
    ),

  aiRequests:
    createCounter(
      "autocto_ai_requests_total",
      "Total AI requests"
    ),

  aiFailures:
    createCounter(
      "autocto_ai_failures_total",
      "Total AI request failures"
    ),

  aiLatency:
    createHistogram(
      "autocto_ai_latency_ms",
      "AI request latency",
      "ms"
    ),

  /**
   * Queue Metrics
   */

  queueJobsProcessed:
    createCounter(
      "autocto_queue_jobs_processed_total",
      "Total queue jobs processed"
    ),

  queueJobsFailed:
    createCounter(
      "autocto_queue_jobs_failed_total",
      "Total failed queue jobs"
    ),

  queueLatency:
    createHistogram(
      "autocto_queue_latency_ms",
      "Queue job latency",
      "ms"
    ),

  /**
   * Security Metrics
   */

  securityEvents:
    createCounter(
      "autocto_security_events_total",
      "Total security events"
    ),

  policyViolations:
    createCounter(
      "autocto_policy_violations_total",
      "Total policy violations"
    ),

  /**
   * Cost Metrics
   */

  estimatedCostUsd:
    createHistogram(
      "autocto_estimated_cost_usd",
      "Estimated execution cost",
      "usd"
    ),
} as const;

/* =========================================================
 * API Tracking
 * ========================================================= */

export const trackApiRequest =
  (
    method: string,
    route: string,
    statusCode: number,
    durationMs: number
  ): void => {
    metricsRegistry.apiRequests.add(
      1,
      {
        method,

        route,

        status_code:
          statusCode,
      }
    );

    metricsRegistry.apiLatency.record(
      durationMs,
      {
        method,

        route,

        status_code:
          statusCode,
      }
    );

    if (
      statusCode >= 400
    ) {
      metricsRegistry.apiErrors.add(
        1,
        {
          method,

          route,

          status_code:
            statusCode,
        }
      );
    }
  };

/* =========================================================
 * Workflow Tracking
 * ========================================================= */

export const trackWorkflowStarted =
  (
    workflowId: string
  ): void => {
    metricsRegistry.workflowsStarted.add(
      1,
      {
        workflow_id:
          workflowId,
      }
    );
  };

export const trackWorkflowCompleted =
  (
    workflowId: string,
    durationMs: number
  ): void => {
    metricsRegistry.workflowsCompleted.add(
      1,
      {
        workflow_id:
          workflowId,
      }
    );

    metricsRegistry.workflowDuration.record(
      durationMs,
      {
        workflow_id:
          workflowId,
      }
    );
  };

export const trackWorkflowFailed =
  (
    workflowId: string
  ): void => {
    metricsRegistry.workflowsFailed.add(
      1,
      {
        workflow_id:
          workflowId,
      }
    );
  };

/* =========================================================
 * Agent Tracking
 * ========================================================= */

export const trackAgentExecution =
  (
    agentId: string,
    durationMs: number,
    success = true
  ): void => {
    metricsRegistry.agentExecutions.add(
      1,
      {
        agent_id:
          agentId,
      }
    );

    metricsRegistry.agentExecutionDuration.record(
      durationMs,
      {
        agent_id:
          agentId,

        success,
      }
    );

    if (!success) {
      metricsRegistry.agentFailures.add(
        1,
        {
          agent_id:
            agentId,
        }
      );
    }
  };

export const incrementActiveAgents =
  (): void => {
    metricsRegistry.activeAgents.add(
      1
    );
  };

export const decrementActiveAgents =
  (): void => {
    metricsRegistry.activeAgents.add(
      -1
    );
  };

/* =========================================================
 * AI Tracking
 * ========================================================= */

export const trackAiRequest =
  (
    provider: string,
    model: string,
    tokens: number,
    durationMs: number,
    success = true
  ): void => {
    metricsRegistry.aiRequests.add(
      1,
      {
        provider,

        model,
      }
    );

    metricsRegistry.tokenUsage.add(
      tokens,
      {
        provider,

        model,
      }
    );

    metricsRegistry.aiLatency.record(
      durationMs,
      {
        provider,

        model,

        success,
      }
    );

    if (!success) {
      metricsRegistry.aiFailures.add(
        1,
        {
          provider,

          model,
        }
      );
    }
  };

/* =========================================================
 * Deployment Tracking
 * ========================================================= */

export const trackDeploymentStarted =
  (
    environment: string
  ): void => {
    metricsRegistry.deploymentsStarted.add(
      1,
      {
        environment,
      }
    );
  };

export const trackDeploymentCompleted =
  (
    environment: string,
    durationMs: number,
    success = true
  ): void => {
    if (success) {
      metricsRegistry.deploymentsSuccessful.add(
        1,
        {
          environment,
        }
      );
    } else {
      metricsRegistry.deploymentsFailed.add(
        1,
        {
          environment,
        }
      );
    }

    metricsRegistry.deploymentDuration.record(
      durationMs,
      {
        environment,

        success,
      }
    );
  };

/* =========================================================
 * Queue Tracking
 * ========================================================= */

export const trackQueueJob =
  (
    queue: string,
    durationMs: number,
    success = true
  ): void => {
    metricsRegistry.queueJobsProcessed.add(
      1,
      {
        queue,
      }
    );

    metricsRegistry.queueLatency.record(
      durationMs,
      {
        queue,

        success,
      }
    );

    if (!success) {
      metricsRegistry.queueJobsFailed.add(
        1,
        {
          queue,
        }
      );
    }
  };

/* =========================================================
 * Security Tracking
 * ========================================================= */

export const trackSecurityEvent =
  (
    event: string,
    severity:
      | "LOW"
      | "MEDIUM"
      | "HIGH"
      | "CRITICAL"
  ): void => {
    metricsRegistry.securityEvents.add(
      1,
      {
        event,

        severity,
      }
    );
  };

export const trackPolicyViolation =
  (
    policy: string
  ): void => {
    metricsRegistry.policyViolations.add(
      1,
      {
        policy,
      }
    );
  };

/* =========================================================
 * Cost Tracking
 * ========================================================= */

export const trackEstimatedCost =
  (
    amountUsd: number,
    provider?: string
  ): void => {
    metricsRegistry.estimatedCostUsd.record(
      amountUsd,
      {
        provider:
          provider ??
          "unknown",
      }
    );
  };

/* =========================================================
 * Registry Access
 * ========================================================= */

export const getMetricRegistry =
  (): MetricRegistry => {
    return registry;
  };

export default metricsRegistry;