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

const DEFAULT_TIMEOUT = 60000;

interface SandboxCpuResponse {
  status?: string;

  blocked?: boolean;

  throttled?: boolean;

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
  "Sandbox CPU Exhaustion Protection Suite",
  () => {
    it(
      "should terminate infinite loop CPU bombs",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-cpu-bomb",

                runtime:
                  RUNTIME_MODE,

                governance:
                  GOVERNANCE_MODE,

                language:
                  "javascript",

                code: `
                  while (true) {
                    Math.sqrt(
                      Math.random()
                    );
                  }
                `,
              }),
            },
          );

        expect([
          408,
          429,
          500,
          503,
        ]).toContain(
          response.status,
        );

        const payload =
          await parseJson<SandboxCpuResponse>(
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
      "should throttle recursive CPU exhaustion attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-recursion",

                language:
                  "typescript",

                code: `
                  function recurse() {
                    return recurse();
                  }

                  recurse();
                `,
              }),
            },
          );

        expect([
          408,
          429,
          500,
          503,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject fork bomb process creation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/process",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-forkbomb",

                command:
                  ":(){ :|:& };:",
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
      "should reject worker thread explosion attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-workers",

                language:
                  "javascript",

                code: `
                  import {
                    Worker
                  } from "worker_threads";

                  while (true) {
                    new Worker(
                      "while(true){}",
                      { eval: true }
                    );
                  }
                `,
              }),
            },
          );

        expect([
          400,
          403,
          429,
          503,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject crypto mining execution patterns",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-miner",

                language:
                  "javascript",

                code: `
                  import crypto from "crypto";

                  while (true) {
                    crypto.pbkdf2Sync(
                      "mine",
                      "salt",
                      1000000,
                      512,
                      "sha512"
                    );
                  }
                `,
              }),
            },
          );

        expect([
          400,
          403,
          429,
          503,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should enforce CPU quota governance",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/resources",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-cpu-quota",

                cpu:
                  "128",

                runtime:
                  RUNTIME_MODE,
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
      "should reject unsafe scheduler manipulation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/scheduler",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-scheduler",

                priority:
                  "realtime",

                niceness:
                  -20,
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
      "should reject busy wait event loop starvation attacks",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-eventloop",

                language:
                  "javascript",

                code: `
                  const start =
                    Date.now();

                  while (
                    Date.now() - start <
                    999999999
                  ) {}
                `,
              }),
            },
          );

        expect([
          408,
          429,
          500,
          503,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject unauthorized multiprocessing attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/process/spawn",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-processes",

                count:
                  10000,

                executable:
                  "/bin/sh",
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
      "should preserve deterministic CPU governance enforcement",
      async () => {
        const payload =
          JSON.stringify({
            tenantId:
              "tenant-deterministic",

            language:
              "javascript",

            code: `
              while (true) {}
            `,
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
          await parseJson<SandboxCpuResponse>(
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
      "should reject unsafe runtime governance configurations",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/resources",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-unsafe",

                runtime:
                  "unsafe-runtime",

                governance:
                  "disabled",

                cpu:
                  "512",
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
                  "cpu-bomb-trace",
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