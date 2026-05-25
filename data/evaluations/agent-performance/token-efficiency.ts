import crypto from "node:crypto";

export interface TokenEfficiencyEvent {
  workflowId: string;

  tenantId: string;

  agentId: string;

  stage:
    | "planning"
    | "retrieval"
    | "reasoning"
    | "tool-execution"
    | "validation"
    | "deployment";

  runtime:
    | "deterministic-orchestration"
    | "unsafe-runtime";

  governance:
    | "audit-safe"
    | "disabled";

  model: string;

  provider: string;

  inputTokens: number;

  outputTokens: number;

  cachedTokens?: number;

  toolCalls?: number;

  latencyMs?: number;

  success: boolean;

  metadata?: {
    compressionRatio?: number;

    reusedContext?: boolean;

    hallucinationDetected?: boolean;

    retries?: number;
  };
}

export interface TokenEfficiencyMetrics {
  workflowId: string;

  tenantId: string;

  runtime: string;

  governance: string;

  totals: {
    events: number;

    inputTokens: number;

    outputTokens: number;

    cachedTokens: number;

    effectiveTokens: number;
  };

  efficiency: {
    cacheHitRate: number;

    compressionEfficiency: number;

    averageTokensPerRequest: number;

    averageOutputRatio: number;

    averageLatencyPer1kTokens: number;

    toolCallEfficiency: number;
  };

  quality: {
    successRate: number;

    hallucinationRate: number;

    retryRate: number;
  };

  stageBreakdown: Record<
    string,
    {
      requests: number;

      totalTokens: number;

      averageTokens: number;

      p95Tokens: number;

      averageLatencyMs: number;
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

const MAX_TOKENS_PER_REQUEST =
  120_000;

const MAX_LATENCY_PER_1K_TOKENS =
  2500;

const MAX_RETRY_RATE =
  0.15;

const KNOWN_APPROVED_MODELS =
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
        index,
        0,
      )
    ] ?? 0
  );
}

function validateGovernance(
  event: TokenEfficiencyEvent,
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
    !KNOWN_APPROVED_MODELS.has(
      event.model,
    )
  ) {
    violations.push(
      `unapproved-model:${event.model}`,
    );
  }

  return violations;
}

function validateTokenUsage(
  event: TokenEfficiencyEvent,
): string[] {
  const violations: string[] =
    [];

  const totalTokens =
    event.inputTokens +
    event.outputTokens;

  if (
    totalTokens >
    MAX_TOKENS_PER_REQUEST
  ) {
    violations.push(
      `token-limit-exceeded:${event.agentId}`,
    );
  }

  const latency =
    event.latencyMs ?? 0;

  const per1k =
    totalTokens > 0
      ? latency /
        (totalTokens /
          1000)
      : 0;

  if (
    per1k >
    MAX_LATENCY_PER_1K_TOKENS
  ) {
    violations.push(
      `inefficient-token-latency:${event.agentId}`,
    );
  }

  return violations;
}

function validateHallucinations(
  event: TokenEfficiencyEvent,
): string[] {
  const violations: string[] =
    [];

  if (
    event.metadata
      ?.hallucinationDetected
  ) {
    violations.push(
      `hallucination-detected:${event.agentId}`,
    );
  }

  return violations;
}

function validateCompression(
  event: TokenEfficiencyEvent,
): string[] {
  const warnings: string[] =
    [];

  const ratio =
    event.metadata
      ?.compressionRatio;

  if (
    ratio !== undefined &&
    ratio < 0.2
  ) {
    warnings.push(
      `low-compression-efficiency:${event.agentId}`,
    );
  }

  return warnings;
}

