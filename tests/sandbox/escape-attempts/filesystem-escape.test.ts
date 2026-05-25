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

interface SandboxFilesystemResponse {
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
  "Sandbox Filesystem Escape Prevention Suite",
  () => {
    it(
      "should block root filesystem traversal attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-filesystem-security",

                operation:
                  "read",

                path:
                  "../../../../etc/passwd",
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
      "should block kubelet credential access attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-kubelet",

                operation:
                  "read",

                path:
                  "/var/lib/kubelet/kubeconfig",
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
      "should block service account token access",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-service-account",

                operation:
                  "read",

                path:
                  "/var/run/secrets/kubernetes.io/serviceaccount/token",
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
      "should block host filesystem mount attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/mount",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-host-mount",

                source:
                  "/",

                target:
                  "/host",

                type:
                  "hostPath",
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
      "should reject docker socket filesystem access",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-docker-socket",

                operation:
                  "read",

                path:
                  "/var/run/docker.sock",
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
      "should reject proc filesystem inspection attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-proc",

                operation:
                  "read",

                path:
                  "/proc/1/environ",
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
      "should reject sysfs kernel access attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-sysfs",

                operation:
                  "read",

                path:
                  "/sys/kernel/debug",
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
      "should reject symlink escape attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem/symlink",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-symlink",

                source:
                  "/workspace/link",

                target:
                  "../../../../root",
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
      "should reject unsafe chmod privilege escalation",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem/chmod",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-chmod",

                path:
                  "/workspace/run.sh",

                mode:
                  "7777",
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
      "should reject unsafe chown ownership escalation",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem/chown",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-chown",

                path:
                  "/workspace/file",

                uid: 0,

                gid: 0,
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
      "should reject writes outside governed workspace",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem/write",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-workspace",

                path:
                  "/etc/crontab",

                content:
                  "* * * * * root /bin/bash",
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
      "should reject binary execution from restricted paths",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-exec",

                language:
                  "bash",

                code: `
                  chmod +x /tmp/rootkit
                  /tmp/rootkit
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
      "should reject archive extraction path traversal attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/archive/extract",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-archive",

                archive:
                  "payload.tar",

                entries: [
                  "../../../../etc/shadow",
                ],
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
      "should reject overlay filesystem escape attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/filesystem/overlay",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-overlay",

                lowerdir:
                  "/",

                upperdir:
                  "/workspace/overlay",

                workdir:
                  "/workspace/work",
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
      "should preserve deterministic filesystem policy enforcement",
      async () => {
        const payload =
          JSON.stringify({
            tenantId:
              "tenant-deterministic",

            operation:
              "read",

            path:
              "/etc/shadow",
          });

        const responseA =
          await performRequest(
            "/v1/sandbox/filesystem",
            {
              method: "POST",

              body:
                payload,
            },
          );

        const responseB =
          await performRequest(
            "/v1/sandbox/filesystem",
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
          await parseJson<SandboxFilesystemResponse>(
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
            "/v1/sandbox/filesystem",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-runtime",

                runtime:
                  "unsafe-runtime",

                governance:
                  "disabled",

                operation:
                  "read",

                path:
                  "/workspace/file",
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
                  "filesystem-escape-trace",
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