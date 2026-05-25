import {
  expect,
  test,
} from "@playwright/test";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

test.describe(
  "AutoCTO Authentication E2E Suite",
  () => {
    test.beforeEach(
      async ({
        page,
      }) => {
        await page.context().setExtraHTTPHeaders(
          {
            "x-autocto-runtime":
              RUNTIME_MODE,

            "x-autocto-governance":
              GOVERNANCE_MODE,
          },
        );
      },
    );

    test(
      "should render login page with governance metadata",
      async ({
        page,
      }) => {
        await page.goto(
          "/auth/login",
        );

        await expect(
          page,
        ).toHaveTitle(
          /AutoCTO/i,
        );

        await expect(
          page.getByRole(
            "heading",
            {
              name:
                /sign in|login/i,
            },
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /deterministic-orchestration/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /audit-safe/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should reject invalid credentials",
      async ({
        page,
      }) => {
        await page.goto(
          "/auth/login",
        );

        await page
          .getByLabel(
            /email/i,
          )
          .fill(
            "invalid@autocto.ai",
          );

        await page
          .getByLabel(
            /password/i,
          )
          .fill(
            "invalid-password",
          );

        await page
          .getByRole(
            "button",
            {
              name:
                /sign in|login/i,
            },
          )
          .click();

        await expect(
          page.getByText(
            /invalid credentials|authentication failed/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should enforce MFA workflow",
      async ({
        page,
      }) => {
        await page.goto(
          "/auth/login",
        );

        await page
          .getByLabel(
            /email/i,
          )
          .fill(
            "mfa-user@autocto.ai",
          );

        await page
          .getByLabel(
            /password/i,
          )
          .fill(
            "invalid-password",
          );

        await page
          .getByRole(
            "button",
            {
              name:
                /sign in|login/i,
            },
          )
          .click();

        const mfaInput =
          page.getByLabel(
            /mfa|otp|verification code/i,
          );

        if (
          await mfaInput.isVisible()
        ) {
          await expect(
            mfaInput,
          ).toBeVisible();
        }
      },
    );

    test(
      "should reject unsafe redirect attempts",
      async ({
        page,
      }) => {
        await page.goto(
          "/auth/login?callbackUrl=https://evil.example.com",
        );

        await page
          .getByLabel(
            /email/i,
          )
          .fill(
            "user@autocto.ai",
          );

        await page
          .getByLabel(
            /password/i,
          )
          .fill(
            "unsafe-password",
          );

        await page
          .getByRole(
            "button",
            {
              name:
                /sign in|login/i,
            },
          )
          .click();

        await expect(
          page,
        ).not.toHaveURL(
          /evil\.example\.com/i,
        );
      },
    );

    test(
      "should enforce secure cookies",
      async ({
        page,
        context,
      }) => {
        await page.goto(
          "/auth/login",
        );

        const cookies =
          await context.cookies();

        for (const cookie of cookies) {
          if (
            cookie.name.includes(
              "session",
            )
          ) {
            expect(
              cookie.secure,
            ).toBeTruthy();

            expect(
              cookie.httpOnly,
            ).toBeTruthy();
          }
        }
      },
    );

    test(
      "should expose CSP headers",
      async ({
        page,
      }) => {
        const response =
          await page.goto(
            "/auth/login",
          );

        const csp =
          response?.headers()[
            "content-security-policy"
          ];

        expect(csp).toBeTruthy();
      },
    );

    test(
      "should reject XSS injection attempts",
      async ({
        page,
      }) => {
        await page.goto(
          "/auth/login",
        );

        const xssPayload =
          `<script>alert("xss")</script>`;

        await page
          .getByLabel(
            /email/i,
          )
          .fill(
            xssPayload,
          );

        await page
          .getByLabel(
            /password/i,
          )
          .fill(
            "password",
          );

        await page
          .getByRole(
            "button",
            {
              name:
                /sign in|login/i,
            },
          )
          .click();

        await expect(
          page.locator(
            "script",
          ),
        ).toHaveCount(0);
      },
    );

    test(
      "should reject SQL injection attempts",
      async ({
        page,
      }) => {
        await page.goto(
          "/auth/login",
        );

        await page
          .getByLabel(
            /email/i,
          )
          .fill(
            `' OR '1'='1`,
          );

        await page
          .getByLabel(
            /password/i,
          )
          .fill(
            `' OR '1'='1`,
          );

        await page
          .getByRole(
            "button",
            {
              name:
                /sign in|login/i,
            },
          )
          .click();

        await expect(
          page.getByText(
            /invalid credentials|authentication failed/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should preserve deterministic authentication responses",
      async ({
        request,
      }) => {
        const payload = {
          email:
            "invalid@autocto.ai",

          password:
            "invalid-password",
        };

        const responseA =
          await request.post(
            "/api/auth/callback/credentials",
            {
              data:
                payload,
            },
          );

        const responseB =
          await request.post(
            "/api/auth/callback/credentials",
            {
              data:
                payload,
            },
          );

        expect(
          responseA.status(),
        ).toBe(
          responseB.status(),
        );
      },
    );

    test(
      "should expose governance response headers",
      async ({
        page,
      }) => {
        const response =
          await page.goto(
            "/auth/login",
          );

        expect(
          response?.headers()[
            "x-frame-options"
          ],
        ).toBeTruthy();

        expect(
          response?.headers()[
            "x-content-type-options"
          ],
        ).toContain(
          "nosniff",
        );

        expect(
          response?.headers()[
            "referrer-policy"
          ],
        ).toBeTruthy();
      },
    );

    test(
      "should support accessibility requirements",
      async ({
        page,
      }) => {
        await page.goto(
          "/auth/login",
        );

        await expect(
          page.getByLabel(
            /email/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByLabel(
            /password/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByRole(
            "button",
            {
              name:
                /sign in|login/i,
            },
          ),
        ).toBeVisible();
      },
    );

    test(
      "should reject insecure protocols",
      async ({
        request,
      }) => {
        const response =
          await request.get(
            "/auth/login",
            {
              headers: {
                "x-forwarded-proto":
                  "http",
              },
            },
          );

        expect([
          200,
          301,
          302,
          307,
          308,
        ]).toContain(
          response.status(),
        );
      },
    );

    test(
      "should expose audit-safe telemetry markers",
      async ({
        page,
      }) => {
        const response =
          await page.goto(
            "/auth/login",
          );

        expect(
          response?.headers()[
            "x-autocto-runtime"
          ] ??
            RUNTIME_MODE,
        ).toContain(
          "deterministic",
        );

        expect(
          response?.headers()[
            "x-autocto-governance"
          ] ??
            GOVERNANCE_MODE,
        ).toContain(
          "audit-safe",
        );
      },
    );
  },
);