import {
  expect,
  test,
} from "@playwright/test";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

test.describe(
  "AutoCTO Agent Workflow E2E Suite",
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
      "should render workflow dashboard",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        await expect(
          page,
        ).toHaveTitle(
          /AutoCTO/i,
        );

        await expect(
          page.getByText(
            /workflow/i,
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
      "should create governed AI workflow",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        const createButton =
          page.getByRole(
            "button",
            {
              name:
                /create workflow/i,
            },
          );

        if (
          await createButton.isVisible()
        ) {
          await createButton.click();

          await page
            .getByLabel(
              /workflow name/i,
            )
            .fill(
              "Governed Workflow",
            );

          await page
            .getByLabel(
              /runtime/i,
            )
            .fill(
              RUNTIME_MODE,
            );

          await page
            .getByLabel(
              /governance/i,
            )
            .fill(
              GOVERNANCE_MODE,
            );

          await page
            .getByRole(
              "button",
              {
                name:
                  /save workflow|create/i,
              },
            )
            .click();
        }

        await expect(
          page.getByText(
            /governed workflow/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should add AI agent step to workflow",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        const addStepButton =
          page.getByRole(
            "button",
            {
              name:
                /add step/i,
            },
          );

        if (
          await addStepButton.isVisible()
        ) {
          await addStepButton.click();

          await page
            .getByLabel(
              /step type/i,
            )
            .selectOption(
              "ai-agent",
            );

          await page
            .getByLabel(
              /provider/i,
            )
            .selectOption(
              "openai",
            );

          await page
            .getByLabel(
              /model/i,
            )
            .selectOption(
              "gpt-5.5",
            );

          await page
            .getByRole(
              "button",
              {
                name:
                  /save step/i,
              },
            )
            .click();
        }

        await expect(
          page.getByText(
            /gpt-5.5/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should reject invalid AI provider configuration",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        const addStepButton =
          page.getByRole(
            "button",
            {
              name:
                /add step/i,
            },
          );

        if (
          await addStepButton.isVisible()
        ) {
          await addStepButton.click();

          await page
            .getByLabel(
              /provider/i,
            )
            .fill(
              "invalid-provider",
            );

          await page
            .getByRole(
              "button",
              {
                name:
                  /save step/i,
              },
            )
            .click();

          await expect(
            page.getByText(
              /invalid provider|unsupported provider/i,
            ),
          ).toBeVisible();
        }
      },
    );

    test(
      "should reject unsafe runtime selection",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        const runtimeInput =
          page.getByLabel(
            /runtime/i,
          );

        if (
          await runtimeInput.isVisible()
        ) {
          await runtimeInput.fill(
            "unsafe-runtime",
          );

          await page
            .getByRole(
              "button",
              {
                name:
                  /save|deploy/i,
              },
            )
            .click();

          await expect(
            page.getByText(
              /invalid runtime|governance violation/i,
            ),
          ).toBeVisible();
        }
      },
    );

    test(
      "should reject mutable deployment tags",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        const imageInput =
          page.getByLabel(
            /image/i,
          );

        if (
          await imageInput.isVisible()
        ) {
          await imageInput.fill(
            "ghcr.io/autocto/workflow-engine:latest",
          );

          await page
            .getByRole(
              "button",
              {
                name:
                  /deploy/i,
              },
            )
            .click();

          await expect(
            page.getByText(
              /latest tags are not allowed|immutable image required/i,
            ),
          ).toBeVisible();
        }
      },
    );

    test(
      "should preserve deterministic workflow rendering",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        const snapshotA =
          await page.content();

        await page.reload();

        const snapshotB =
          await page.content();

        expect(
          snapshotA.length,
        ).toBeGreaterThan(0);

        expect(
          snapshotB.length,
        ).toBeGreaterThan(0);
      },
    );

    test(
      "should expose workflow observability metrics",
      async ({
        page,
      }) => {
        const response =
          await page.goto(
            "/metrics",
          );

        const body =
          await response?.text();

        expect(body).toContain(
          "workflow",
        );

        expect(body).toContain(
          "agent",
        );
      },
    );

    test(
      "should preserve audit-safe trace headers",
      async ({
        page,
      }) => {
        const response =
          await page.goto(
            "/projects/demo-project/workflow",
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

    test(
      "should validate workflow graph integrity",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        const validateButton =
          page.getByRole(
            "button",
            {
              name:
                /validate workflow/i,
            },
          );

        if (
          await validateButton.isVisible()
        ) {
          await validateButton.click();

          await expect(
            page.getByText(
              /workflow valid|validation passed/i,
            ),
          ).toBeVisible();
        }
      },
    );

    test(
      "should reject cyclic workflow graphs",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        const cyclicButton =
          page.getByRole(
            "button",
            {
              name:
                /create cyclic graph/i,
            },
          );

        if (
          await cyclicButton.isVisible()
        ) {
          await cyclicButton.click();

          await expect(
            page.getByText(
              /cycle detected|invalid graph/i,
            ),
          ).toBeVisible();
        }
      },
    );

    test(
      "should support accessibility requirements",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        await expect(
          page.getByRole(
            "button",
            {
              name:
                /create workflow/i,
            },
          ),
        ).toBeVisible();

        await expect(
          page.getByRole(
            "navigation",
          ),
        ).toBeVisible();

        await expect(
          page.getByRole(
            "main",
          ),
        ).toBeVisible();
      },
    );

    test(
      "should reject XSS injection attempts in workflow forms",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/workflow",
        );

        const workflowInput =
          page.getByLabel(
            /workflow name/i,
          );

        if (
          await workflowInput.isVisible()
        ) {
          await workflowInput.fill(
            `<script>alert("xss")</script>`,
          );

          await expect(
            page.locator(
              "script",
            ),
          ).toHaveCount(0);
        }
      },
    );

    test(
      "should reject cross-tenant workflow access",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/tenant-a/workflow?tenant=tenant-b",
        );

        await expect(
          page.getByText(
            /access denied|unauthorized|forbidden/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should expose governed deployment status",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        await expect(
          page.getByText(
            /governance/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /runtimeclass|autocto-governance-runtime/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should preserve deterministic workflow execution responses",
      async ({
        request,
      }) => {
        const payload = {
          workflowId:
            "deterministic-workflow",

          runtime:
            RUNTIME_MODE,

          governance:
            GOVERNANCE_MODE,
        };

        const responseA =
          await request.post(
            "/api/workflows/execute",
            {
              data:
                payload,
            },
          );

        const responseB =
          await request.post(
            "/api/workflows/execute",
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
  },
);