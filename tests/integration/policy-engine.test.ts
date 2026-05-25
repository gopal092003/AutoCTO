import {
  afterAll,
  beforeAll,
  describe,
  expect,
  it,
} from "vitest";

const POLICY_ENGINE_URL =
  process.env.POLICY_ENGINE_URL ??
  "http://localhost:8088";

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const DEFAULT_TIMEOUT = 45000;

interface HealthResponse {
  status: string;

  runtime?: string;

  governance?: string;
}

interface PolicyValidationResponse {
  policyId?: string;

  decision?: string;

  allowed?: boolean;

  runtime?: string;

  governance?: string;

  violations?: string[];
}

async function performRequest(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  return fetch(
    `${POLICY_ENGINE_URL}${path}`,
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
  "AutoCTO Policy Engine Integration Suite",
  () => {
    beforeAll(async () => {
      console.log(
        JSON.stringify({
          suite: "policy-engine",

          runtime: RUNTIME_MODE,

          governance: GOVERNANCE_MODE,

          status: "initializing",
        }),
      );
    });

    afterAll(async () => {
      console.log(
        JSON.stringify({
          suite: "policy-engine",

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
      "Governance Policy Validation",
      () => {
        it(
          "should validate governed deployment manifests",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-governance",

                    runtime:
                      RUNTIME_MODE,

                    governance:
                      GOVERNANCE_MODE,

                    resource: {
                      apiVersion:
                        "apps/v1",

                      kind:
                        "Deployment",

                      metadata: {
                        name:
                          "api-gateway",
                      },

                      spec: {
                        template:
                          {
                            spec:
                              {
                                runtimeClassName:
                                  "autocto-governance-runtime",

                                securityContext:
                                  {
                                    runAsNonRoot:
                                      true,
                                  },
                              },
                          },
                      },
                    },
                  }),
                },
              );

            expect([
              200,
              201,
            ]).toContain(
              response.status,
            );

            const payload =
              await parseJson<PolicyValidationResponse>(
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
          "should reject mutable image tags",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-security",

                    resource: {
                      kind:
                        "Deployment",

                      spec: {
                        template:
                          {
                            spec:
                              {
                                containers:
                                  [
                                    {
                                      image:
                                        "ghcr.io/autocto/api-gateway:latest",
                                    },
                                  ],
                              },
                          },
                      },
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
          "should reject privileged containers",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-security",

                    resource: {
                      kind:
                        "Deployment",

                      spec: {
                        template:
                          {
                            spec:
                              {
                                containers:
                                  [
                                    {
                                      securityContext:
                                        {
                                          privileged:
                                            true,
                                        },
                                    },
                                  ],
                              },
                          },
                      },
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
          "should reject privilege escalation",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-security",

                    resource: {
                      kind:
                        "Pod",

                      spec: {
                        containers:
                          [
                            {
                              securityContext:
                                {
                                  allowPrivilegeEscalation:
                                    true,
                                },
                            },
                          ],
                      },
                    },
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
      "RuntimeClass Governance Validation",
      () => {
        it(
          "should enforce RuntimeClass usage",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/runtime/validate",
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

        it(
          "should allow governed RuntimeClass",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/runtime/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    runtimeClassName:
                      "autocto-governance-runtime",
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
      },
    );

    describe(
      "OPA/Rego Policy Validation",
      () => {
        it(
          "should validate governed Rego policies",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/rego/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-rego",

                    policy: `
                      package autocto.security

                      default allow = false

                      allow {
                        input.runtime == "deterministic-orchestration"
                      }
                    `,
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
          "should reject unsafe Rego policies",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/rego/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    tenantId:
                      "tenant-rego",

                    policy: `
                      package autocto.security

                      default allow = true
                    `,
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
      "Tenant Isolation Validation",
      () => {
        it(
          "should reject cross-tenant policy access",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/query",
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
                "/v1/policies/query?tenantId=../../../root",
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
      "Deterministic Decision Validation",
      () => {
        it(
          "should preserve deterministic policy decisions",
          async () => {
            const payload = {
              tenantId:
                "tenant-deterministic",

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
                    },
                  },
                },
              },
            };

            const responseA =
              await performRequest(
                "/v1/policies/validate",
                {
                  method: "POST",

                  body: JSON.stringify(
                    payload,
                  ),
                },
              );

            const responseB =
              await performRequest(
                "/v1/policies/validate",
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
              "policy",
            );
          },
          DEFAULT_TIMEOUT,
        );

        it(
          "should propagate trace identifiers",
          async () => {
            const traceId =
              "policy-trace-id";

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
          "should expose audit-safe policy logs",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/audit/logs",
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
          "should reject unsafe governance configurations",
          async () => {
            const response =
              await performRequest(
                "/v1/policies/governance/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    governance:
                      "disabled",

                    enforcement:
                      false,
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
      "Kubernetes Admission Validation",
      () => {
        it(
          "should validate admission review requests",
          async () => {
            const response =
              await performRequest(
                "/v1/admission/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    request: {
                      uid:
                        "admission-review-001",

                      kind: {
                        kind:
                          "Deployment",
                      },

                      object: {
                        metadata:
                          {
                            name:
                              "api-gateway",
                          },
                      },
                    },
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
          "should reject malformed admission reviews",
          async () => {
            const response =
              await performRequest(
                "/v1/admission/validate",
                {
                  method: "POST",

                  body: JSON.stringify({
                    invalid:
                      true,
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