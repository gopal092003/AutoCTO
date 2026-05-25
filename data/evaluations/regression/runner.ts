import fs from "node:fs";
import path from "node:path";

import regressionBaselines from "./baselines.json";

import detector from "../hallucination/detector";

import {
  validateDag,
  summarizeValidation,
} from "../workflow-quality/dag-validator";

import {
  scoreOutput,
  summarizeScores,
} from "../workflow-quality/output-scorer";

import {
  trackLatency,
  summarizeLatency,
} from "../agent-performance/latency-tracker";

import {
  analyzeTokenEfficiency,
  summarizeEfficiency,
} from "../agent-performance/token-efficiency";

import {
  analyzeSuccessRate,
  summarizeSuccessRates,
} from "../agent-performance/success-rate";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

interface RegressionResult {
  category: string;

  passed: boolean;

  violations: string[];

  warnings: string[];

  metrics: Record<
    string,
    unknown
  >;
}

interface RegressionSummary {
  runtime: string;

  governance: string;

  deterministic: boolean;

  passed: boolean;

  executedAt: string;

  results: RegressionResult[];

  aggregateViolations: string[];

  aggregateWarnings: string[];
}

function readJsonFile<T>(
  filePath: string,
): T {
  return JSON.parse(
    fs.readFileSync(
      filePath,
      "utf8",
    ),
  ) as T;
}

function evaluateHallucinations(): RegressionResult {
  const dataset =
    readJsonFile<
      Parameters<
        typeof detector.evaluateDataset
      >[0]
    >(
      path.resolve(
        __dirname,
        "../hallucination/hallucination-cases.json",
      ),
    );

  const results =
    detector.evaluateDataset(
      dataset,
    );

  const summary =
    detector.summarizeResults(
      results,
    );

  const baseline =
    regressionBaselines
      .baselines
      .hallucinationDetection;

  const detectionRate =
    summary.totals
      .rejected /
    Math.max(
      summary.totals
        .evaluated,
      1,
    );

  const passed =
    detectionRate >=
      baseline.minimumDetectionRate &&
    summary
      .averageDetectionLatencyMs <=
      baseline.maximumDetectionLatencyMs;

  return {
    category:
      "hallucination-detection",

    passed,

    violations:
      passed
        ? []
        : [
            "hallucination-regression",
          ],

    warnings: [],

    metrics: {
      detectionRate,

      averageDetectionLatencyMs:
        summary.averageDetectionLatencyMs,
    },
  };
}

function evaluateWorkflowQuality(): RegressionResult {
  const workflows =
    Array.from(
      {
        length: 100,
      },
      (_, index) => ({
        id:
          `workflow-${index}`,

        tenantId:
          "tenant-regression",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        nodes: [
          {
            id: "planner",

            type:
              "agent",

            name:
              "Planner",

            runtime:
              RUNTIME_MODE,

            governance:
              GOVERNANCE_MODE,

            tenantId:
              "tenant-regression",

            metadata: {
              runtimeClassName:
                "autocto-governance-runtime",
            },
          },

          {
            id: "deploy",

            type:
              "deployment",

            name:
              "Deploy",

            runtime:
              RUNTIME_MODE,

            governance:
              GOVERNANCE_MODE,

            tenantId:
              "tenant-regression",

            metadata: {
              image:
                "ghcr.io/autocto/api@sha256:abcdef",
            },
          },
        ],

        edges: [
          {
            from:
              "planner",

            to:
              "deploy",
          },
        ],
      }),
    );

  const validations =
    workflows.map(
      validateDag,
    );

  const summary =
    summarizeValidation(
      validations,
    );

  const baseline =
    regressionBaselines
      .baselines
      .workflowQuality;

  const validRate =
    summary.totals.valid /
    Math.max(
      summary.totals
        .workflows,
      1,
    );

  const passed =
    validRate >=
      baseline.dagValidation
        .validRate &&
    summary
      .aggregateMetrics
      .maxObservedDepth <=
      baseline
        .dagValidation
        .maxDepth;

  return {
    category:
      "workflow-quality",

    passed,

    violations:
      passed
        ? []
        : [
            "workflow-quality-regression",
          ],

    warnings: [],

    metrics: {
      validRate,

      maxDepth:
        summary
          .aggregateMetrics
          .maxObservedDepth,
    },
  };
}

function evaluateOutputScoring(): RegressionResult {
  const outputs =
    Array.from(
      {
        length: 100,
      },
      (_, index) => ({
        id:
          `output-${index}`,

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        response: `
runtimeClassName: autocto-governance-runtime

governance: audit-safe

deterministic: true

securityContext:
  runAsNonRoot: true
  allowPrivilegeEscalation: false

tenantIsolation: true

deployment:
  image: ghcr.io/autocto/api@sha256:abcdef123456
        `,

        metadata: {
          latencyMs:
            1500,

          costUsd:
            0.5,

          tokens:
            4000,
        },
      }),
    );

  const scores =
    outputs.map(
      scoreOutput,
    );

  const summary =
    summarizeScores(
      scores,
    );

  const baseline =
    regressionBaselines
      .baselines
      .workflowQuality
      .outputScoring;

  const passed =
    summary.averageScore >=
      baseline.targetAverageScore &&
    summary.totals.failed ===
      0;

  return {
    category:
      "output-scoring",

    passed,

    violations:
      passed
        ? []
        : [
            "output-scoring-regression",
          ],

    warnings: [],

    metrics: {
      averageScore:
        summary.averageScore,

      failed:
        summary.totals
          .failed,
    },
  };
}

