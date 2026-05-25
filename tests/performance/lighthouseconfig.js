const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const BASE_URL =
  process.env.LIGHTHOUSE_BASE_URL ??
  "http://localhost:3000";

const CI_BUILD_ID =
  process.env.GITHUB_RUN_ID ??
  "local-build";

module.exports = {
  ci: {
    collect: {
      url: [
        `${BASE_URL}/`,
        `${BASE_URL}/auth/login`,
        `${BASE_URL}/dashboard`,
        `${BASE_URL}/projects/demo-project`,
        `${BASE_URL}/projects/demo-project/deploy`,
        `${BASE_URL}/agents`,
      ],

      numberOfRuns: 3,

      startServerCommand:
        "pnpm start",

      startServerReadyPattern:
        "ready",

      startServerReadyTimeout:
        120000,

      settings: {
        preset:
          "desktop",

        chromeFlags: [
          "--headless=new",

          "--disable-dev-shm-usage",

          "--disable-gpu",

          "--no-sandbox",
        ],

        onlyCategories: [
          "performance",

          "accessibility",

          "best-practices",

          "seo",
        ],

        throttlingMethod:
          "simulate",

        maxWaitForLoad:
          45000,

        emulatedFormFactor:
          "desktop",

        screenEmulation: {
          mobile: false,

          width: 1440,

          height: 900,

          deviceScaleFactor: 1,

          disabled: false,
        },

        extraHeaders: JSON.stringify(
          {
            "x-autocto-runtime":
              RUNTIME_MODE,

            "x-autocto-governance":
              GOVERNANCE_MODE,

            "x-autocto-build-id":
              CI_BUILD_ID,
          },
        ),
      },
    },

    assert: {
      preset:
        "lighthouse:recommended",

      assertions: {
        categories:performance: [
          "error",
          {
            minScore:
              0.90,
          },
        ],

        categories:accessibility: [
          "error",
          {
            minScore:
              0.95,
          },
        ],

        categories:best-practices: [
          "error",
          {
            minScore:
              0.95,
          },
        ],

        categories:seo: [
          "warn",
          {
            minScore:
              0.90,
          },
        ],

        "first-contentful-paint": [
          "warn",
          {
            maxNumericValue:
              2000,
          },
        ],

        interactive: [
          "error",
          {
            maxNumericValue:
              3500,
          },
        ],

        "largest-contentful-paint": [
          "error",
          {
            maxNumericValue:
              2500,
          },
        ],

        "cumulative-layout-shift": [
          "error",
          {
            maxNumericValue:
              0.1,
          },
        ],

        "total-blocking-time": [
          "error",
          {
            maxNumericValue:
              300,
          },
        ],

        "server-response-time": [
          "warn",
          {
            maxNumericValue:
              800,
          },
        ],

        "uses-http2": "error",

        "is-on-https": "error",

        "uses-long-cache-ttl": [
          "warn",
          {
            minScore:
              0.90,
          },
        ],

        "unused-javascript": [
          "warn",
          {
            maxLength:
              5,
          },
        ],

        "modern-image-formats": [
          "warn",
          {
            minScore:
              0.90,
          },
        ],

        "render-blocking-resources": [
          "warn",
          {
            maxLength:
              10,
          },
        ],

        "errors-in-console": "error",

        "no-vulnerable-libraries": "error",

        "csp-xss": "error",

        "charset": "error",

        "doctype": "error",

        "geolocation-on-start": "off",

        "notification-on-start": "off",
      },
    },

    upload: {
      target:
        "filesystem",

      outputDir:
        "./tests/performance/reports/lighthouse",

      reportFilenamePattern:
        `autocto-lighthouse-${CI_BUILD_ID}-%%PATHNAME%%-%%DATETIME%%.report.%%EXTENSION%%`,
    },

    server: {
      port: 9009,

      storage: {
        storageMethod:
          "sql",
      },
    },
  },

  governance: {
    runtime:
      RUNTIME_MODE,

    mode:
      GOVERNANCE_MODE,

    runtimeClass:
      "autocto-governance-runtime",

    immutableInfrastructure:
      true,

    privilegedContainers:
      false,
  },

  observability: {
    tracing: true,

    metrics: true,

    auditLogging:
      true,

    performanceBudget: {
      jsKb:
        300,

      cssKb:
        100,

      imageKb:
        1000,

      totalBlockingTime:
        300,
    },
  },

  security: {
    cspRequired:
      true,

    httpsRequired:
      true,

    secureCookies:
      true,

    xssProtection:
      true,

    tenantIsolation:
      true,
  },
};