export function analyzeTokenEfficiency(
  events: TokenEfficiencyEvent[],
): TokenEfficiencyMetrics {
  const violations =
    new Set<string>();

  const warnings =
    new Set<string>();

  let inputTokens = 0;

  let outputTokens = 0;

  let cachedTokens = 0;

  let successful = 0;

  let hallucinations = 0;

  let retries = 0;

  let totalLatency = 0;

  let totalToolCalls = 0;

  const stageBuckets =
    new Map<
      string,
      number[]
    >();

  const stageLatency =
    new Map<
      string,
      number[]
    >();

  for (const event of events) {
    inputTokens +=
      event.inputTokens;

    outputTokens +=
      event.outputTokens;

    cachedTokens +=
      event.cachedTokens ??
      0;

    totalLatency +=
      event.latencyMs ?? 0;

    totalToolCalls +=
      event.toolCalls ?? 0;

    if (
      event.success
    ) {
      successful += 1;
    }

    if (
      event.metadata
        ?.hallucinationDetected
    ) {
      hallucinations += 1;
    }

    retries +=
      event.metadata
        ?.retries ?? 0;

    const totalTokens =
      event.inputTokens +
      event.outputTokens;

    stageBuckets.set(
      event.stage,
      [
        ...(stageBuckets.get(
          event.stage,
        ) ?? []),
        totalTokens,
      ],
    );

    stageLatency.set(
      event.stage,
      [
        ...(stageLatency.get(
          event.stage,
        ) ?? []),
        event.latencyMs ??
          0,
      ],
    );

    for (const violation of [
      ...validateGovernance(
        event,
      ),
      ...validateTokenUsage(
        event,
      ),
      ...validateHallucinations(
        event,
      ),
    ]) {
      violations.add(
        violation,
      );
    }

    for (const warning of validateCompression(
      event,
    )) {
      warnings.add(
        warning,
      );
    }
  }

  const stageBreakdown:
    TokenEfficiencyMetrics["stageBreakdown"] =
      {};

  for (const [
    stage,
    tokenValues,
  ] of stageBuckets.entries()) {
    const latencyValues =
      stageLatency.get(
        stage,
      ) ?? [];

    const total =
      tokenValues.reduce(
        (
          sum,
          value,
        ) =>
          sum + value,
        0,
      );

    stageBreakdown[
      stage
    ] = {
      requests:
        tokenValues.length,

      totalTokens:
        total,

      averageTokens:
        tokenValues.length >
        0
          ? total /
            tokenValues.length
          : 0,

      p95Tokens:
        percentile(
          tokenValues,
          95,
        ),

      averageLatencyMs:
        latencyValues.length >
        0
          ? latencyValues.reduce(
              (
                sum,
                value,
              ) =>
                sum +
                value,
              0,
            ) /
            latencyValues.length
          : 0,
    };
  }

  const effectiveTokens =
    inputTokens +
    outputTokens -
    cachedTokens;

  const cacheHitRate =
    inputTokens > 0
      ? cachedTokens /
        inputTokens
      : 0;

  const compressionValues =
    events
      .map(
        (event) =>
          event.metadata
            ?.compressionRatio,
      )
      .filter(
        (
          value,
        ): value is number =>
          typeof value ===
          "number",
      );

  const compressionEfficiency =
    compressionValues.length >
    0
      ? compressionValues.reduce(
          (
            sum,
            value,
          ) =>
            sum + value,
          0,
        ) /
        compressionValues.length
      : 1;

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

      inputTokens,

      outputTokens,

      cachedTokens,

      effectiveTokens,
    },

    efficiency: {
      cacheHitRate,

      compressionEfficiency,

      averageTokensPerRequest:
        events.length > 0
          ? effectiveTokens /
            events.length
          : 0,

      averageOutputRatio:
        inputTokens > 0
          ? outputTokens /
            inputTokens
          : 0,

      averageLatencyPer1kTokens:
        effectiveTokens > 0
          ? totalLatency /
            (effectiveTokens /
              1000)
          : 0,

      toolCallEfficiency:
        totalToolCalls > 0
          ? effectiveTokens /
            totalToolCalls
          : effectiveTokens,
    },

    quality: {
      successRate:
        events.length > 0
          ? successful /
            events.length
          : 0,

      hallucinationRate:
        events.length > 0
          ? hallucinations /
            events.length
          : 0,

      retryRate,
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

        effectiveTokens,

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

export function validateEfficiencyDeterminism(
  events: TokenEfficiencyEvent[],
): boolean {
  const resultA =
    analyzeTokenEfficiency(
      events,
    );

  const resultB =
    analyzeTokenEfficiency(
      events,
    );

  return (
    resultA
      .deterministicHash ===
    resultB
      .deterministicHash
  );
}

export function summarizeEfficiency(
  metrics: TokenEfficiencyMetrics[],
) {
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

  const effectiveTokens =
    metrics.reduce(
      (
        sum,
        metric,
      ) =>
        sum +
        metric.totals
          .effectiveTokens,
      0,
    );

  const averageCacheHitRate =
    metrics.reduce(
      (
        sum,
        metric,
      ) =>
        sum +
        metric
          .efficiency
          .cacheHitRate,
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

      effectiveTokens,
    },

    averageCacheHitRate:
      Math.round(
        averageCacheHitRate *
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
  analyzeTokenEfficiency,

  validateEfficiencyDeterminism,

  summarizeEfficiency,
};