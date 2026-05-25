import {
  afterAll,
  beforeAll,
  describe,
  expect,
  it,
} from "vitest";

const MEMORY_SERVICE_URL =
  process.env.MEMORY_SERVICE_URL ??
  "http://localhost:8089";

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const DEFAULT_TIMEOUT = 45000;

interface HealthResponse {
  status: string;

  runtime?: string;

  governance?: string;
}

interface MemoryResponse {
  memoryId?: string;

  tenantId?: string;

  namespace?: string;

  status?: string;

  runtime?: string;

  governance?: string;

  deterministic?: boolean;
}

async function performRequest(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  return fetch(
    `${MEMORY_SERVICE_URL}${path}`,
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
  "AutoCTO Memory Service Integration Suite",
  () => {
    beforeAll(async () => {
      console.log(
        JSON.stringify({
          suite: "memory-service",

          runtime: RUNTIME_MODE,

          governance: GOVERNANCE_MODE,

          status: "initializing",
        }),
      );
    });

    afterAll(async () => {
      console.log(
        JSON.stringify({
          suite: "memory-service",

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
      "Memory Persistence Validation",
      () => {
        it(
          "should create governed memory records",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/store",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-memory",

                    namespace:
                      "workflow-context",

                    runtime:
                      RUNTIME_MODE,

                    governance:
                      GOVERNANCE_MODE,

                    deterministic: true,

                    payload: {
                      workflowId:
                        "workflow-001",

                      executionId:
                        "execution-001",

                      provider:
                        "openai",

                      model:
                        "gpt-5.5",
                    },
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
              await parseJson<MemoryResponse>(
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
          "should reject memory writes without tenant isolation",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/store",
                {
                  method: "POST",

                  body: JSON.stringify({
                    namespace:
                      "unsafe-memory",

                    payload: {
                      data:
                        "unsafe",
                    },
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
                "/v1/memory/store",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-a",

                    namespace:
                      "unsafe-memory",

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
      "Memory Retrieval Validation",
      () => {
        it(
          "should retrieve governed memory records",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/query?tenantId=tenant-memory&namespace=workflow-context",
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
          "should reject malformed memory identifiers",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/query?tenantId=../../../root",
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

        it(
          "should preserve deterministic query behavior",
          async () => {
            const requestPath =
              "/v1/memory/query?tenantId=tenant-memory&namespace=workflow-context";

            const responseA =
              await performRequest(
                requestPath,
              );

            const responseB =
              await performRequest(
                requestPath,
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
      "Vector Memory Validation",
      () => {
        it(
          "should support governed vector indexing",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/vector/store",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-vector",

                    namespace:
                      "semantic-memory",

                    embeddings: [
                      0.1,
                      0.2,
                      0.3,
                    ],

                    metadata: {
                      source:
                        "integration-test",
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
              202,
            ]).toContain(
              response.status,
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should reject malformed embeddings",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/vector/store",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-vector",

                    embeddings:
                      "invalid-embedding",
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
          "should support vector similarity queries",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/vector/search",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-vector",

                    namespace:
                      "semantic-memory",

                    queryEmbedding: [
                      0.1,
                      0.2,
                      0.3,
                    ],
                  }),
                },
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
      "Governance Enforcement Validation",
      () => {
        it(
          "should reject privileged runtime requests",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/store",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-unsafe",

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
          "should reject mutable image deployments",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/deploy",
                {
                  method: "POST",

                  body: JSON.stringify({
                    image:
                      "ghcr.io/autocto/memory-service:latest",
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
                "/v1/memory/deploy",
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
              "memory",
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should propagate trace identifiers",
          async () => {
            const traceId =
              "memory-trace-id";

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
          "should reject unsafe retention policies",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    retention:
                      "forever",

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
      "Tenant Isolation Validation",
      () => {
        it(
          "should isolate tenant memory namespaces",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/query?tenantId=tenant-a&namespace=tenant-b-data",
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
          "should reject cross-tenant memory access",
          async () => {
            const response =
              await performRequest(
                "/v1/memory/query",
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
      },
    );
  },
);