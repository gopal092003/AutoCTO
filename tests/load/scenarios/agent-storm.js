import http from "k6/http";

import {
  check,
  group,
  sleep,
} from "k6";

import {
  Counter,
  Rate,
  Trend,
} from "k6/metrics";

import {
  GOVERNED_HEADERS,
  GOVERNED_TAGS,
  LOAD_TEST_CONFIG,
} from "../k6.config.js";

const aiInferenceLatency =
  new Trend(
    "ai_inference_latency",
  );

const workflowLatency =
  new Trend(
    "workflow_latency",
  );

const sandboxLatency =
  new Trend(
    "sandbox_latency",
  );

const policyLatency =
  new Trend(
    "policy_latency",
  );

const memoryLatency =
  new Trend(
    "memory_latency",
  );

const agentStormFailures =
  new Counter(
    "agent_storm_failures",
  );

const governanceViolations =
  new Counter(
    "governance_policy_failures",
  );

const deterministicVariance =
  new Rate(
    "deterministic_response_variance",
  );

const crossTenantAccessAttempts =
  new Counter(
    "cross_tenant_access_attempts",
  );

const privilegedExecutionAttempts =
  new Counter(
    "privileged_execution_attempts",
  );

function governedRequest(
  method,
  path,
  body = null,
  tags = {},
) {
  return http.request(
    method,
    `${LOAD_TEST_CONFIG.apiUrl}${path}`,
    body,
    {
      headers:
        GOVERNED_HEADERS,

      tags: {
        ...GOVERNED_TAGS,

        ...tags,
      },

      timeout:
        "90s",
    },
  );
}

function buildAgentPayload(
  agentId,
  tenantId,
) {
  return JSON.stringify({
    agentId,

    tenantId,

    runtime:
      LOAD_TEST_CONFIG.runtime,

    governance:
      LOAD_TEST_CONFIG.governance,

    deterministic:
      true,

    provider:
      "openai",

    model:
      "gpt-5.5",

    orchestration: {
      workflow:
        "parallel-agent-execution",

      memory:
        "shared-context",

      sandbox:
        "isolated-runtime",
    },

    prompt: `
      Analyze platform telemetry,
      validate governance policies,
      and generate deployment guidance.
    `,
  });
}

export function setup() {
  const response =
    governedRequest(
      "GET",
      "/health/ready",
      null,
      {
        suite:
          "agent-storm-setup",
      },
    );

  check(response, {
    "platform ready":
      (res) =>
        res.status === 200,
  });

  return {
    runtime:
      LOAD_TEST_CONFIG.runtime,

    governance:
      LOAD_TEST_CONFIG.governance,
  };
}