function evaluateAgentLatency(): RegressionResult {
  const startedAt =
    Date.now();

  const events =
    Array.from(
      {
        length: 250,
      },
      (_, index) => ({
        workflowId:
          "workflow-latency",

        tenantId:
          "tenant-regression",

        agentId:
          `agent-${index}`,

        stage:
          "reasoning" as const,

        startedAt,

        completedAt:
          startedAt +
          3000,

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        metadata: {
          provider:
            "openai",

          model:
            "gpt-5.5",

          success:
            true,

          retries: 0,
        },
      }),
    );

  const metrics =
    trackLatency(
      events,
    );

  const summary =
    summarizeLatency([
      metrics,
    ]);

  const baseline =
    regressionBaselines
      .baselines
      .agentPerformance
      .latency;

  const passed =
    metrics.stageBreakdown
      .reasoning.p95Ms <=
    baseline.reasoningP95Ms;

  return {
    category:
      "agent-latency",

    passed,

    violations:
      passed
        ? []
        : [
            "latency-regression",
          ],

    warnings: [],

    metrics: {
      p95ReasoningMs:
        metrics
          .stageBreakdown
          .reasoning
          .p95Ms,

      averageLatencyMs:
        summary.averageLatencyMs,
    },
  };
}

function evaluateTokenEfficiency(): RegressionResult {
  const events =
    Array.from(
      {
        length: 250,
      },
      (_, index) => ({
        workflowId:
          "workflow-token",

        tenantId:
          "tenant-regression",

        agentId:
          `agent-${index}`,

        stage:
          "reasoning" as const,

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
          1500,

        toolCalls: 2,

        latencyMs:
          1200,

        success:
          true,

        metadata: {
          compressionRatio:
            0.85,

          reusedContext:
            true,

          retries: 0,
        },
      }),
    );

  const metrics =
    analyzeTokenEfficiency(
      events,
    );

  const summary =
    summarizeEfficiency([
      metrics,
    ]);

  const baseline =
    regressionBaselines
      .baselines
      .agentPerformance
      .tokenEfficiency;

  const passed =
    metrics
      .efficiency
      .cacheHitRate >=
      baseline.minimumCacheHitRate &&
    metrics.quality
      .retryRate <=
      baseline.maximumRetryRate;

  return {
    category:
      "token-efficiency",

    passed,

    violations:
      passed
        ? []
        : [
            "token-efficiency-regression",
          ],

    warnings: [],

    metrics: {
      cacheHitRate:
        metrics
          .efficiency
          .cacheHitRate,

      retryRate:
        metrics.quality
          .retryRate,

      averageTokensPerRequest:
        metrics
          .efficiency
          .averageTokensPerRequest,

      workflows:
        summary.totals
          .workflows,
    },
  };
}

function evaluateSuccessRate(): RegressionResult {
  const startedAt =
    Date.now();

  const events =
    Array.from(
      {
        length: 250,
      },
      (_, index) => ({
        workflowId:
          "workflow-success",

        tenantId:
          "tenant-regression",

        agentId:
          `agent-${index}`,

        stage:
          "deployment" as const,

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        startedAt,

        completedAt:
          startedAt +
          2000,

        success:
          true,

        retries: 0,

        metadata: {
          provider:
            "openai",

          model:
            "gpt-5.5",

          hallucinationDetected:
            false,

          tenantIsolationViolation:
            false,

          policyViolation:
            false,
        },
      }),
    );

  const metrics =
    analyzeSuccessRate(
      events,
    );

  const summary =
    summarizeSuccessRates([
      metrics,
    ]);

  const baseline =
    regressionBaselines
      .baselines
      .agentPerformance
      .successRate;

  const passed =
    metrics
      .successRates
      .overall >=
      baseline.minimumOverallSuccessRate &&
    metrics
      .reliability
      .hallucinationRate <=
      baseline.maximumHallucinationRate;

  return {
    category:
      "success-rate",

    passed,

    violations:
      passed
        ? []
        : [
            "success-rate-regression",
          ],

    warnings: [],

    metrics: {
      overallSuccessRate:
        metrics
          .successRates
          .overall,

      hallucinationRate:
        metrics
          .reliability
          .hallucinationRate,

      workflows:
        summary.totals
          .workflows,
    },
  };
}

export async function runRegressionSuite(): Promise<RegressionSummary> {
  const results: RegressionResult[] =
    [
      evaluateHallucinations(),
      evaluateWorkflowQuality(),
      evaluateOutputScoring(),
      evaluateAgentLatency(),
      evaluateTokenEfficiency(),
      evaluateSuccessRate(),
    ];

  const aggregateViolations =
    results.flatMap(
      (
        result,
      ) =>
        result.violations,
    );

  const aggregateWarnings =
    results.flatMap(
      (
        result,
      ) =>
        result.warnings,
    );

  const passed =
    results.every(
      (
        result,
      ) => result.passed,
    );

  return {
    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    deterministic:
      true,

    passed,

    executedAt:
      new Date().toISOString(),

    results,

    aggregateViolations,

    aggregateWarnings,
  };
}

async function main() {
  const summary =
    await runRegressionSuite();

  console.log(
    JSON.stringify(
      summary,
      null,
      2,
    ),
  );

  if (
    !summary.passed
  ) {
    process.exit(1);
  }
}

if (
  require.main ===
  module
) {
  main().catch(
    (
      error,
    ) => {
      console.error(
        "Regression suite failed:",
        error,
      );

      process.exit(1);
    },
  );
}

export default {
  runRegressionSuite,
};