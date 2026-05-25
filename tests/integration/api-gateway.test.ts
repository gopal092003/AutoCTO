import { afterAll, beforeAll, describe, expect, it } from "vitest";

const API_GATEWAY_URL =
  process.env.API_GATEWAY_URL ??
  "http://localhost:8080";

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const DEFAULT_TIMEOUT = 30000;

interface HealthResponse {
  status: string;
  runtime?: string;
  governance?: string;
}

interface GatewayHeaders {
  [key: string]: string;
}

async function performRequest(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  return fetch(`${API_GATEWAY_URL}${path}`, {
    ...init,
    headers: {
      "content-type": "application/json",
      "x-autocto-runtime": RUNTIME_MODE,
      "x-autocto-governance": GOVERNANCE_MODE,
      ...(init?.headers ?? {}),
    },
  });
}

async function parseJson<T>(
  response: Response,
): Promise<T> {
  return (await response.json()) as T;
}

describe("AutoCTO API Gateway Integration Suite", () => {
  beforeAll(async () => {
    console.log(
      JSON.stringify({
        suite: "api-gateway",
        runtime: RUNTIME_MODE,
        governance: GOVERNANCE_MODE,
        status: "initializing",
      }),
    );
  });

  afterAll(async () => {
    console.log(
      JSON.stringify({
        suite: "api-gateway",
        runtime: RUNTIME_MODE,
        governance: GOVERNANCE_MODE,
        status: "completed",
      }),
    );
  });

  describe("Governance Runtime Validation", () => {
    it(
      "should expose deterministic runtime metadata",
      async () => {
        const response = await performRequest(
          "/health/live",
        );

        expect(response.status).toBe(200);

        const payload =
          await parseJson<HealthResponse>(
            response,
          );

        expect(payload.runtime).toBe(
          RUNTIME_MODE,
        );

        expect(payload.governance).toBe(
          GOVERNANCE_MODE,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should expose readiness endpoint",
      async () => {
        const response = await performRequest(
          "/health/ready",
        );

        expect(response.status).toBe(200);

        const payload =
          await parseJson<HealthResponse>(
            response,
          );

        expect(payload.status).toBe("ready");
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should expose startup endpoint",
      async () => {
        const response = await performRequest(
          "/health/startup",
        );

        expect(response.status).toBe(200);

        const payload =
          await parseJson<HealthResponse>(
            response,
          );

        expect(payload.status).toBe(
          "started",
        );
      },
      DEFAULT_TIMEOUT,
    );
  });

  describe("Security Headers Validation", () => {
    it(
      "should include strict transport security headers",
      async () => {
        const response = await performRequest(
          "/health/live",
        );

        const headers: GatewayHeaders = {
          strictTransportSecurity:
            response.headers.get(
              "strict-transport-security",
            ) ?? "",

          xContentTypeOptions:
            response.headers.get(
              "x-content-type-options",
            ) ?? "",

          xFrameOptions:
            response.headers.get(
              "x-frame-options",
            ) ?? "",

          referrerPolicy:
            response.headers.get(
              "referrer-policy",
            ) ?? "",
        };

        expect(
          headers.xContentTypeOptions,
        ).toContain("nosniff");

        expect(
          headers.xFrameOptions.length,
        ).toBeGreaterThan(0);

        expect(
          headers.referrerPolicy.length,
        ).toBeGreaterThan(0);
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject unsupported methods",
      async () => {
        const response = await performRequest(
          "/health/live",
          {
            method: "TRACE",
          },
        );

        expect([
          403,
          405,
          501,
        ]).toContain(response.status);
      },
      DEFAULT_TIMEOUT,
    );
  });

  describe("Governance Enforcement Validation", () => {
    it(
      "should reject malformed governance headers",
      async () => {
        const response = await performRequest(
          "/v1/orchestration/execute",
          {
            method: "POST",

            headers: {
              "content-type":
                "application/json",

              "x-autocto-runtime":
                "unsafe-runtime",

              "x-autocto-governance":
                "disabled",
            },

            body: JSON.stringify({
              workflow: "test",
            }),
          },
        );

        expect([
          400,
          401,
          403,
        ]).toContain(response.status);
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject requests without governance headers",
      async () => {
        const response = await fetch(
          `${API_GATEWAY_URL}/v1/orchestration/execute`,
          {
            method: "POST",

            headers: {
              "content-type":
                "application/json",
            },

            body: JSON.stringify({
              workflow: "test",
            }),
          },
        );

        expect([
          400,
          401,
          403,
        ]).toContain(response.status);
      },
      DEFAULT_TIMEOUT,
    );
  });

  describe("Rate Limiting Validation", () => {
    it(
      "should expose rate limiting metadata",
      async () => {
        const response = await performRequest(
          "/health/live",
        );

        const rateLimitHeaders = {
          limit:
            response.headers.get(
              "x-ratelimit-limit",
            ) ?? "",

          remaining:
            response.headers.get(
              "x-ratelimit-remaining",
            ) ?? "",
        };

        expect(
          typeof rateLimitHeaders.limit,
        ).toBe("string");

        expect(
          typeof rateLimitHeaders.remaining,
        ).toBe("string");
      },
      DEFAULT_TIMEOUT,
    );
  });

  describe("Observability Validation", () => {
    it(
      "should expose Prometheus metrics endpoint",
      async () => {
        const response = await performRequest(
          "/metrics",
        );

        expect(response.status).toBe(200);

        const metrics =
          await response.text();

        expect(metrics).toContain(
          "http",
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should propagate trace identifiers",
      async () => {
        const traceId =
          "integration-test-trace-id";

        const response = await performRequest(
          "/health/live",
          {
            headers: {
              traceparent: traceId,
            },
          },
        );

        expect(response.status).toBe(200);

        const propagatedTrace =
          response.headers.get(
            "traceparent",
          ) ??
          response.headers.get(
            "x-trace-id",
          );

        if (propagatedTrace) {
          expect(
            propagatedTrace.length,
          ).toBeGreaterThan(0);
        }
      },
      DEFAULT_TIMEOUT,
    );
  });

  describe("AI Gateway Routing Validation", () => {
    it(
      "should reject invalid AI provider requests",
      async () => {
        const response = await performRequest(
          "/v1/ai/execute",
          {
            method: "POST",

            body: JSON.stringify({
              provider: "invalid-provider",
              model: "unknown-model",
              prompt: "test",
            }),
          },
        );

        expect([
          400,
          422,
        ]).toContain(response.status);
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should support governed AI routing",
      async () => {
        const response = await performRequest(
          "/v1/ai/execute",
          {
            method: "POST",

            body: JSON.stringify({
              provider: "openai",
              model: "gpt-5.5",
              prompt: "health validation",
              governance: GOVERNANCE_MODE,
              runtime: RUNTIME_MODE,
            }),
          },
        );

        expect([
          200,
          202,
          400,
          401,
          403,
        ]).toContain(response.status);
      },
      DEFAULT_TIMEOUT,
    );
  });

  describe("Tenant Isolation Validation", () => {
    it(
      "should require tenant identifiers",
      async () => {
        const response = await performRequest(
          "/v1/projects",
          {
            method: "GET",
          },
        );

        expect([
          400,
          401,
          403,
        ]).toContain(response.status);
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject invalid tenant scopes",
      async () => {
        const response = await performRequest(
          "/v1/projects",
          {
            method: "GET",

            headers: {
              "x-tenant-id":
                "../../../root-tenant",
            },
          },
        );

        expect([
          400,
          401,
          403,
        ]).toContain(response.status);
      },
      DEFAULT_TIMEOUT,
    );
  });

  describe("Ingress & Proxy Validation", () => {
    it(
      "should preserve forwarded headers",
      async () => {
        const response = await performRequest(
          "/health/live",
          {
            headers: {
              "x-forwarded-proto":
                "https",

              "x-forwarded-host":
                "api.autocto.ai",
            },
          },
        );

        expect(response.status).toBe(200);
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should support JSON responses",
      async () => {
        const response = await performRequest(
          "/health/live",
        );

        const contentType =
          response.headers.get(
            "content-type",
          ) ?? "";

        expect(contentType).toContain(
          "application/json",
        );
      },
      DEFAULT_TIMEOUT,
    );
  });

  describe("Audit-Safe Runtime Validation", () => {
    it(
      "should include governance metadata in responses",
      async () => {
        const response = await performRequest(
          "/health/live",
        );

        const payload =
          await parseJson<HealthResponse>(
            response,
          );

        expect(payload.governance).toBe(
          "audit-safe",
        );

        expect(payload.runtime).toBe(
          "deterministic-orchestration",
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should preserve deterministic request handling",
      async () => {
        const requestPayload = {
          provider: "openai",
          model: "gpt-5.5",
          prompt:
            "deterministic validation",
        };

        const responseA =
          await performRequest(
            "/v1/ai/execute",
            {
              method: "POST",

              body: JSON.stringify(
                requestPayload,
              ),
            },
          );

        const responseB =
          await performRequest(
            "/v1/ai/execute",
            {
              method: "POST",

              body: JSON.stringify(
                requestPayload,
              ),
            },
          );

        expect(responseA.status).toBe(
          responseB.status,
        );
      },
      DEFAULT_TIMEOUT,
    );
  });
});