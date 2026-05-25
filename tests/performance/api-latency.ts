import autocannon from "autocannon";

const API_BASE_URL =
  process.env.API_BASE_URL ??
  "http://localhost:8080";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const CONNECTIONS = Number(
  process.env.BENCH_CONNECTIONS ??
    50,
);

const DURATION = Number(
  process.env.BENCH_DURATION ??
    60,
);

const PIPELINING = Number(
  process.env.BENCH_PIPELINING ??
    1,
);

interface BenchmarkDefinition {
  name: string;

  path: string;

  method: "GET" | "POST";

  body?: string;

  expectedP95: number;

  expectedErrorRate: number;
}

const benchmarks: BenchmarkDefinition[] =
  [
    {
      name:
        "health-live",

      path:
        "/health/live",

      method:
        "GET",

      expectedP95:
        150,

      expectedErrorRate:
        0.001,
    },

    {
      name:
        "health-ready",

      path:
        "/health/ready",

      method:
        "GET",

      expectedP95:
        250,

      expectedErrorRate:
        0.001,
    },

    {
      name:
        "workflow-execution",

      path:
        "/v1/workflows/execute",

      method:
        "POST",

      expectedP95:
        2500,

      expectedErrorRate:
        0.01,

      body: JSON.stringify({
        workflowId:
          "benchmark-workflow",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        deterministic:
          true,

        steps: [
          {
            id: "planner",

            type:
              "ai-agent",

            provider:
              "openai",

            model:
              "gpt-5.5",
          },
        ],
      }),
    },

    {
      name:
        "policy-validation",

      path:
        "/v1/policies/validate",

      method:
        "POST",

      expectedP95:
        1200,

      expectedErrorRate:
        0.005,

      body: JSON.stringify({
        tenantId:
          "tenant-benchmark",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        resource: {
          kind:
            "Deployment",

          spec: {
            template: {
              spec: {
                runtimeClassName:
                  "autocto-governance-runtime",

                containers:
                  [
                    {
                      image:
                        "ghcr.io/autocto/api-gateway@sha256:abc123",
                    },
                  ],
              },
            },
          },
        },
      }),
    },

    {
      name:
        "sandbox-execution",

      path:
        "/v1/sandbox/execute",

      method:
        "POST",

      expectedP95:
        4000,

      expectedErrorRate:
        0.01,

      body: JSON.stringify({
        tenantId:
          "tenant-benchmark",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        language:
          "typescript",

        code: `
          export default async function main() {
            return {
              status: "ok",
              runtime: "${RUNTIME_MODE}"
            };
          }
        `,
      }),
    },

    {
      name:
        "memory-query",

      path:
        "/v1/memory/query",

      method:
        "POST",

      expectedP95:
        1800,

      expectedErrorRate:
        0.005,

      body: JSON.stringify({
        tenantId:
          "tenant-benchmark",

        namespace:
          "benchmark-memory",

        query:
          "governed orchestration",
      }),
    },

    {
      name:
        "deployment-validation",

      path:
        "/v1/deployments/validate",

      method:
        "POST",

      expectedP95:
        2200,

      expectedErrorRate:
        0.005,

      body: JSON.stringify({
        tenantId:
          "tenant-benchmark",

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        deployment: {
          runtimeClassName:
            "autocto-governance-runtime",

          image:
            "ghcr.io/autocto/workflow-engine@sha256:abc123",

          privileged:
            false,
        },
      }),
    },
  ];

function createHeaders() {
  return {
    "content-type":
      "application/json",

    "x-autocto-runtime":
      RUNTIME_MODE,

    "x-autocto-governance":
      GOVERNANCE_MODE,

    "x-autocto-benchmark":
      "api-latency",
  };
}

async function runBenchmark(
  benchmark: BenchmarkDefinition,
) {
  console.log(
    `\nRunning benchmark: ${benchmark.name}`,
  );

  const result =
    await autocannon({
      url:
        `${API_BASE_URL}${benchmark.path}`,

      method:
        benchmark.method,

      connections:
        CONNECTIONS,

      duration:
        DURATION,

      pipelining:
        PIPELINING,

      headers:
        createHeaders(),

      body:
        benchmark.body,

      timeout:
        30,

      title:
        benchmark.name,
    });

  const p95 =
    result.latency.p95 ?? 0;

  const errorRate =
    result.errors /
    Math.max(
      result.requests.total,
      1,
    );

  const passedLatency =
    p95 <=
    benchmark.expectedP95;

  const passedErrors =
    errorRate <=
    benchmark.expectedErrorRate;

  console.log(
    JSON.stringify(
      {
        benchmark:
          benchmark.name,

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        latency: {
          average:
            result.latency.average,

          p50:
            result.latency.p50,

          p95,

          p99:
            result.latency.p99,

          max:
            result.latency.max,
        },

        throughput: {
          requests:
            result.requests.average,

          bytes:
            result.throughput.average,
        },

        errors: {
          total:
            result.errors,

          timeouts:
            result.timeouts,

          errorRate,
        },

        governance: {
          deterministic:
            true,

          runtimeClass:
            "autocto-governance-runtime",

          privilegedContainers:
            false,
        },

        assertions: {
          passedLatency,

          passedErrors,
        },
      },
      null,
      2,
    ),
  );

  if (!passedLatency) {
    throw new Error(
      `${benchmark.name} exceeded p95 latency threshold (${p95}ms > ${benchmark.expectedP95}ms)`,
    );
  }

  if (!passedErrors) {
    throw new Error(
      `${benchmark.name} exceeded error rate threshold (${errorRate})`,
    );
  }

  return result;
}

async function main() {
  console.log(
    "Starting AutoCTO API latency benchmarks",
  );

  console.log(
    JSON.stringify(
      {
        apiBaseUrl:
          API_BASE_URL,

        runtime:
          RUNTIME_MODE,

        governance:
          GOVERNANCE_MODE,

        connections:
          CONNECTIONS,

        duration:
          DURATION,

        pipelining:
          PIPELINING,
      },
      null,
      2,
    ),
  );

  for (const benchmark of benchmarks) {
    await runBenchmark(
      benchmark,
    );
  }

  console.log(
    "\nAll API latency benchmarks passed.",
  );
}

main().catch(
  (error) => {
    console.error(
      "Benchmark execution failed:",
      error,
    );

    process.exit(1);
  },
);