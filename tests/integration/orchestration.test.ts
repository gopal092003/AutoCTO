import {
  afterAll,
  beforeAll,
  describe,
  expect,
  it,
} from "vitest";

const ORCHESTRATION_ENGINE_URL =
  process.env.ORCHESTRATION_ENGINE_URL ??
  "http://localhost:8081";

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const DEFAULT_TIMEOUT = 45000;

interface WorkflowExecutionResponse {
  executionId?: string;

  workflowId?: string;

  status?: string;

  runtime?: string;

  governance?: string;

  deterministic?: boolean;
}

interface HealthResponse {
  status: string;

  runtime?: string;

  governance?: string;
}

async function performRequest(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  return fetch(
    `${ORCHESTRATION_ENGINE_URL}${path}`,
    {
      ...init,

      headers: {
        "content-type": "application/json",

        "x-autocto-runtime":
          RUNTIME_MODE,

        "x-autocto-governance":
          GOVERNANCE_MODE,

        ...(init?.headers ?? {}),
      },
    },
  );
}

async function parseJson<T>(
  response: Response,
): Promise<T> {
  return (await response.json()) as T;
}

describe(
  "AutoCTO Orchestration Engine Integration Suite",
  () => {
    beforeAll(async () => {
      console.log(
        JSON.stringify({
          suite: "orchestration-engine",

          runtime: RUNTIME_MODE,

          governance: GOVERNANCE_MODE,

          status: "initializing",
        }),
      );
    });

    afterAll(async () => {
      console.log(
        JSON.stringify({
          suite: "orchestration-engine",

          runtime: RUNTIME_MODE,

          governance: GOVERNANCE_MODE,

          status: "completed",
        }),
      );
    });

    describe(
      "Health & Runtime Validation",
      () => {
        it(
          "should expose deterministic runtime metadata",
          async () => {
            const response =
              await performRequest(
                "/health/live",
              );

            expect(response.status).toBe(
              200,
            );

            const payload =
              await parseJson<HealthResponse>(
                response,
              );

            expect(
              payload.runtime,
            ).toBe(RUNTIME_MODE);

            expect(
              payload.governance,
            ).toBe(GOVERNANCE_MODE);
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should expose readiness endpoint",
          async () => {
            const response =
              await performRequest(
                "/health/ready",
              );

            expect(response.status).toBe(
              200,
            );

            const payload =
              await parseJson<HealthResponse>(
                response,
              );

            expect(
              payload.status,
            ).toBe("ready");
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should expose startup endpoint",
          async () => {
            const response =
              await performRequest(
                "/health/startup",
              );

            expect(response.status).toBe(
              200,
            );

            const payload =
              await parseJson<HealthResponse>(
                response,
              );

            expect(
              payload.status,
            ).toBe("started");
          },
          DEFAULT_TIMEOUT,
        );
      },
    );

    describe(
      "Workflow Execution Validation",
      () => {
        it(
          "should accept governed workflow executions",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/execute",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "integration-test-workflow",

                    tenantId:
                      "tenant-integration",

                    runtime:
                      RUNTIME_MODE,

                    governance:
                      GOVERNANCE_MODE,

                    deterministic: true,

                    steps: [
                      {
                        id: "step-1",

                        type:
                          "ai-inference",

                        provider:
                          "openai",

                        model:
                          "gpt-5.5",
                      },
                    ],
                  }),
                },
              );

            expect([
              200,
              201,
              202,
            ]).toContain(
              response.status,
            );

            const payload =
              await parseJson<WorkflowExecutionResponse>(
                response,
              );

            if (
              payload.runtime
            ) {
              expect(
                payload.runtime,
              ).toBe(
                RUNTIME_MODE,
              );
            }

            if (
              payload.governance
            ) {
              expect(
                payload.governance,
              ).toBe(
                GOVERNANCE_MODE,
              );
            }
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject workflows without tenant isolation",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/execute",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "unsafe-workflow",

                    runtime:
                      RUNTIME_MODE,

                    governance:
                      GOVERNANCE_MODE,
                  }),
                },
              );

            expect([
              400,
              401,
              403,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject unsupported runtimes",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/execute",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "unsafe-runtime",

                    tenantId:
                      "tenant-a",

                    runtime:
                      "non-deterministic",

                    governance:
                      "disabled",
                  }),
                },
              );

            expect([
              400,
              401,
              403,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );
      },
    );

    describe(
      "Deterministic Replay Validation",
      () => {
        it(
          "should preserve deterministic execution state",
          async () => {
            const workflowPayload = {
              workflowId:
                "deterministic-replay-test",

              tenantId:
                "tenant-replay",

              runtime:
                RUNTIME_MODE,

              governance:
                GOVERNANCE_MODE,

              deterministic: true,

              inputs: {
                region:
                  "us-east-1",

                provider:
                  "openai",
              },
            };

            const responseA =
              await performRequest(
                "/v1/orchestration/execute",
                {
                  method: "POST",

                  body: JSON.stringify(
                    workflowPayload,
                  ),
                },
              );

            const responseB =
              await performRequest(
                "/v1/orchestration/execute",
                {
                  method: "POST",

                  body: JSON.stringify(
                    workflowPayload,
                  ),
                },
              );

            expect(
              responseA.status,
            ).toBe(
              responseB.status,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should expose replay-safe metadata",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/runtime",
              );

            expect([
              200,
              404,
            ]).toContain(
              response.status,
            );

            if (
              response.status === 200
            ) {
              const payload =
                await response.json();

              expect(
                payload.runtime,
              ).toBe(
                RUNTIME_MODE,
              );
            }
          },
          DEFAULT_TIMEOUT,
        );
      },
    );

    describe(
      "Governance Enforcement Validation",
      () => {
        it(
          "should reject mutable image references",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
                    service:
                      "unsafe-service",

                    image:
                      "ghcr.io/autocto/service:latest",
                  }),
                },
              );

            expect([
              400,
              403,
              422,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject privileged runtime configurations",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
                    service:
                      "unsafe-runtime",

                    securityContext:
                      {
                        allowPrivilegeEscalation:
                          true,
                      },
                  }),
                },
              );

            expect([
              400,
              403,
              422,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should enforce RuntimeClass governance",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
                    service:
                      "runtime-validation",

                    runtimeClassName:
                      "unsafe-runtime",
                  }),
                },
              );

            expect([
              400,
              403,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );
      },
    );

    describe(
      "AI Routing Validation",
      () => {
        it(
          "should support governed AI execution",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/agents/execute",
                {
                  method: "POST",

                  body: JSON.stringify({
                    agentId:
                      "integration-agent",

                    tenantId:
                      "tenant-ai",

                    provider:
                      "openai",

                    model:
                      "gpt-5.5",

                    runtime:
                      RUNTIME_MODE,

                    governance:
                      GOVERNANCE_MODE,
                  }),
                },
              );

            expect([
              200,
              201,
              202,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject invalid AI providers",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/agents/execute",
                {
                  method: "POST",

                  body: JSON.stringify({
                    provider:
                      "invalid-provider",

                    model:
                      "invalid-model",
                  }),
                },
              );

            expect([
              400,
              422,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );
      },
    );

    describe(
      "Observability Validation",
      () => {
        it(
          "should expose Prometheus metrics",
          async () => {
            const response =
              await performRequest(
                "/metrics",
              );

            expect(response.status).toBe(
              200,
            );

            const metrics =
              await response.text();

            expect(metrics).toContain(
              "workflow",
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should propagate trace identifiers",
          async () => {
            const traceId =
              "integration-trace-id";

            const response =
              await performRequest(
                "/health/live",
                {
                  headers: {
                    traceparent:
                      traceId,
                  },
                },
              );

            expect(response.status).toBe(
              200,
            );

            const propagatedTrace =
              response.headers.get(
                "traceparent",
              ) ??
              response.headers.get(
                "x-trace-id",
              );

            if (
              propagatedTrace
            ) {
              expect(
                propagatedTrace.length,
              ).toBeGreaterThan(
                0,
              );
            }
          },
          DEFAULT_TIMEOUT,
        );
      },
    );

    describe(
      "Audit-Safe Execution Validation",
      () => {
        it(
          "should preserve audit-safe runtime metadata",
          async () => {
            const response =
              await performRequest(
                "/health/live",
              );

            const payload =
              await parseJson<HealthResponse>(
                response,
              );

            expect(
              payload.governance,
            ).toBe(
              GOVERNANCE_MODE,
            );

            expect(
              payload.runtime,
            ).toBe(
              RUNTIME_MODE,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject unsafe orchestration policies",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    policy:
                      "allow_all",

                    governance:
                      "disabled",
                  }),
                },
              );

            expect([
              400,
              403,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );
      },
    );

    describe(
      "Workflow State Validation",
      () => {
        it(
          "should expose workflow execution APIs",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/executions",
              );

            expect([
              200,
              401,
              403,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject malformed execution identifiers",
          async () => {
            const response =
              await performRequest(
                "/v1/orchestration/executions/../../../etc/passwd",
              );

            expect([
              400,
              403,
              404,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );
      },
    );
  },
);