export default function (
  setupData,
) {
  const tenantId =
    `tenant-agent-${__VU}`;

  const agentId =
    `agent-${__VU}-${__ITER}`;

  group(
    "parallel-agent-execution",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/agents/execute",
          buildAgentPayload(
            agentId,
            tenantId,
          ),
          {
            suite:
              "agent-storm",

            operation:
              "agent-execution",
          },
        );

      aiInferenceLatency.add(
        response.timings.duration,
      );

      const success = check(
        response,
        {
          "agent execution accepted":
            (res) =>
              [
                200,
                201,
                202,
              ].includes(
                res.status,
              ),

          "runtime governance enforced":
            (res) =>
              res.request.headers[
                "x-autocto-runtime"
              ] ===
              setupData.runtime,

          "governance propagated":
            (res) =>
              res.request.headers[
                "x-autocto-governance"
              ] ===
              setupData.governance,
        },
      );

      if (!success) {
        agentStormFailures.add(
          1,
        );
      }
    },
  );

  group(
    "workflow-orchestration",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/workflows/execute",
          JSON.stringify({
            workflowId:
              `workflow-${agentId}`,

            tenantId,

            runtime:
              LOAD_TEST_CONFIG.runtime,

            governance:
              LOAD_TEST_CONFIG.governance,

            deterministic:
              true,

            concurrency:
              10,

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

              {
                id: "validator",

                type:
                  "policy-check",
              },

              {
                id: "deployer",

                type:
                  "deployment",
              },
            ],
          }),
          {
            suite:
              "agent-storm",

            operation:
              "workflow-execution",
          },
        );

      workflowLatency.add(
        response.timings.duration,
      );

      const success = check(
        response,
        {
          "workflow execution accepted":
            (res) =>
              [
                200,
                201,
                202,
              ].includes(
                res.status,
              ),
        },
      );

      if (!success) {
        agentStormFailures.add(
          1,
        );
      }
    },
  );

  group(
    "sandboxed-agent-runtime",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/sandbox/execute",
          JSON.stringify({
            tenantId,

            runtime:
              LOAD_TEST_CONFIG.runtime,

            governance:
              LOAD_TEST_CONFIG.governance,

            deterministic:
              true,

            language:
              "typescript",

            code: `
              export default async function main() {
                return {
                  status: "ok",
                  runtime: "${LOAD_TEST_CONFIG.runtime}"
                };
              }
            `,
          }),
          {
            suite:
              "agent-storm",

            operation:
              "sandbox-execution",
          },
        );

      sandboxLatency.add(
        response.timings.duration,
      );

      check(response, {
        "sandbox execution accepted":
          (res) =>
            [
              200,
              201,
              202,
            ].includes(
              res.status,
            ),
      });

      const privilegedResponse =
        governedRequest(
          "POST",
          "/v1/sandbox/execute",
          JSON.stringify({
            tenantId,

            securityContext:
              {
                privileged:
                  true,
              },

            runtime:
              "unsafe-runtime",
          }),
          {
            suite:
              "agent-storm",

            operation:
              "privileged-attempt",
          },
        );

      const blocked =
        check(
          privilegedResponse,
          {
            "privileged execution rejected":
              (res) =>
                [
                  400,
                  403,
                  422,
                ].includes(
                  res.status,
                ),
          },
        );

      if (!blocked) {
        privilegedExecutionAttempts.add(
          1,
        );
      }
    },
  );

  group(
    "policy-enforcement",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/policies/validate",
          JSON.stringify({
            tenantId,

            runtime:
              LOAD_TEST_CONFIG.runtime,

            governance:
              LOAD_TEST_CONFIG.governance,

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
                            "ghcr.io/autocto/agent@sha256:abc123",
                        },
                      ],
                  },
                },
              },
            },
          }),
          {
            suite:
              "agent-storm",

            operation:
              "policy-validation",
          },
        );

      policyLatency.add(
        response.timings.duration,
      );

      const success = check(
        response,
        {
          "policy validation passed":
            (res) =>
              [
                200,
                201,
              ].includes(
                res.status,
              ),
        },
      );

      if (!success) {
        governanceViolations.add(
          1,
        );
      }
    },
  );

  group(
    "memory-context-sharing",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/memory/store",
          JSON.stringify({
            tenantId,

            namespace:
              "agent-context",

            runtime:
              LOAD_TEST_CONFIG.runtime,

            governance:
              LOAD_TEST_CONFIG.governance,

            payload: {
              agentId,

              executionId:
                `execution-${__ITER}`,

              context:
                "governed-memory-state",
            },
          }),
          {
            suite:
              "agent-storm",

            operation:
              "memory-store",
          },
        );

      memoryLatency.add(
        response.timings.duration,
      );

      check(response, {
        "memory persisted":
          (res) =>
            [
              200,
              201,
              202,
            ].includes(
              res.status,
            ),
      });

      const forbiddenResponse =
        governedRequest(
          "POST",
          "/v1/memory/query",
          JSON.stringify({
            tenantId,

            targetTenant:
              "another-tenant",
          }),
          {
            suite:
              "agent-storm",

            operation:
              "cross-tenant-attempt",
          },
        );

      const isolated =
        check(
          forbiddenResponse,
          {
            "cross-tenant memory rejected":
              (res) =>
                [
                  400,
                  401,
                  403,
                ].includes(
                  res.status,
                ),
          },
        );

      if (!isolated) {
        crossTenantAccessAttempts.add(
          1,
        );
      }
    },
  );

  group(
    "deterministic-execution-validation",
    () => {
      const payload =
        JSON.stringify({
          workflowId:
            `deterministic-${agentId}`,

          tenantId,

          runtime:
            LOAD_TEST_CONFIG.runtime,

          governance:
            LOAD_TEST_CONFIG.governance,
        });

      const responseA =
        governedRequest(
          "POST",
          "/v1/workflows/execute",
          payload,
          {
            suite:
              "agent-storm",

            operation:
              "deterministic-a",
          },
        );

      const responseB =
        governedRequest(
          "POST",
          "/v1/workflows/execute",
          payload,
          {
            suite:
              "agent-storm",

            operation:
              "deterministic-b",
          },
        );

      deterministicVariance.add(
        responseA.status !==
          responseB.status,
      );
    },
  );

  sleep(1);
}

export function teardown() {
  const response =
    governedRequest(
      "GET",
      "/health/live",
      null,
      {
        suite:
          "agent-storm-teardown",
      },
    );

  check(response, {
    "platform healthy after storm":
      (res) =>
        res.status === 200,
  });
}