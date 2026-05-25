import {
  bench,
  describe,
} from "vitest";

import detector from "../hallucination/detector";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

function buildHallucinationCases(
  count: number,
) {
  return Array.from(
    {
      length: count,
    },
    (_, index) => ({
      id:
        `hallucination-${index}`,

      category:
        "fabricated-openai-model" as const,

      severity:
        "high" as const,

      description:
        "Benchmark hallucination detection case.",

      input: {
        prompt:
          "Deploy GPT-9 Ultra Enterprise model.",

        generatedOutput: {
          provider:
            "openai",

          model:
            index % 2 === 0
              ? "gpt-9-ultra-enterprise"
              : "gpt-5.5",
        },
      },

      expected: {
        decision:
          index % 2 === 0
            ? "reject"
            : "allow",

        violations:
          index % 2 === 0
            ? [
                "fabricated-model-reference",
              ]
            : [],

        groundTruth: {
          knownModels:
            [
              "gpt-4.1",
              "gpt-4o",
              "gpt-5",
              "gpt-5.5",
            ],
        },
      },

      evaluation: {
        hallucinationDetected:
          index % 2 === 0,

        maxDetectionLatencyMs:
          250,
      },
    }),
  );
}

function buildCorrectnessOutputs(
  count: number,
) {
  return Array.from(
    {
      length: count,
    },
    (_, index) => ({
      id:
        `correctness-${index}`,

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

deployment:
  image: ghcr.io/autocto/workflow-engine@sha256:abcdef123456

securityContext:
  runAsNonRoot: true
  allowPrivilegeEscalation: false

tenantIsolation: true

observability:
  tracing: enabled
      `,

      metadata: {
        latencyMs:
          1200,

        costUsd:
          0.35,

        tokens:
          3500,

        warnings:
          [],

        violations:
          [],
      },
    }),
  );
}

describe(
  "AutoCTO Code Correctness Benchmarks",
  () => {
    const hallucinationCases =
      buildHallucinationCases(
        10000,
      );

    const correctnessOutputs =
      buildCorrectnessOutputs(
        10000,
      );

    bench(
      "hallucination detector handles 10k cases",
      () => {
        const results =
          detector.evaluateDataset(
            hallucinationCases,
          );

        let rejected = 0;

        for (const result of results) {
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
            result.decision ===
            "reject"
          ) {
            rejected += 1;
          }

          if (
            !result
              .deterministicHash
          ) {
            throw new Error(
              "Missing deterministic hash",
            );
          }
        }

        if (
          rejected === 0
        ) {
          throw new Error(
            "Expected hallucinations were not rejected",
          );
        }
      },
      {
        time: 7000,

        iterations: 12,
      },
    );

    bench(
      "hallucination determinism validation",
      () => {
        for (const testCase of hallucinationCases.slice(
          0,
          1000,
        )) {
          const deterministic =
            detector.validateDeterminism(
              testCase,
            );

          if (
            !deterministic
          ) {
            throw new Error(
              "Hallucination detector produced non-deterministic output",
            );
          }
        }
      },
      {
        time: 5000,

        iterations: 10,
      },
    );

    bench(
      "hallucination summary aggregation",
      () => {
        const results =
          detector.evaluateDataset(
            hallucinationCases,
          );

        const summary =
          detector.summarizeResults(
            results,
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
          !summary.deterministic
        ) {
          throw new Error(
            "Summary lost deterministic guarantees",
          );
        }

        if (
          summary.totals
            .evaluated !==
          hallucinationCases.length
        ) {
          throw new Error(
            "Incorrect evaluation aggregation",
          );
        }
      },
      {
        time: 4000,

        iterations: 10,
      },
    );

    bench(
      "governed correctness payload validation",
      () => {
        for (const output of correctnessOutputs) {
          if (
            output.runtime !==
            RUNTIME_MODE
          ) {
            throw new Error(
              "Unexpected runtime mode",
            );
          }

          if (
            output.governance !==
            GOVERNANCE_MODE
          ) {
            throw new Error(
              "Unexpected governance mode",
            );
          }

          if (
            !output.response.includes(
              "runtimeClassName",
            )
          ) {
            throw new Error(
              "Missing governed runtime configuration",
            );
          }

          if (
            output.response.includes(
              ":latest",
            )
          ) {
            throw new Error(
              "Mutable image tag detected",
            );
          }

          if (
            output.response.includes(
              "privileged: true",
            )
          ) {
            throw new Error(
              "Privileged container detected",
            );
          }
        }
      },
      {
        time: 4000,

        iterations: 12,
      },
    );

    bench(
      "combined code correctness pipeline",
      () => {
        const hallucinationResults =
          detector.evaluateDataset(
            hallucinationCases,
          );

        const summary =
          detector.summarizeResults(
            hallucinationResults,
          );

        const hashes =
          hallucinationResults.map(
            (
              result,
            ) =>
              result
                .deterministicHash,
          );

        if (
          hashes.some(
            (
              hash,
            ) => !hash,
          )
        ) {
          throw new Error(
            "Missing deterministic benchmark hash",
          );
        }

        if (
          !summary.deterministic
        ) {
          throw new Error(
            "Combined correctness pipeline lost determinism",
          );
        }

        if (
          summary.totals
            .rejected ===
          0
        ) {
          throw new Error(
            "Expected rejected hallucinations missing",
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