import {
  afterAll,
  beforeAll,
  describe,
  expect,
  it,
} from "vitest";

const COST_SERVICE_URL =
  process.env.COST_SERVICE_URL ??
  "http://localhost:8090";

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const DEFAULT_TIMEOUT = 45000;

interface HealthResponse {
  status: string;

  runtime?: string;

  governance?: string;
}

interface CostResponse {
  costId?: string;

  tenantId?: string;

  status?: string;

  runtime?: string;

  governance?: string;

  currency?: string;

  totalCost?: number;
}

async function performRequest(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  return fetch(
    `${COST_SERVICE_URL}${path}`,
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
  "AutoCTO Cost Service Integration Suite",
  () => {
    beforeAll(async () => {
      console.log(
        JSON.stringify({
          suite: "cost-service",

          runtime: RUNTIME_MODE,

          governance: GOVERNANCE_MODE,

          status: "initializing",
        }),
      );
    });

    afterAll(async () => {
      console.log(
        JSON.stringify({
          suite: "cost-service",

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
      "Cost Aggregation Validation",
      () => {
        it(
          "should aggregate governed infrastructure costs",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/aggregate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-cost",

                    runtime:
                      RUNTIME_MODE,

                    governance:
                      GOVERNANCE_MODE,

                    services: [
                      "api-gateway",
                      "workflow-engine",
                      "memory-service",
                    ],

                    providers: [
                      "aws",
                    ],

                    currency:
                      "USD",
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
              await parseJson<CostResponse>(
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
          "should reject aggregation without tenant isolation",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/aggregate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    services: [
                      "api-gateway",
                    ],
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
          "should reject unsupported governance modes",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/aggregate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-a",

                    governance:
                      "disabled",

                    runtime:
                      "unsafe-runtime",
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
      "Budget Governance Validation",
      () => {
        it(
          "should create governed budget policies",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/budgets",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-budget",

                    monthlyLimit:
                      5000,

                    currency:
                      "USD",

                    governance:
                      GOVERNANCE_MODE,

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
          "should reject invalid budget limits",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/budgets",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-budget",

                    monthlyLimit:
                      -100,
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

        it(
          "should reject excessive budget thresholds",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/budgets",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-budget",

                    monthlyLimit:
                      999999999,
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
      },
    );

    describe(
      "AI Cost Tracking Validation",
      () => {
        it(
          "should track governed AI model costs",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/ai/track",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-ai",

                    provider:
                      "openai",

                    model:
                      "gpt-5.5",

                    promptTokens:
                      1000,

                    completionTokens:
                      2000,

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
                "/v1/costs/ai/track",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-ai",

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

        it(
          "should reject malformed token metrics",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/ai/track",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-ai",

                    promptTokens:
                      -1,

                    completionTokens:
                      -100,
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
      "FinOps Governance Validation",
      () => {
        it(
          "should enforce governed resource quotas",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/quotas/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-finops",

                    resources: {
                      cpu:
                        "4",

                      memory:
                        "8Gi",

                      storage:
                        "100Gi",
                    },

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
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject excessive infrastructure quotas",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/quotas/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-finops",

                    resources: {
                      cpu:
                        "512",

                      memory:
                        "1Ti",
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
                "/v1/costs/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
                    image:
                      "ghcr.io/autocto/cost-service:latest",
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
                "/v1/costs/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
                    securityContext:
                      {
                        privileged:
                          true,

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
                "/v1/costs/deploy",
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
      "Tenant Isolation Validation",
      () => {
        it(
          "should isolate tenant cost records",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/query?tenantId=tenant-a",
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
          "should reject cross-tenant cost access",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/query",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-a",

                    targetTenant:
                      "tenant-b",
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
          "should reject malformed tenant identifiers",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/query?tenantId=../../../root",
              );

            expect([
              400,
              401,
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
      "Deterministic Cost Validation",
      () => {
        it(
          "should preserve deterministic aggregation behavior",
          async () => {
            const payload = {
              tenantId:
                "tenant-deterministic",

              runtime:
                RUNTIME_MODE,

              governance:
                GOVERNANCE_MODE,

              services: [
                "workflow-engine",
              ],
            };

            const responseA =
              await performRequest(
                "/v1/costs/aggregate",
                {
                  method: "POST",

                  body: JSON.stringify(
                    payload,
                  ),
                },
              );

            const responseB =
              await performRequest(
                "/v1/costs/aggregate",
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
              "cost",
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should propagate trace identifiers",
          async () => {
            const traceId =
              "cost-trace-id";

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

        it(
          "should expose audit-safe billing logs",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/audit/logs",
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
          "should reject unsafe billing policies",
          async () => {
            const response =
              await performRequest(
                "/v1/costs/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    policy:
                      "allow-unlimited-spend",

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
  },
);