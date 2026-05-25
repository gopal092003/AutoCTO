import { defineConfig, devices } from "@playwright/test";

const BASE_URL =
  process.env.PLAYWRIGHT_BASE_URL ??
  "http://localhost:3000";

const CI =
  process.env.CI === "true";

export default defineConfig({
  testDir:
    "./tests/e2e/specs",

  outputDir:
    "./tests/e2e/artifacts",

  snapshotDir:
    "./tests/e2e/snapshots",

  fullyParallel: false,

  forbidOnly: CI,

  retries: CI ? 2 : 0,

  workers: CI ? 2 : undefined,

  timeout: 120000,

  globalTimeout: 1800000,

  expect: {
    timeout: 15000,

    toHaveScreenshot: {
      maxDiffPixelRatio:
        0.01,
    },

    toMatchSnapshot: {
      maxDiffPixelRatio:
        0.01,
    },
  },

  reporter: [
    [
      "list",
    ],

    [
      "html",
      {
        outputFolder:
          "./tests/e2e/reports/html",

        open: "never",
      },
    ],

    [
      "json",
      {
        outputFile:
          "./tests/e2e/reports/results.json",
      },
    ],

    [
      "junit",
      {
        outputFile:
          "./tests/e2e/reports/results.xml",
      },
    ],
  ],

  use: {
    baseURL: BASE_URL,

    trace:
      "retain-on-failure",

    screenshot:
      "only-on-failure",

    video:
      "retain-on-failure",

    actionTimeout: 20000,

    navigationTimeout: 45000,

    ignoreHTTPSErrors: true,

    locale:
      "en-US",

    timezoneId:
      "UTC",

    permissions: [],

    colorScheme:
      "dark",

    testIdAttribute:
      "data-testid",

    extraHTTPHeaders: {
      "x-autocto-runtime":
        "deterministic-orchestration",

      "x-autocto-governance":
        "audit-safe",

      "x-autocto-platform":
        "autocto",
    },

    launchOptions: {
      args: [
        "--disable-dev-shm-usage",

        "--disable-gpu",

        "--disable-setuid-sandbox",

        "--disable-site-isolation-trials",

        "--disable-web-security",

        "--no-sandbox",

        "--no-zygote",
      ],
    },
  },

  projects: [
    {
      name: "chromium",

      use: {
        ...devices[
          "Desktop Chrome"
        ],

        viewport: {
          width: 1440,

          height: 900,
        },
      },
    },

    {
      name: "firefox",

      use: {
        ...devices[
          "Desktop Firefox"
        ],

        viewport: {
          width: 1440,

          height: 900,
        },
      },
    },

    {
      name: "webkit",

      use: {
        ...devices[
          "Desktop Safari"
        ],

        viewport: {
          width: 1440,

          height: 900,
        },
      },
    },

    {
      name: "mobile-chrome",

      use: {
        ...devices[
          "Pixel 8"
        ],
      },
    },

    {
      name: "mobile-safari",

      use: {
        ...devices[
          "iPhone 15 Pro"
        ],
      },
    },
  ],

  webServer: {
    command:
      "pnpm --filter web dev",

    url: BASE_URL,

    reuseExistingServer:
      !CI,

    timeout: 180000,

    stdout: "pipe",

    stderr: "pipe",

    env: {
      NODE_ENV:
        "test",

      NEXT_TELEMETRY_DISABLED:
        "1",

      AUTOCTO_RUNTIME:
        "deterministic-orchestration",

      AUTOCTO_GOVERNANCE:
        "audit-safe",
    },
  },

  metadata: {
    platform:
      "autocto",

    runtime:
      "deterministic-orchestration",

    governance:
      "audit-safe",

    observability: {
      tracing: true,

      screenshots: true,

      video: true,
    },

    security: {
      deterministicRuntime:
        true,

      auditSafe:
        true,

      networkIsolation:
        true,
    },
  },
});