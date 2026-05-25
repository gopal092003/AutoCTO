import {
  Options,
} from "k6/options";

const BASE_URL =
  __ENV.K6_BASE_URL ??
  "http://localhost:3000";

const API_URL =
  __ENV.K6_API_URL ??
  "http://localhost:8080";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

export const options: Options = {
  discardResponseBodies:
    false,

  insecureSkipTLSVerify:
    true,

  noConnectionReuse:
    false,

  userAgent:
    "autocto-k6-load-suite",

  setupTimeout:
    "2m",

  teardownTimeout:
    "2m",

  thresholds: {
    http_req_failed: [
      "rate<0.01",
    ],

    http_req_duration: [
      "p(95)<2000",

      "p(99)<5000",
    ],

    checks: [
      "rate>0.99",
    ],

    workflow_latency: [
      "p(95)<3000",
    ],

    auth_latency: [
      "p(95)<1000",
    ],

    deployment_latency: [
      "p(95)<5000",
    ],

    sandbox_latency: [
      "p(95)<4000",
    ],

    memory_latency: [
      "p(95)<2500",
    ],

    policy_latency: [
      "p(95)<1500",
    ],

    cost_latency: [
      "p(95)<2000",
    ],

    tenant_latency: [
      "p(95)<2000",
    ],
  },

  scenarios: {
    auth_flow: {
      executor:
        "ramping-vus",

      exec:
        "authFlow",

      startVUs: 1,

      stages: [
        {
          duration: "1m",

          target: 10,
        },

        {
          duration: "3m",

          target: 25,
        },

        {
          duration: "1m",

          target: 0,
        },
      ],

      gracefulRampDown:
        "30s",

      tags: {
        suite:
          "auth-flow",
      },
    },

    workflow_execution: {
      executor:
        "constant-arrival-rate",

      exec:
        "workflowExecutionFlow",

      rate: 20,

      timeUnit: "1s",

      duration: "5m",

      preAllocatedVUs: 20,

      maxVUs: 100,

      tags: {
        suite:
          "workflow-execution",
      },
    },

    sandbox_runtime: {
      executor:
        "ramping-arrival-rate",

      exec:
        "sandboxExecutionFlow",

      startRate: 5,

      timeUnit: "1s",

      stages: [
        {
          target: 10,

          duration: "2m",
        },

        {
          target: 25,

          duration: "3m",
        },

        {
          target: 0,

          duration: "1m",
        },
      ],

      preAllocatedVUs: 20,

      maxVUs: 80,

      tags: {
        suite:
          "sandbox-runtime",
      },
    },

    policy_validation: {
      executor:
        "constant-vus",

      exec:
        "policyValidationFlow",

      vus: 15,

      duration: "5m",

      tags: {
        suite:
          "policy-validation",
      },
    },

    memory_queries: {
      executor:
        "shared-iterations",

      exec:
        "memoryQueryFlow",

      vus: 20,

      iterations: 400,

      maxDuration: "5m",

      tags: {
        suite:
          "memory-queries",
      },
    },

    deployment_pipeline: {
      executor:
        "per-vu-iterations",

      exec:
        "deploymentPipelineFlow",

      vus: 10,

      iterations: 10,

      maxDuration: "10m",

      tags: {
        suite:
          "deployment-pipeline",
      },
    },
  },

  summaryTrendStats: [
    "avg",

    "min",

    "med",

    "max",

    "p(90)",

    "p(95)",

    "p(99)",
  ],
};

export const GOVERNED_HEADERS = {
  "content-type":
    "application/json",

  "x-autocto-runtime":
    RUNTIME_MODE,

  "x-autocto-governance":
    GOVERNANCE_MODE,

  "x-autocto-platform":
    "autocto",
};

export const GOVERNED_TAGS = {
  runtime:
    RUNTIME_MODE,

  governance:
    GOVERNANCE_MODE,

  environment:
    "load-test",
};

export const LOAD_TEST_CONFIG = {
  baseUrl: BASE_URL,

  apiUrl: API_URL,

  runtime:
    RUNTIME_MODE,

  governance:
    GOVERNANCE_MODE,

  deterministic:
    true,

  observability: {
    tracing: true,

    metrics: true,

    auditSafe: true,
  },

  security: {
    immutableImages:
      true,

    runtimeClass:
      "autocto-governance-runtime",

    privilegedContainers:
      false,
  },
};

export default options;