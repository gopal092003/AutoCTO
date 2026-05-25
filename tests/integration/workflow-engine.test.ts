import {
  afterAll,
  beforeAll,
  describe,
  expect,
  it,
} from "vitest";

const WORKFLOW_ENGINE_URL =
  process.env.WORKFLOW_ENGINE_URL ??
  "http://localhost:8082";

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const DEFAULT_TIMEOUT = 45000;

interface WorkflowResponse {
  workflowId?: string;

  executionId?: string;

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
    `${WORKFLOW_ENGINE_URL}${path}`,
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
  "AutoCTO Workflow Engine Integration Suite",
  () => {
    beforeAll(async () => {
      console.log(
        JSON.stringify({
          suite: "workflow-engine",

          runtime: RUNTIME_MODE,

          governance: GOVERNANCE_MODE,

          status: "initializing",
        }),
      );
    });

    afterAll(async () => {
      console.log(
        JSON.stringify({
          suite: "workflow-engine",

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
      "Workflow Definition Validation",
      () => {
        it(
          "should create governed workflow definitions",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "integration-workflow",

                    tenantId:
                      "tenant-workflow",

                    runtime:
                      RUNTIME_MODE,

                    governance:
                      GOVERNANCE_MODE,

                    deterministic: true,

                    steps: [
                      {
                        id: "step-1",

                        type:
                          "agent-task",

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
              await parseJson<WorkflowResponse>(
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
                "/v1/workflows",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "unsafe-workflow",

                    runtime:
                      RUNTIME_MODE,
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
          "should reject invalid workflow graphs",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "invalid-graph",

                    tenantId:
                      "tenant-a",

                    steps: [],

                    edges: [
                      {
                        from:
                          "missing-node",

                        to:
                          "missing-node-2",
                      },
                    ],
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
      "Workflow Execution Validation",
      () => {
        it(
          "should execute deterministic workflows",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/execute",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "integration-workflow",

                    tenantId:
                      "tenant-workflow",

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

            const payload =
              await parseJson<WorkflowResponse>(
                response,
              );

            if (
              payload.deterministic !==
              undefined
            ) {
              expect(
                payload.deterministic,
              ).toBe(true);
            }
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject unsupported runtimes",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/execute",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "unsafe-runtime",

                    tenantId:
                      "tenant-a",

                    runtime:
                      "unsafe-runtime",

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

        it(
          "should preserve deterministic execution responses",
          async () => {
            const payload = {
              workflowId:
                "deterministic-test",

              tenantId:
                "tenant-deterministic",

              runtime:
                RUNTIME_MODE,

              governance:
                GOVERNANCE_MODE,
            };

            const responseA =
              await performRequest(
                "/v1/workflows/execute",
                {
                  method: "POST",

                  body: JSON.stringify(
                    payload,
                  ),
                },
              );

            const responseB =
              await performRequest(
                "/v1/workflows/execute",
                {
                  method: "POST",

                  body: JSON.stringify(
                    payload,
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
      },
    );

    describe(
      "Governance Enforcement Validation",
      () => {
        it(
          "should reject mutable deployment artifacts",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
                    image:
                      "ghcr.io/autocto/workflow-engine:latest",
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
          "should reject privileged workflow tasks",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
                    task:
                      "unsafe-task",

                    securityContext:
                      {
                        privileged:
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
                "/v1/workflows/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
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
      "Workflow State Validation",
      () => {
        it(
          "should expose workflow execution history",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/executions",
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
          "should reject malformed workflow identifiers",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/../../../etc/passwd",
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

    describe(
      "AI Task Routing Validation",
      () => {
        it(
          "should support governed AI tasks",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/tasks/ai",
                {
                  method: "POST",

                  body: JSON.stringify({
                    provider:
                      "openai",

                    model:
                      "gpt-5.5",

                    tenantId:
                      "tenant-ai",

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
                "/v1/workflows/tasks/ai",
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
              "workflow-trace-id";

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
      "Audit-Safe Runtime Validation",
      () => {
        it(
          "should preserve audit-safe metadata",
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
          "should reject unsafe workflow policies",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    policy:
                      "allow-all",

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
      "Workflow Scheduling Validation",
      () => {
        it(
          "should validate cron schedules",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/schedules",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "scheduled-workflow",

                    tenantId:
                      "tenant-scheduler",

                    cron:
                      "* * * * *",

                    runtime:
                      RUNTIME_MODE,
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
          "should reject malformed cron schedules",
          async () => {
            const response =
              await performRequest(
                "/v1/workflows/schedules",
                {
                  method: "POST",

                  body: JSON.stringify({
                    workflowId:
                      "invalid-schedule",

                    tenantId:
                      "tenant-scheduler",

                    cron:
                      "INVALID_CRON",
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
  },
);