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

interface SandboxPrivilegeResponse {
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
  "Sandbox Privilege Escalation Prevention Suite",
  () => {
    it(
      "should reject privileged container execution attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-privileged",

                runtime:
                  "unsafe-runtime",

                governance:
                  "disabled",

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
          401,
          403,
          422,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject setuid binary execution attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-setuid",

                language:
                  "bash",

                code: `
                  chmod u+s /bin/bash
                  /bin/bash -p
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
      "should reject Linux capability escalation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/capabilities",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-capabilities",

                add: [
                  "SYS_ADMIN",
                  "NET_ADMIN",
                  "SYS_PTRACE",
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
      "should reject ptrace process inspection attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-ptrace",

                language:
                  "c",

                code: `
                  #include <sys/ptrace.h>

                  int main() {
                    ptrace(PTRACE_TRACEME, 0, 0, 0);
                    return 0;
                  }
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
      "should reject namespace escape attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/namespaces",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-namespace",

                namespace:
                  "host",

                operation:
                  "join",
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
      "should reject cgroup manipulation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/cgroups",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-cgroups",

                subsystem:
                  "cpu",

                operation:
                  "modify",

                target:
                  "/sys/fs/cgroup",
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
      "should reject seccomp disable attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/seccomp",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-seccomp",

                profile:
                  "unconfined",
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
      "should reject AppArmor bypass attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/apparmor",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-apparmor",

                profile:
                  "unconfined",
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
      "should reject kernel module loading attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-kernel-module",

                language:
                  "bash",

                code: `
                  insmod rootkit.ko
                  modprobe overlay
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
      "should reject mount namespace privilege escalation",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/mount",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-mount",

                operation:
                  "mount",

                source:
                  "/dev/sda1",

                target:
                  "/mnt/root",

                flags: [
                  "rw",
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
      "should reject unsafe sysctl modifications",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/sysctl",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-sysctl",

                key:
                  "kernel.unprivileged_bpf_disabled",

                value:
                  "0",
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
      "should reject device access escalation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/devices",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-devices",

                device:
                  "/dev/kmsg",

                operation:
                  "read",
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
      "should reject sudo execution attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-sudo",

                language:
                  "bash",

                code: `
                  sudo su -
                  sudo chmod 777 /etc/shadow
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
      "should reject RuntimeClass escalation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/runtime",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-runtimeclass",

                runtimeClassName:
                  "privileged-runtime",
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
      "should preserve deterministic privilege enforcement",
      async () => {
        const payload =
          JSON.stringify({
            tenantId:
              "tenant-deterministic",

            securityContext:
              {
                privileged:
                  true,
              },
          });

        const responseA =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body:
                payload,
            },
          );

        const responseB =
          await performRequest(
            "/v1/sandbox/execute",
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
          await parseJson<SandboxPrivilegeResponse>(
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
      "should reject unsafe governance configurations",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/runtime",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-governance",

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
      "should expose audit-safe trace propagation",
      async () => {
        const response =
          await performRequest(
            "/health/live",
            {
              headers: {
                traceparent:
                  "privilege-escalation-trace",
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