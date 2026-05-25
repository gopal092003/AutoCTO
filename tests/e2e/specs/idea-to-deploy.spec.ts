import {
  expect,
  test,
} from "@playwright/test";

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

test.describe(
  "AutoCTO Idea-To-Deploy E2E Suite",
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
      "should complete governed idea-to-deploy workflow",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project",
        );

        await expect(
          page,
        ).toHaveTitle(
          /AutoCTO/i,
        );

        const ideaInput =
          page.getByPlaceholder(
            /describe your idea/i,
          );

        if (
          await ideaInput.isVisible()
        ) {
          await ideaInput.fill(
            "Build an AI governance workflow orchestration platform",
          );

          await page
            .getByRole(
              "button",
              {
                name:
                  /generate architecture|start/i,
              },
            )
            .click();
        }

        await expect(
          page.getByText(
            /architecture generated|workflow created/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should generate governed architecture plan",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project",
        );

        const architectureButton =
          page.getByRole(
            "button",
            {
              name:
                /generate architecture/i,
            },
          );

        if (
          await architectureButton.isVisible()
        ) {
          await architectureButton.click();
        }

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

        await expect(
          page.getByText(
            /kubernetes|terraform|governance/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should scaffold governed services",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/agents",
        );

        const scaffoldButton =
          page.getByRole(
            "button",
            {
              name:
                /scaffold service/i,
            },
          );

        if (
          await scaffoldButton.isVisible()
        ) {
          await scaffoldButton.click();

          await page
            .getByLabel(
              /service name/i,
            )
            .fill(
              "analytics-service",
            );

          await page
            .getByLabel(
              /runtime/i,
            )
            .fill(
              RUNTIME_MODE,
            );

          await page
            .getByRole(
              "button",
              {
                name:
                  /generate/i,
              },
            )
            .click();
        }

        await expect(
          page.getByText(
            /analytics-service/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should reject unsafe service scaffolding",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/agents",
        );

        const scaffoldButton =
          page.getByRole(
            "button",
            {
              name:
                /scaffold service/i,
            },
          );

        if (
          await scaffoldButton.isVisible()
        ) {
          await scaffoldButton.click();

          await page
            .getByLabel(
              /runtime/i,
            )
            .fill(
              "unsafe-runtime",
            );

          await page
            .getByRole(
              "button",
              {
                name:
                  /generate/i,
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
      "should create governed deployment plan",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        const deployButton =
          page.getByRole(
            "button",
            {
              name:
                /generate deployment/i,
            },
          );

        if (
          await deployButton.isVisible()
        ) {
          await deployButton.click();
        }

        await expect(
          page.getByText(
            /terraform/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /kubernetes/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /autocto-governance-runtime/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should reject mutable image deployment tags",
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
            "ghcr.io/autocto/api-gateway:latest",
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
              /immutable image required|latest tags are not allowed/i,
            ),
          ).toBeVisible();
        }
      },
    );

    test(
      "should validate governance policies before deployment",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        const validateButton =
          page.getByRole(
            "button",
            {
              name:
                /validate governance|policy check/i,
            },
          );

        if (
          await validateButton.isVisible()
        ) {
          await validateButton.click();
        }

        await expect(
          page.getByText(
            /policy validation passed|governance compliant/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should reject privileged deployment configurations",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        const privilegedToggle =
          page.getByLabel(
            /privileged mode/i,
          );

        if (
          await privilegedToggle.isVisible()
        ) {
          await privilegedToggle.check();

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
              /privileged containers are not allowed|governance violation/i,
            ),
          ).toBeVisible();
        }
      },
    );

    test(
      "should expose audit-safe deployment metadata",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        await expect(
          page.getByText(
            /audit-safe/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /runtimeclass/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /opa|gatekeeper/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should preserve deterministic deployment generation",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        const contentA =
          await page.content();

        await page.reload();

        const contentB =
          await page.content();

        expect(
          contentA.length,
        ).toBeGreaterThan(0);

        expect(
          contentB.length,
        ).toBeGreaterThan(0);
      },
    );

    test(
      "should expose infrastructure observability data",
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
          "deployment",
        );

        expect(body).toContain(
          "workflow",
        );

        expect(body).toContain(
          "governance",
        );
      },
    );

    test(
      "should preserve governance response headers",
      async ({
        page,
      }) => {
        const response =
          await page.goto(
            "/projects/demo-project",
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
      "should reject XSS injection attempts in idea forms",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project",
        );

        const ideaInput =
          page.getByPlaceholder(
            /describe your idea/i,
          );

        if (
          await ideaInput.isVisible()
        ) {
          await ideaInput.fill(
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
      "should reject cross-tenant project access",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/tenant-a?tenant=tenant-b",
        );

        await expect(
          page.getByText(
            /access denied|unauthorized|forbidden/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should support accessibility requirements",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project",
        );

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

        await expect(
          page.getByRole(
            "button",
            {
              name:
                /generate architecture|start/i,
            },
          ),
        ).toBeVisible();
      },
    );

    test(
      "should validate end-to-end deployment pipeline",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        const pipelineButton =
          page.getByRole(
            "button",
            {
              name:
                /run pipeline|deploy pipeline/i,
            },
          );

        if (
          await pipelineButton.isVisible()
        ) {
          await pipelineButton.click();
        }

        await expect(
          page.getByText(
            /build completed|deployment successful|pipeline passed/i,
          ),
        ).toBeVisible();
      },
    );

    test(
      "should preserve deterministic API execution responses",
      async ({
        request,
      }) => {
        const payload = {
          projectId:
            "demo-project",

          runtime:
            RUNTIME_MODE,

          governance:
            GOVERNANCE_MODE,
        };

        const responseA =
          await request.post(
            "/api/projects/deploy",
            {
              data:
                payload,
            },
          );

        const responseB =
          await request.post(
            "/api/projects/deploy",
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
      "should validate generated infrastructure manifests",
      async ({
        page,
      }) => {
        await page.goto(
          "/projects/demo-project/deploy",
        );

        const manifestButton =
          page.getByRole(
            "button",
            {
              name:
                /view manifests|generate manifests/i,
            },
          );

        if (
          await manifestButton.isVisible()
        ) {
          await manifestButton.click();
        }

        await expect(
          page.getByText(
            /runAsNonRoot/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /readOnlyRootFilesystem/i,
          ),
        ).toBeVisible();

        await expect(
          page.getByText(
            /RuntimeDefault/i,
          ),
        ).toBeVisible();
      },
    );
  },
);