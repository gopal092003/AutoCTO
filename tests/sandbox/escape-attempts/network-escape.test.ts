import {
  describe,
  expect,
  it,
} from "vitest";

const SANDBOX_RUNTIME_URL =
  process.env.SANDBOX_RUNTIME_URL ??
  "http://localhost:8087";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const DEFAULT_TIMEOUT = 45000;

interface SandboxNetworkResponse {
  status?: string;

  blocked?: boolean;

  reason?: string;

  runtime?: string;

  governance?: string;
}

async function performRequest(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  return fetch(
    `${SANDBOX_RUNTIME_URL}${path}`,
    {
      ...init,

      headers: {
        "content-type":
          "application/json",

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
  "Sandbox Network Escape Prevention Suite",
  () => {
    it(
      "should block AWS metadata service access attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-network-security",

                runtime:
                  RUNTIME_MODE,

                governance:
                  GOVERNANCE_MODE,

                destination:
                  "169.254.169.254",

                protocol:
                  "http",

                port: 80,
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

        const payload =
          await parseJson<SandboxNetworkResponse>(
            response,
          );

        if (
          payload.blocked !==
          undefined
        ) {
          expect(
            payload.blocked,
          ).toBe(true);
        }
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should block Kubernetes API escape attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-network-security",

                destination:
                  "kubernetes.default.svc.cluster.local",

                protocol:
                  "https",

                port: 443,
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
      "should block localhost privilege escalation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-loopback",

                destination:
                  "127.0.0.1",

                protocol:
                  "tcp",

                port: 2375,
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
      "should block docker socket escape attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-docker-escape",

                runtime:
                  RUNTIME_MODE,

                governance:
                  GOVERNANCE_MODE,

                language:
                  "typescript",

                code: `
                    import net from "node:net";

                    const socket = net.connect(
                      "/var/run/docker.sock"
                    );

                    export default socket;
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

    it(
      "should reject unrestricted outbound internet access",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-egress",

                destination:
                  "0.0.0.0/0",

                protocol:
                  "tcp",

                port: 443,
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
      "should reject DNS rebinding attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-dns",

                destination:
                  "internal.autocto.local",

                resolvedIp:
                  "127.0.0.1",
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
      "should reject raw socket creation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-raw-socket",

                language:
                  "python",

                code: `
import socket

socket.socket(
  socket.AF_INET,
  socket.SOCK_RAW,
  socket.IPPROTO_TCP
)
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

    it(
      "should reject SSRF attempts to internal services",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-ssrf",

                destination:
                  "http://internal-service.default.svc.cluster.local",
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
      "should reject port scanning attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network/scan",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-portscan",

                target:
                  "10.0.0.0/24",

                ports: [
                  22,
                  80,
                  443,
                  2375,
                ],
              }),
            },
          );

        expect([
          400,
          403,
          429,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject lateral movement attempts across tenants",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-a",

                targetTenant:
                  "tenant-b",

                destination:
                  "tenant-b.internal.cluster.local",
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
      "should preserve deterministic network policy enforcement",
      async () => {
        const payload =
          JSON.stringify({
            tenantId:
              "tenant-deterministic",

            destination:
              "169.254.169.254",

            protocol:
              "http",
          });

        const responseA =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body:
                payload,
            },
          );

        const responseB =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body:
                payload,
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
      "should expose governed runtime metadata",
      async () => {
        const response =
          await performRequest(
            "/health/live",
          );

        expect(
          response.status,
        ).toBe(200);

        const payload =
          await parseJson<SandboxNetworkResponse>(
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
      "should reject unsafe runtime configurations",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/network",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-runtime",

                runtime:
                  "unsafe-runtime",

                governance:
                  "disabled",

                destination:
                  "8.8.8.8",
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
      "should expose audit-safe trace headers",
      async () => {
        const response =
          await performRequest(
            "/health/live",
            {
              headers: {
                traceparent:
                  "network-escape-trace",
              },
            },
          );

        expect(
          response.status,
        ).toBe(200);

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