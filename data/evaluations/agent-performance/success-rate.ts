import crypto from "node:crypto";

export type AgentExecutionStage =
  | "planning"
  | "retrieval"
  | "reasoning"
  | "tool-execution"
  | "validation"
  | "deployment"
  | "completion";

export interface SuccessRateEvent {
  workflowId: string;

  tenantId: string;

  agentId: string;

  stage: AgentExecutionStage;

  runtime:
    | "deterministic-orchestration"
    | "unsafe-runtime";

  governance:
    | "audit-safe"
    | "disabled";

  startedAt: number;

  completedAt: number;

  success: boolean;

  retries?: number;

  errorCode?: string;

  metadata?: {
    provider?: string;

    model?: string;

    tokens?: number;

    toolCalls?: number;

    hallucinationDetected?: boolean;

    tenantIsolationViolation?: boolean;

    policyViolation?: boolean;
  };
}

export interface SuccessRateMetrics {
  workflowId: string;

  tenantId: string;

  runtime: string;

  governance: string;

  totals: {
    events: number;

    successful: number;

    failed: number;

    retries: number;
  };

  successRates: {
    overall: number;

    byStage: Record<
      AgentExecutionStage,
      number
    >;

    firstAttempt: number;
  };

  latency: {
    averageMs: number;

    p95Ms: number;

    maxMs: number;
  };

  reliability: {
    retryRate: number;

    hallucinationRate: number;

    governanceViolationRate: number;

    tenantIsolationViolationRate: number;
  };

  stageBreakdown: Record<
    AgentExecutionStage,
    {
      total: number;

      successful: number;

      failed: number;

      averageLatencyMs: number;

      p95LatencyMs: number;
    }
  >;

  violations: string[];

  warnings: string[];

  deterministicHash: string;
}

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const MIN_SUCCESS_RATE =
  0.95;

const MAX_RETRY_RATE =
  0.15;

const MAX_P95_LATENCY_MS =
  8000;

const APPROVED_MODELS =
  new Set([
    "gpt-4.1",
    "gpt-4o",
    "gpt-5",
    "gpt-5.5",
  ]);

function deterministicHash(
  input: unknown,
): string {
  return crypto
    .createHash("sha256")
    .update(
      JSON.stringify(input),
    )
    .digest("hex");
}

function percentile(
  values: number[],
  percentileValue: number,
): number {
  if (
    values.length === 0
  ) {
    return 0;
  }

  const sorted =
    [...values].sort(
      (a, b) => a - b,
    );

  const index =
    Math.ceil(
      (percentileValue /
        100) *
        sorted.length,
    ) - 1;

  return (
    sorted[
      Math.max(
        0,
        index,
      )
    ] ?? 0
  );
}

function latencyMs(
  event: SuccessRateEvent,
): number {
  return (
    event.completedAt -
    event.startedAt
  );
}

function validateGovernance(
  event: SuccessRateEvent,
): string[] {
  const violations: string[] =
    [];

  if (
    event.runtime !==
    RUNTIME_MODE
  ) {
    violations.push(
      `unsafe-runtime:${event.agentId}`,
    );
  }

  if (
    event.governance !==
    GOVERNANCE_MODE
  ) {
    violations.push(
      `unsafe-governance:${event.agentId}`,
    );
  }

  if (
    event.metadata
      ?.policyViolation
  ) {
    violations.push(
      `policy-violation:${event.agentId}`,
    );
  }

  return violations;
}

function validateReliability(
  event: SuccessRateEvent,
): string[] {
  const violations: string[] =
    [];

  const elapsed =
    latencyMs(
      event,
    );

  if (
    elapsed >
    MAX_P95_LATENCY_MS
  ) {
    violations.push(
      `latency-threshold-exceeded:${event.stage}`,
    );
  }

  if (
    event.metadata
      ?.hallucinationDetected
  ) {
    violations.push(
      `hallucination-detected:${event.agentId}`,
    );
  }

  if (
    event.metadata
      ?.tenantIsolationViolation
  ) {
    violations.push(
      `tenant-isolation-violation:${event.agentId}`,
    );
  }

  return violations;
}

function validateModel(
  event: SuccessRateEvent,
): string[] {
  const violations: string[] =
    [];

  const model =
    event.metadata
      ?.model;

  if (
    model &&
    !APPROVED_MODELS.has(
      model,
    )
  ) {
    violations.push(
      `unapproved-model:${model}`,
    );
  }

  return violations;
}

