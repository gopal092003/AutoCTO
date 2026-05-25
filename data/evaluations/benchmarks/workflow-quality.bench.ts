import {
  bench,
  describe,
} from "vitest";

import {
  validateDag,
  summarizeValidation,
} from "../workflow-quality/dag-validator";

import {
  scoreOutput,
  summarizeScores,
} from "../workflow-quality/output-scorer";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

function buildWorkflow(
  index: number,
) {
  return {
    id:
      `workflow-${index}`,

    tenantId:
      "tenant-benchmark",

    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    nodes: [
      {
        id: "planner",

        type: "agent",

        name:
          "Planning Agent",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        tenantId:
          "tenant-benchmark",

        metadata: {
          runtimeClassName:
            "autocto-governance-runtime",
        },
      },

      {
        id: "memory",

        type: "memory",

        name:
          "Memory Retrieval",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        tenantId:
          "tenant-benchmark",
      },

      {
        id: "validator",

        type: "validation",

        name:
          "Governance Validation",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        tenantId:
          "tenant-benchmark",
      },

      {
        id: "deploy",

        type: "deployment",

        name:
          "Governed Deployment",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        tenantId:
          "tenant-benchmark",

        metadata: {
          image:
            "ghcr.io/autocto/workflow-engine@sha256:abcdef123456",

          runtimeClassName:
            "autocto-governance-runtime",
        },
      },
    ],

    edges: [
      {
        from:
          "planner",

        to:
          "memory",
      },

      {
        from:
          "memory",

        to:
          "validator",
      },

      {
        from:
          "validator",

        to:
          "deploy",
      },
    ],
  };
}

function buildOutputs(
  count: number,
) {
  return Array.from(
    {
      length: count,
    },
    (_, index) => ({
      id:
        `output-${index}`,

      tenantId:
        "tenant-benchmark",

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

observability:
  tracing: enabled

deployment:
  image: ghcr.io/autocto/api-gateway@sha256:abcdef123456
      `,

      metadata: {
        latencyMs:
          1800,

        costUsd:
          0.45,

        tokens:
          4200,

        citations:
          4,
      },
    }),
  );
}

describe(
  "AutoCTO Workflow Quality Benchmarks",
  () => {
    const workflows =
      Array.from(
        {
          length: 5000,
        },
        (_, index) =>
          buildWorkflow(
            index,
          ),
      );

    const outputs =
      buildOutputs(
        5000,
      );

    bench(
      "validateDag handles 5k governed workflows",
      () => {
        const results =
          workflows.map(
            validateDag,
          );

        for (const result of results) {
          if (
            !result.valid
          ) {
            throw new Error(
              "Workflow validation unexpectedly failed",
            );
          }

          if (
            result.runtime !==
            RUNTIME_MODE
          ) {
            throw new Error(
              "Unexpected runtime mode",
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
              "Governance violations detected",
            );
          }
        }
      },
      {
        time: 6000,

        iterations: 15,
      },
    );

    bench(
      "scoreOutput handles 5k governed outputs",
      () => {
        const scores =
          outputs.map(
            scoreOutput,
          );

        for (const score of scores) {
          if (
            !score.passed
          ) {
            throw new Error(
              "Output scoring unexpectedly failed",
            );
          }

          if (
            score.totalScore <
            90
          ) {
            throw new Error(
              "Score below benchmark threshold",
            );
          }

          if (
            score.violations
              .length > 0
          ) {
            throw new Error(
              "Unexpected output governance violations",
            );
          }
        }
      },
      {
        time: 6000,

        iterations: 15,
      },
    );

    bench(
      "summarizeValidation aggregates workflow metrics",
      () => {
        const validations =
          workflows.map(
            validateDag,
          );

        const summary =
          summarizeValidation(
            validations,
          );

        if (
          summary.runtime !==
          RUNTIME_MODE
        ) {
          throw new Error(
            "Unexpected runtime summary",
          );
        }

        if (
          summary.aggregateMetrics
            .totalNodes ===
          0
        ) {
          throw new Error(
            "Workflow node aggregation failed",
          );
        }

        if (
          summary.totals
            .invalid > 0
        ) {
          throw new Error(
            "Unexpected invalid workflow count",
          );
        }
      },
      {
        time: 4000,

        iterations: 10,
      },
    );

    bench(
      "summarizeScores aggregates output quality metrics",
      () => {
        const scores =
          outputs.map(
            scoreOutput,
          );

        const summary =
          summarizeScores(
            scores,
          );

        if (
          summary.runtime !==
          RUNTIME_MODE
        ) {
          throw new Error(
            "Unexpected runtime summary",
          );
        }

        if (
          summary.averageScore <
          90
        ) {
          throw new Error(
            "Average benchmark score below threshold",
          );
        }

        if (
          summary.totals
            .failed > 0
        ) {
          throw new Error(
            "Unexpected failed outputs",
          );
        }
      },
      {
        time: 4000,

        iterations: 10,
      },
    );

    bench(
      "combined workflow-quality evaluation pipeline",
      () => {
        const validations =
          workflows.map(
            validateDag,
          );

        const scores =
          outputs.map(
            scoreOutput,
          );

        const validationSummary =
          summarizeValidation(
            validations,
          );

        const scoreSummary =
          summarizeScores(
            scores,
          );

        if (
          validationSummary
            .totals
            .invalid > 0
        ) {
          throw new Error(
            "Invalid workflows detected during pipeline benchmark",
          );
        }

        if (
          scoreSummary
            .totals
            .failed > 0
        ) {
          throw new Error(
            "Failed outputs detected during pipeline benchmark",
          );
        }

        const deterministicHashes =
          [
            ...validations.map(
              (
                result,
              ) =>
                result.hash,
            ),

            ...scores.map(
              (
                result,
              ) =>
                result
                  .deterministicHash,
            ),
          ];

        if (
          deterministicHashes.some(
            (
              hash,
            ) => !hash,
          )
        ) {
          throw new Error(
            "Missing deterministic hash in benchmark pipeline",
          );
        }
      },
      {
        time: 8000,

        iterations: 8,
      },
    );
  },
);