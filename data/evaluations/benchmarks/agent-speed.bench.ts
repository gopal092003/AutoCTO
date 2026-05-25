import {
  bench,
  describe,
} from "vitest";

import {
  analyzeSuccessRate,
} from "../agent-performance/success-rate";

import {
  analyzeTokenEfficiency,
} from "../agent-performance/token-efficiency";

import {
  trackLatency,
} from "../agent-performance/latency-tracker";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

function now() {
  return Date.now();
}

function buildLatencyEvents(
  count: number,
) {
  const started =
    now();

  return Array.from(
    {
      length: count,
    },
    (_, index) => ({
      workflowId:
        "workflow-benchmark",

      tenantId:
        "tenant-benchmark",

      agentId:
        `agent-${index}`,

      stage:
        index % 2 === 0
          ? "reasoning"
          : "tool-execution",

      runtime:
        RUNTIME_MODE,

      governance:
        GOVERNANCE_MODE,

      startedAt:
        started,

      completedAt:
        started +
        500 +
        (index % 50),

      metadata: {
        provider:
          "openai",

        model:
          "gpt-5.5",

        tokens:
          2500,

        toolCalls:
          2,

        success:
          true,

        retries: 0,
      },
    }),
  );
}

function buildTokenEvents(
  count: number,
) {
  return Array.from(
    {
      length: count,
    },
    (_, index) => ({
      workflowId:
        "workflow-benchmark",

      tenantId:
        "tenant-benchmark",

      agentId:
        `agent-${index}`,

      stage:
        index % 3 === 0
          ? "planning"
          : "reasoning",

      runtime:
        RUNTIME_MODE,

      governance:
        GOVERNANCE_MODE,

      provider:
        "openai",

      model:
        "gpt-5.5",

      inputTokens:
        4000,

      outputTokens:
        1200,

      cachedTokens:
        1000,

      toolCalls:
        3,

      latencyMs:
        1500,

      success:
        true,

      metadata: {
        compressionRatio:
          0.82,

        reusedContext:
          true,

        retries: 0,
      },
    }),
  );
}

function buildSuccessEvents(
  count: number,
) {
  const started =
    now();

  return Array.from(
    {
      length: count,
    },
    (_, index) => ({
      workflowId:
        "workflow-benchmark",

      tenantId:
        "tenant-benchmark",

      agentId:
        `agent-${index}`,

      stage:
        index % 2 === 0
          ? "validation"
          : "deployment",

      runtime:
        RUNTIME_MODE,

      governance:
        GOVERNANCE_MODE,

      startedAt:
        started,

      completedAt:
        started +
        750 +
        (index % 25),

      success:
        true,

      retries: 0,

      metadata: {
        provider:
          "openai",

        model:
          "gpt-5.5",

        tokens:
          5000,

        toolCalls:
          1,

        hallucinationDetected:
          false,

        tenantIsolationViolation:
          false,

        policyViolation:
          false,
      },
    }),
  );
}

describe(
  "AutoCTO Agent Benchmark Suite",
  () => {
    const latencyEvents =
      buildLatencyEvents(
        10000,
      );

    const tokenEvents =
      buildTokenEvents(
        10000,
      );

    const successEvents =
      buildSuccessEvents(
        10000,
      );

    bench(
      "trackLatency handles 10k governed events",
      () => {
        const result =
          trackLatency(
            latencyEvents,
          );

        if (
          result.runtime !==
          RUNTIME_MODE
        ) {
          throw new Error(
            "Unexpected runtime",
          );
        }

        if (
          result.governance !==
          GOVERNANCE_MODE
        ) {
          throw new Error(
            "Unexpected governance mode",
          );
        }

        if (
          result.violations
            .length > 0
        ) {
          throw new Error(
            "Latency benchmark produced governance violations",
          );
        }
      },
      {
        time: 5000,

        iterations: 20,
      },
    );

    bench(
      "analyzeTokenEfficiency handles 10k token events",
      () => {
        const result =
          analyzeTokenEfficiency(
            tokenEvents,
          );

        if (
          result.runtime !==
          RUNTIME_MODE
        ) {
          throw new Error(
            "Unexpected runtime",
          );
        }

        if (
          result.violations
            .length > 0
        ) {
          throw new Error(
            "Token benchmark produced governance violations",
          );
        }

        if (
          result.quality
            .successRate < 1
        ) {
          throw new Error(
            "Unexpected token success degradation",
          );
        }
      },
      {
        time: 5000,

        iterations: 20,
      },
    );

    bench(
      "analyzeSuccessRate handles 10k execution events",
      () => {
        const result =
          analyzeSuccessRate(
            successEvents,
          );

        if (
          result.runtime !==
          RUNTIME_MODE
        ) {
          throw new Error(
            "Unexpected runtime",
          );
        }

        if (
          result.successRates
            .overall < 1
        ) {
          throw new Error(
            "Unexpected success rate degradation",
          );
        }

        if (
          result.violations
            .length > 0
        ) {
          throw new Error(
            "Success benchmark produced governance violations",
          );
        }
      },
      {
        time: 5000,

        iterations: 20,
      },
    );

    bench(
      "combined governed evaluation pipeline",
      () => {
        const latency =
          trackLatency(
            latencyEvents,
          );

        const efficiency =
          analyzeTokenEfficiency(
            tokenEvents,
          );

        const success =
          analyzeSuccessRate(
            successEvents,
          );

        const hashes = [
          latency
            .deterministicHash,

          efficiency
            .deterministicHash,

          success
            .deterministicHash,
        ];

        if (
          hashes.some(
            (
              hash,
            ) => !hash,
          )
        ) {
          throw new Error(
            "Missing deterministic hash",
          );
        }

        if (
          latency.violations
            .length > 0 ||
          efficiency
            .violations
            .length > 0 ||
          success.violations
            .length > 0
        ) {
          throw new Error(
            "Governance violations detected during combined benchmark",
          );
        }
      },
      {
        time: 8000,

        iterations: 10,
      },
    );
  },
);