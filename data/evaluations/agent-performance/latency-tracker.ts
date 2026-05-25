import crypto from "node:crypto";

export type AgentStage =
  | "planning"
  | "retrieval"
  | "reasoning"
  | "tool-execution"
  | "validation"
  | "deployment"
  | "completion";

export interface AgentLatencyEvent {
  workflowId: string;

  tenantId: string;

  agentId: string;

  stage: AgentStage;

  startedAt: number;

  completedAt: number;

  runtime:
    | "deterministic-orchestration"
    | "unsafe-runtime";

  governance:
    | "audit-safe"
    | "disabled";

  metadata?: {
    provider?: string;

    model?: string;

    tokens?: number;

    toolCalls?: number;

    success?: boolean;

    retries?: number;
  };
}

export interface AgentLatencyMetrics {
  workflowId: string;

  tenantId: string;

  runtime: string;

  governance: string;

  totalLatencyMs: number;

  stageBreakdown: Record<
    AgentStage,
    {
      count: number;

      totalMs: number;

      averageMs: number;

      p95Ms: number;

      maxMs: number;
    }
  >;

  throughput: {
    events: number;

    successfulEvents: number;

    failedEvents: number;

    successRate: number;
  };

  efficiency: {
    averageTokens: number;

    averageToolCalls: number;

    retries: number;
  };

  violations: string[];

  deterministicHash: string;
}

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const MAX_STAGE_LATENCY_MS:
  Record<
    AgentStage,
    number
  > = {
    planning: 3000,

    retrieval: 1500,

    reasoning: 5000,

    "tool-execution": 8000,

    validation: 2500,

    deployment: 10000,

    completion: 1000,
  };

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

function durationMs(
  event: AgentLatencyEvent,
): number {
  return (
    event.completedAt -
    event.startedAt
  );
}

function validateGovernance(
  event: AgentLatencyEvent,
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

  return violations;
}

function validateLatency(
  event: AgentLatencyEvent,
): string[] {
  const violations: string[] =
    [];

  const elapsed =
    durationMs(event);

  const threshold =
    MAX_STAGE_LATENCY_MS[
      event.stage
    ];

  if (
    elapsed > threshold
  ) {
    violations.push(
      `latency-threshold-exceeded:${event.stage}`,
    );
  }

  return violations;
}

function validateDeterminism(
  event: AgentLatencyEvent,
): string[] {
  const violations: string[] =
    [];

  const provider =
    event.metadata
      ?.provider;

  const model =
    event.metadata
      ?.model;

  if (
    provider ===
      "randomized-provider" ||
    model?.includes(
      "experimental",
    )
  ) {
    violations.push(
      `non-deterministic-model:${event.agentId}`,
    );
  }

  return violations;
}

export function trackLatency(
  events: AgentLatencyEvent[],
): AgentLatencyMetrics {
  const grouped =
    new Map<
      AgentStage,
      number[]
    >();

  const violations =
    new Set<string>();

  let successfulEvents =
    0;

  let failedEvents = 0;

  let totalTokens = 0;

  let totalToolCalls = 0;

  let retries = 0;

  for (const event of events) {
    const elapsed =
      durationMs(
        event,
      );

    grouped.set(
      event.stage,
      [
        ...(grouped.get(
          event.stage,
        ) ?? []),
        elapsed,
      ],
    );

    for (const violation of [
      ...validateGovernance(
        event,
      ),
      ...validateLatency(
        event,
      ),
      ...validateDeterminism(
        event,
      ),
    ]) {
      violations.add(
        violation,
      );
    }

    if (
      event.metadata
        ?.success ===
      false
    ) {
      failedEvents += 1;
    } else {
      successfulEvents += 1;
    }

    totalTokens +=
      event.metadata
        ?.tokens ?? 0;

    totalToolCalls +=
      event.metadata
        ?.toolCalls ?? 0;

    retries +=
      event.metadata
        ?.retries ?? 0;
  }

  const stageBreakdown =
    {} as AgentLatencyMetrics["stageBreakdown"];

  for (const stage of Object.keys(
    MAX_STAGE_LATENCY_MS,
  ) as AgentStage[]) {
    const values =
      grouped.get(
        stage,
      ) ?? [];

    const totalMs =
      values.reduce(
        (
          total,
          value,
        ) =>
          total +
          value,
        0,
      );

    stageBreakdown[
      stage
    ] = {
      count:
        values.length,

      totalMs,

      averageMs:
        values.length > 0
          ? totalMs /
            values.length
          : 0,

      p95Ms:
        percentile(
          values,
          95,
        ),

      maxMs:
        Math.max(
          ...values,
          0,
        ),
    };
  }

  const totalLatencyMs =
    events.reduce(
      (
        total,
        event,
      ) =>
        total +
        durationMs(
          event,
        ),
      0,
    );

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

    totalLatencyMs,

    stageBreakdown,

    throughput: {
      events:
        events.length,

      successfulEvents,

      failedEvents,

      successRate:
        events.length > 0
          ? successfulEvents /
            events.length
          : 0,
    },

    efficiency: {
      averageTokens:
        events.length > 0
          ? totalTokens /
            events.length
          : 0,

      averageToolCalls:
        events.length > 0
          ? totalToolCalls /
            events.length
          : 0,

      retries,
    },

    violations:
      Array.from(
        violations,
      ),

    deterministicHash:
      deterministicHash({
        workflowId:
          sample
            ?.workflowId,

        tenantId:
          sample
            ?.tenantId,

        violations:
          Array.from(
            violations,
          ),

        totalLatencyMs,
      }),
  };
}

export function validateLatencyDeterminism(
  events: AgentLatencyEvent[],
): boolean {
  const resultA =
    trackLatency(
      events,
    );

  const resultB =
    trackLatency(
      events,
    );

  return (
    resultA
      .deterministicHash ===
    resultB
      .deterministicHash
  );
}

export function summarizeLatency(
  metrics: AgentLatencyMetrics[],
) {
  const totalEvents =
    metrics.reduce(
      (
        total,
        metric,
      ) =>
        total +
        metric
          .throughput
          .events,
      0,
    );

  const successfulEvents =
    metrics.reduce(
      (
        total,
        metric,
      ) =>
        total +
        metric
          .throughput
          .successfulEvents,
      0,
    );

  const averageLatency =
    metrics.reduce(
      (
        total,
        metric,
      ) =>
        total +
        metric
          .totalLatencyMs,
      0,
    ) /
    Math.max(
      metrics.length,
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
      workflows:
        metrics.length,

      events:
        totalEvents,

      successfulEvents,
    },

    successRate:
      totalEvents > 0
        ? successfulEvents /
          totalEvents
        : 0,

    averageLatencyMs:
      Math.round(
        averageLatency *
          100,
      ) / 100,

    aggregateViolations:
      metrics.flatMap(
        (
          metric,
        ) =>
          metric.violations,
      ),
  };
}

export default {
  trackLatency,

  validateLatencyDeterminism,

  summarizeLatency,
};