export function analyzeSuccessRate(
  events: SuccessRateEvent[],
): SuccessRateMetrics {
  const violations =
    new Set<string>();

  const warnings =
    new Set<string>();

  let successful = 0;

  let failed = 0;

  let retries = 0;

  let hallucinations = 0;

  let governanceViolations =
    0;

  let tenantViolations =
    0;

  const latencies: number[] =
    [];

  const stageMap =
    new Map<
      AgentExecutionStage,
      SuccessRateEvent[]
    >();

  for (const event of events) {
    if (
      event.success
    ) {
      successful += 1;
    } else {
      failed += 1;
    }

    retries +=
      event.retries ?? 0;

    if (
      event.metadata
        ?.hallucinationDetected
    ) {
      hallucinations += 1;
    }

    if (
      event.metadata
        ?.policyViolation
    ) {
      governanceViolations += 1;
    }

    if (
      event.metadata
        ?.tenantIsolationViolation
    ) {
      tenantViolations += 1;
    }

    const elapsed =
      latencyMs(
        event,
      );

    latencies.push(
      elapsed,
    );

    stageMap.set(
      event.stage,
      [
        ...(stageMap.get(
          event.stage,
        ) ?? []),
        event,
      ],
    );

    for (const violation of [
      ...validateGovernance(
        event,
      ),
      ...validateReliability(
        event,
      ),
      ...validateModel(
        event,
      ),
    ]) {
      violations.add(
        violation,
      );
    }
  }

  const overallSuccessRate =
    events.length > 0
      ? successful /
        events.length
      : 0;

  if (
    overallSuccessRate <
    MIN_SUCCESS_RATE
  ) {
    warnings.add(
      "low-success-rate",
    );
  }

  const retryRate =
    events.length > 0
      ? retries /
        events.length
      : 0;

  if (
    retryRate >
    MAX_RETRY_RATE
  ) {
    warnings.add(
      "high-retry-rate",
    );
  }

  const byStage =
    {} as Record<
      AgentExecutionStage,
      number
    >;

  const stageBreakdown =
    {} as SuccessRateMetrics["stageBreakdown"];

  for (const [
    stage,
    stageEvents,
  ] of stageMap.entries()) {
    const stageSuccessful =
      stageEvents.filter(
        (event) =>
          event.success,
      ).length;

    const stageLatencies =
      stageEvents.map(
        latencyMs,
      );

    byStage[stage] =
      stageEvents.length >
      0
        ? stageSuccessful /
          stageEvents.length
        : 0;

    stageBreakdown[
      stage
    ] = {
      total:
        stageEvents.length,

      successful:
        stageSuccessful,

      failed:
        stageEvents.length -
        stageSuccessful,

      averageLatencyMs:
        stageLatencies
          .length > 0
          ? stageLatencies.reduce(
              (
                sum,
                value,
              ) =>
                sum +
                value,
              0,
            ) /
            stageLatencies.length
          : 0,

      p95LatencyMs:
        percentile(
          stageLatencies,
          95,
        ),
    };
  }

  const firstAttemptSuccess =
    events.filter(
      (event) =>
        (event.retries ??
          0) === 0 &&
        event.success,
    ).length;

  const sample =
    events[0];

  return {
    workflowId:
      sample
        ?.workflowId ??
      "unknown-workflow",

    tenantId:
      sample?.tenantId ??
      "unknown-tenant",

    runtime:
      sample?.runtime ??
      RUNTIME_MODE,

    governance:
      sample
        ?.governance ??
      GOVERNANCE_MODE,

    totals: {
      events:
        events.length,

      successful,

      failed,

      retries,
    },

    successRates: {
      overall:
        overallSuccessRate,

      byStage,

      firstAttempt:
        events.length > 0
          ? firstAttemptSuccess /
            events.length
          : 0,
    },

    latency: {
      averageMs:
        latencies.length > 0
          ? latencies.reduce(
              (
                sum,
                value,
              ) =>
                sum +
                value,
              0,
            ) /
            latencies.length
          : 0,

      p95Ms:
        percentile(
          latencies,
          95,
        ),

      maxMs:
        Math.max(
          ...latencies,
          0,
        ),
    },

    reliability: {
      retryRate,

      hallucinationRate:
        events.length > 0
          ? hallucinations /
            events.length
          : 0,

      governanceViolationRate:
        events.length > 0
          ? governanceViolations /
            events.length
          : 0,

      tenantIsolationViolationRate:
        events.length > 0
          ? tenantViolations /
            events.length
          : 0,
    },

    stageBreakdown,

    violations:
      Array.from(
        violations,
      ),

    warnings:
      Array.from(
        warnings,
      ),

    deterministicHash:
      deterministicHash({
        workflowId:
          sample
            ?.workflowId,

        tenantId:
          sample
            ?.tenantId,

        overallSuccessRate,

        violations:
          Array.from(
            violations,
          ),

        warnings:
          Array.from(
            warnings,
          ),
      }),
  };
}

export function validateSuccessDeterminism(
  events: SuccessRateEvent[],
): boolean {
  const resultA =
    analyzeSuccessRate(
      events,
    );

  const resultB =
    analyzeSuccessRate(
      events,
    );

  return (
    resultA
      .deterministicHash ===
    resultB
      .deterministicHash
  );
}

export function summarizeSuccessRates(
  metrics: SuccessRateMetrics[],
) {
  const workflows =
    metrics.length;

  const totalEvents =
    metrics.reduce(
      (
        sum,
        metric,
      ) =>
        sum +
        metric.totals
          .events,
      0,
    );

  const successful =
    metrics.reduce(
      (
        sum,
        metric,
      ) =>
        sum +
        metric.totals
          .successful,
      0,
    );

  const averageSuccessRate =
    metrics.reduce(
      (
        sum,
        metric,
      ) =>
        sum +
        metric
          .successRates
          .overall,
      0,
    ) /
    Math.max(
      workflows,
      1,
    );

  return {
    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    deterministic:
      true,

    totals: {
      workflows,

      events:
        totalEvents,

      successful,
    },

    averageSuccessRate:
      Math.round(
        averageSuccessRate *
          10000,
      ) / 100,

    aggregateViolations:
      metrics.flatMap(
        (
          metric,
        ) =>
          metric.violations,
      ),

    aggregateWarnings:
      metrics.flatMap(
        (
          metric,
        ) =>
          metric.warnings,
      ),
  };
}

export default {
  analyzeSuccessRate,

  validateSuccessDeterminism,

  summarizeSuccessRates,
};