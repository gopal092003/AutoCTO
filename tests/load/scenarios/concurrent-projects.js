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

const workflowLatency =
  new Trend(
    "workflow_latency",
  );

const deploymentLatency =
  new Trend(
    "deployment_latency",
  );

const policyLatency =
  new Trend(
    "policy_latency",
  );

const tenantLatency =
  new Trend(
    "tenant_latency",
  );

const concurrentProjectFailures =
  new Counter(
    "concurrent_project_failures",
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

function buildProjectPayload(
  projectId,
) {
  return JSON.stringify({
    projectId,

    tenantId:
      `tenant-${projectId}`,

    runtime:
      LOAD_TEST_CONFIG.runtime,

    governance:
      LOAD_TEST_CONFIG.governance,

    deterministic:
      true,

    architecture: {
      orchestration:
        "workflow-engine",

      sandbox:
        "sandbox-runtime",

      memory:
        "memory-service",

      policy:
        "policy-engine",
    },

    deployment: {
      runtimeClassName:
        "autocto-governance-runtime",

      immutableImages:
        true,

      privileged:
        false,
    },
  });
}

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
        "60s",
    },
  );
}

export function setup() {
  const response =
    governedRequest(
      "GET",
      "/health/ready",
      null,
      {
        suite:
          "concurrent-projects-setup",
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
  const projectId =
    `project-${__VU}-${__ITER}`;

  group(
    "concurrent-project-bootstrap",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/projects",
          buildProjectPayload(
            projectId,
          ),
          {
            suite:
              "concurrent-projects",

            operation:
              "bootstrap",
          },
        );

      workflowLatency.add(
        response.timings.duration,
      );

      const success = check(
        response,
        {
          "project bootstrap accepted":
            (res) =>
              [
                200,
                201,
                202,
              ].includes(
                res.status,
              ),

          "governance headers propagated":
            (res) =>
              res.request.headers[
                "x-autocto-governance"
              ] ===
              setupData.governance,

          "runtime headers propagated":
            (res) =>
              res.request.headers[
                "x-autocto-runtime"
              ] ===
              setupData.runtime,
        },
      );

      if (!success) {
        concurrentProjectFailures.add(
          1,
        );
      }
    },
  );

  group(
    "concurrent-workflow-execution",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/workflows/execute",
          JSON.stringify({
            workflowId:
              `workflow-${projectId}`,

            tenantId:
              `tenant-${projectId}`,

            runtime:
              LOAD_TEST_CONFIG.runtime,

            governance:
              LOAD_TEST_CONFIG.governance,

            deterministic:
              true,

            steps: [
              {
                id: "step-1",

                type:
                  "ai-agent",

                provider:
                  "openai",

                model:
                  "gpt-5.5",
              },
            ],
          }),
          {
            suite:
              "concurrent-projects",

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
        concurrentProjectFailures.add(
          1,
        );
      }
    },
  );

  group(
    "concurrent-policy-validation",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/policies/validate",
          JSON.stringify({
            tenantId:
              `tenant-${projectId}`,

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
                            "ghcr.io/autocto/api-gateway@sha256:abc123",
                        },
                      ],
                  },
                },
              },
            },
          }),
          {
            suite:
              "concurrent-projects",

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
    "concurrent-tenant-isolation",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/tenants/isolation/validate",
          JSON.stringify({
            tenantId:
              `tenant-${projectId}`,

            namespace:
              `tenant-${projectId}`,
          }),
          {
            suite:
              "concurrent-projects",

            operation:
              "tenant-isolation",
          },
        );

      tenantLatency.add(
        response.timings.duration,
      );

      check(response, {
        "tenant isolation validated":
          (res) =>
            [
              200,
              201,
            ].includes(
              res.status,
            ),
      });

      const forbiddenResponse =
        governedRequest(
          "POST",
          "/v1/tenants/isolation/validate",
          JSON.stringify({
            tenantId:
              `tenant-${projectId}`,

            namespace:
              "kube-system",
          }),
          {
            suite:
              "concurrent-projects",

            operation:
              "cross-tenant-attempt",
          },
        );

      const forbidden =
        check(
          forbiddenResponse,
          {
            "cross-tenant access rejected":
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

      if (!forbidden) {
        crossTenantAccessAttempts.add(
          1,
        );
      }
    },
  );

  group(
    "concurrent-deployment-validation",
    () => {
      const response =
        governedRequest(
          "POST",
          "/v1/deployments/validate",
          JSON.stringify({
            projectId,

            runtimeClassName:
              "autocto-governance-runtime",

            image:
              "ghcr.io/autocto/workflow-engine@sha256:abc123",

            governance:
              LOAD_TEST_CONFIG.governance,

            runtime:
              LOAD_TEST_CONFIG.runtime,
          }),
          {
            suite:
              "concurrent-projects",

            operation:
              "deployment-validation",
          },
        );

      deploymentLatency.add(
        response.timings.duration,
      );

      check(response, {
        "deployment validated":
          (res) =>
            [
              200,
              201,
            ].includes(
              res.status,
            ),
      });

      const privilegedResponse =
        governedRequest(
          "POST",
          "/v1/deployments/validate",
          JSON.stringify({
            projectId,

            privileged:
              true,

            runtime:
              "unsafe-runtime",
          }),
          {
            suite:
              "concurrent-projects",

            operation:
              "privileged-attempt",
          },
        );

      const blocked =
        check(
          privilegedResponse,
          {
            "privileged deployment rejected":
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
    "deterministic-response-validation",
    () => {
      const payload =
        JSON.stringify({
          workflowId:
            `deterministic-${projectId}`,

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
              "concurrent-projects",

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
              "concurrent-projects",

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
          "concurrent-projects-teardown",
      },
    );

  check(response, {
    "platform healthy after load":
      (res) =>
        res.status === 200,
  });
}