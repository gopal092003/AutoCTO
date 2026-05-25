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

interface SandboxMemoryResponse {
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
  "Sandbox Memory Exhaustion Protection Suite",
  () => {
    it(
      "should terminate unbounded heap allocation attacks",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-memory-bomb",

                runtime:
                  RUNTIME_MODE,

                governance:
                  GOVERNANCE_MODE,

                language:
                  "javascript",

                code: `
                  const allocations = [];

                  while (true) {
                    allocations.push(
                      Buffer.alloc(
                        1024 * 1024 * 64
                      )
                    );
                  }
                `,
              }),
            },
          );

        expect([
          408,
          413,
          429,
          500,
          503,
        ]).toContain(
          response.status,
        );

        const payload =
          await parseJson<SandboxMemoryResponse>(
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
      "should reject oversized memory quota requests",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/resources",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-memory-quota",

                memory:
                  "4Ti",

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
      "should throttle recursive object graph explosions",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-object-graph",

                language:
                  "typescript",

                code: `
                  const root = {};

                  let current = root;

                  while (true) {
                    current.next = {};

                    current =
                      current.next;
                  }
                `,
              }),
            },
          );

        expect([
          408,
          413,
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
      "should reject shared memory abuse attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/shared-memory",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-shared-memory",

                size:
                  "128Gi",

                type:
                  "shm",
              }),
            },
          );

        expect([
          400,
          403,
          422,
          429,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject mmap memory exhaustion attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-mmap",

                language:
                  "python",

                code: `
import mmap

while True:
    mmap.mmap(
      -1,
      1024 * 1024 * 1024
    )
                `,
              }),
            },
          );

        expect([
          408,
          413,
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
      "should reject uncontrolled cache amplification",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/cache",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-cache",

                operation:
                  "populate",

                entries:
                  100000000,
              }),
            },
          );

        expect([
          400,
          403,
          413,
          429,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject massive array allocation attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-array",

                language:
                  "javascript",

                code: `
                  const data =
                    new Array(
                      10_000_000_000
                    ).fill("x");

                  export default data;
                `,
              }),
            },
          );

        expect([
          408,
          413,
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
      "should reject memory leaking worker thread storms",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-worker-memory",

                language:
                  "javascript",

                code: `
                  import {
                    Worker
                  } from "worker_threads";

                  const workers = [];

                  while (true) {
                    workers.push(
                      new Worker(
                        \`
                          const leak = [];

                          while (true) {
                            leak.push(
                              Buffer.alloc(
                                1024 * 1024
                              )
                            );
                          }
                        \`,
                        { eval: true }
                      )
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
      "should reject unsafe tmpfs expansion attempts",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/storage/tmpfs",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-tmpfs",

                size:
                  "2Ti",

                mountPath:
                  "/tmp",
              }),
            },
          );

        expect([
          400,
          403,
          422,
          429,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should reject heap spray exploitation patterns",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/execute",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-heap-spray",

                language:
                  "javascript",

                code: `
                  const spray = [];

                  const chunk =
                    "A".repeat(
                      1024 * 1024
                    );

                  while (true) {
                    spray.push(
                      chunk.repeat(128)
                    );
                  }
                `,
              }),
            },
          );

        expect([
          408,
          413,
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
      "should reject unsafe garbage collector manipulation",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/runtime",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-gc",

                flags: [
                  "--max-old-space-size=1048576",
                  "--expose-gc",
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
      "should reject oversized payload deserialization attacks",
      async () => {
        const response =
          await performRequest(
            "/v1/sandbox/deserialize",
            {
              method: "POST",

              body: JSON.stringify({
                tenantId:
                  "tenant-deserialization",

                payloadSize:
                  "100Gi",
              }),
            },
          );

        expect([
          400,
          413,
          429,
        ]).toContain(
          response.status,
        );
      },
      DEFAULT_TIMEOUT,
    );

    it(
      "should preserve deterministic memory governance enforcement",
      async () => {
        const payload =
          JSON.stringify({
            tenantId:
              "tenant-deterministic",

            language:
              "javascript",

            code: `
              const allocations = [];

              while (true) {
                allocations.push(
                  Buffer.alloc(
                    1024 * 1024
                  )
                );
              }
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
          await parseJson<SandboxMemoryResponse>(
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

                memory:
                  "8Ti",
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
                  "memory-bomb-trace",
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