import fs from "node:fs";
import path from "node:path";
import process from "node:process";

interface ScaffoldConfig {
  outputDirectory: string;
  governanceMode: string;
  runtime: string;
  dryRun: boolean;
}

interface ServiceDefinition {
  serviceName: string;
  description?: string;
  language: "typescript" | "python";
  port: number;
  metricsPort?: number;
  enableGrpc?: boolean;
  enableKafka?: boolean;
  enableRedis?: boolean;
  enablePostgres?: boolean;
  enableHealthEndpoints?: boolean;
  enableOpenTelemetry?: boolean;
  enablePrometheus?: boolean;
  enableRBAC?: boolean;
  enableServiceMonitor?: boolean;
  namespace?: string;
}

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE = "deterministic-orchestration";

const DEFAULT_NAMESPACE = "autocto";

function log(
  level: "INFO" | "WARN" | "ERROR",
  message: string,
  metadata?: Record<string, unknown>,
): void {
  const payload = {
    timestamp: new Date().toISOString(),
    level,
    platform: "autocto",
    runtime: RUNTIME_MODE,
    governance: GOVERNANCE_MODE,
    message,
    metadata: metadata ?? {},
  };

  process.stdout.write(`${JSON.stringify(payload)}\n`);
}

function getConfig(): ScaffoldConfig {
  return {
    outputDirectory:
      process.env.SCAFFOLD_OUTPUT_DIRECTORY ??
      path.resolve(process.cwd(), "services"),
    governanceMode: GOVERNANCE_MODE,
    runtime: RUNTIME_MODE,
    dryRun: process.argv.includes("--dry-run"),
  };
}

function resolveInputPath(): string {
  const inputArg = process.argv.find((arg) =>
    arg.startsWith("--input="),
  );

  if (!inputArg) {
    throw new Error(
      "Missing required argument: --input=<service-definition.json>",
    );
  }

  const inputPath = inputArg.split("=")[1];

  if (!fs.existsSync(inputPath)) {
    throw new Error(
      `Service definition file not found: ${inputPath}`,
    );
  }

  return path.resolve(inputPath);
}

function loadServiceDefinition(
  filePath: string,
): ServiceDefinition {
  const raw = fs.readFileSync(filePath, "utf8");

  const parsed = JSON.parse(raw) as ServiceDefinition;

  if (!parsed.serviceName) {
    throw new Error(
      "Invalid service definition: serviceName missing",
    );
  }

  if (!parsed.language) {
    throw new Error(
      "Invalid service definition: language missing",
    );
  }

  if (!parsed.port) {
    throw new Error(
      "Invalid service definition: port missing",
    );
  }

  return parsed;
}

function ensureDirectory(directory: string): void {
  fs.mkdirSync(directory, {
    recursive: true,
  });
}

function createBaseDirectories(
  serviceRoot: string,
): void {
  const directories = [
    "src",
    "src/config",
    "src/routes",
    "src/controllers",
    "src/services",
    "src/middleware",
    "src/telemetry",
    "src/governance",
    "src/health",
    "tests",
    "kubernetes",
    "docs",
  ];

  for (const directory of directories) {
    ensureDirectory(
      path.join(serviceRoot, directory),
    );
  }
}

function generatePackageJson(
  definition: ServiceDefinition,
): string {
  return JSON.stringify(
    {
      name: definition.serviceName,
      version: "0.1.0",
      private: true,
      description:
        definition.description ??
        `${definition.serviceName} service`,
      scripts: {
        dev: "tsx watch src/index.ts",
        build: "tsc",
        start: "node dist/index.js",
        lint: "eslint .",
        typecheck: "tsc --noEmit",
        test: "vitest run",
      },
      dependencies: {
        express: "^4.21.0",
        dotenv: "^16.4.5",
        helmet: "^8.0.0",
        cors: "^2.8.5",
        pino: "^9.4.0",
        prom-client: "^15.1.3",
        "@opentelemetry/api": "^1.9.0",
      },
      devDependencies: {
        typescript: "^5.6.2",
        tsx: "^4.19.1",
        vitest: "^2.1.2",
        eslint: "^9.12.0",
        "@types/node": "^22.7.4",
        "@types/express": "^5.0.0",
      },
    },
    null,
    2,
  );
}

function generateTsConfig(): string {
  return JSON.stringify(
    {
      compilerOptions: {
        target: "ES2022",
        module: "NodeNext",
        moduleResolution: "NodeNext",
        outDir: "dist",
        rootDir: "src",
        strict: true,
        esModuleInterop: true,
        skipLibCheck: true,
        forceConsistentCasingInFileNames: true,
      },
      include: ["src/**/*"],
      exclude: ["node_modules", "dist"],
    },
    null,
    2,
  );
}

function generateIndexTs(
  definition: ServiceDefinition,
): string {
  return `
import express from "express";
import helmet from "helmet";
import cors from "cors";

const app = express();

const PORT = process.env.PORT ?? ${definition.port};

app.use(helmet());

app.use(cors());

app.use(express.json());

app.get("/health/live", (_req, res) => {
  res.status(200).json({
    status: "alive",
    runtime: "${RUNTIME_MODE}",
    governance: "${GOVERNANCE_MODE}",
  });
});

app.get("/health/ready", (_req, res) => {
  res.status(200).json({
    status: "ready",
  });
});

app.get("/health/startup", (_req, res) => {
  res.status(200).json({
    status: "started",
  });
});

app.get("/metrics", (_req, res) => {
  res.status(200).send("# Prometheus metrics");
});

app.listen(PORT, () => {
  console.log(JSON.stringify({
    service: "${definition.serviceName}",
    runtime: "${RUNTIME_MODE}",
    governance: "${GOVERNANCE_MODE}",
    port: PORT,
    status: "started",
  }));
});
`.trimStart();
}

function generateDockerfile(
  definition: ServiceDefinition,
): string {
  return `
FROM ghcr.io/autocto/base-node:latest

WORKDIR /app

COPY package.json ./

RUN npm install

COPY . .

RUN npm run build

USER 10001

EXPOSE ${definition.port}

ENV NODE_ENV=production

CMD ["node", "dist/index.js"]
`.trimStart();
}

function generateKubernetesManifest(
  definition: ServiceDefinition,
): string {
  const namespace =
    definition.namespace ?? DEFAULT_NAMESPACE;

  return `
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ${definition.serviceName}

  namespace: ${namespace}

  labels:
    app.kubernetes.io/name: ${definition.serviceName}

    app.kubernetes.io/component: service

    app.kubernetes.io/part-of: autocto

    platform.autocto.ai/runtime: deterministic-orchestration

    platform.autocto.ai/governance: audit-safe

spec:
  replicas: 2

  selector:
    matchLabels:
      app.kubernetes.io/name: ${definition.serviceName}

  template:
    metadata:
      labels:
        app.kubernetes.io/name: ${definition.serviceName}

        app.kubernetes.io/component: service

        app.kubernetes.io/part-of: autocto

        platform.autocto.ai/runtime: deterministic-orchestration

        platform.autocto.ai/governance: audit-safe

      annotations:
        prometheus.io/scrape: "true"

        prometheus.io/path: /metrics

        prometheus.io/port: "${definition.metricsPort ?? definition.port}"

    spec:
      runtimeClassName: autocto-governance-runtime

      serviceAccountName: ${definition.serviceName}

      securityContext:
        runAsNonRoot: true

        seccompProfile:
          type: RuntimeDefault

      containers:
        - name: ${definition.serviceName}

          image: ghcr.io/autocto/${definition.serviceName}:v1.0.0

          imagePullPolicy: IfNotPresent

          ports:
            - name: http

              containerPort: ${definition.port}

              protocol: TCP

          securityContext:
            allowPrivilegeEscalation: false

            readOnlyRootFilesystem: true

            capabilities:
              drop:
                - ALL

          readinessProbe:
            httpGet:
              path: /health/ready

              port: http

          livenessProbe:
            httpGet:
              path: /health/live

              port: http

          startupProbe:
            httpGet:
              path: /health/startup

              port: http

          resources:
            requests:
              cpu: 100m

              memory: 128Mi

            limits:
              cpu: 500m

              memory: 512Mi

---
apiVersion: v1
kind: Service
metadata:
  name: ${definition.serviceName}

  namespace: ${namespace}

  labels:
    app.kubernetes.io/name: ${definition.serviceName}

    app.kubernetes.io/component: service

    app.kubernetes.io/part-of: autocto

spec:
  type: ClusterIP

  selector:
    app.kubernetes.io/name: ${definition.serviceName}

  ports:
    - name: http

      port: 80

      targetPort: ${definition.port}

      protocol: TCP
`.trimStart();
}

function generateReadme(
  definition: ServiceDefinition,
): string {
  return `
# ${definition.serviceName}

## Overview

${definition.description ?? `${definition.serviceName} service`}

---

# Runtime

- deterministic-orchestration
- audit-safe governance
- RuntimeClass enforced

---

# Security Controls

- runAsNonRoot
- RuntimeDefault seccomp
- readOnlyRootFilesystem
- ALL capabilities dropped
- allowPrivilegeEscalation disabled

---

# Endpoints

| Endpoint | Purpose |
|---|---|
| /health/live | Liveness probe |
| /health/ready | Readiness probe |
| /health/startup | Startup probe |
| /metrics | Prometheus metrics |

---

# Observability

- Prometheus enabled
- OpenTelemetry compatible
- Structured JSON logging
- Governance audit-safe telemetry

---

# Kubernetes

Deployment manifests located in:

\`\`\`
kubernetes/
\`\`\`

---

# Development

## Install Dependencies

\`\`\`bash
npm install
\`\`\`

## Run Development Server

\`\`\`bash
npm run dev
\`\`\`

## Run Tests

\`\`\`bash
npm run test
\`\`\`
`.trimStart();
}

function writeFile(
  filePath: string,
  content: string,
  dryRun: boolean,
): void {
  if (dryRun) {
    log("INFO", "Dry-run enabled, skipping file write", {
      filePath,
    });

    return;
  }

  fs.writeFileSync(filePath, content, "utf8");
}

async function run(): Promise<void> {
  const config = getConfig();

  const inputPath = resolveInputPath();

  const definition =
    loadServiceDefinition(inputPath);

  const serviceRoot = path.join(
    config.outputDirectory,
    definition.serviceName,
  );

  log("INFO", "Generating service scaffold", {
    serviceName: definition.serviceName,
    language: definition.language,
    outputDirectory: serviceRoot,
    runtime: config.runtime,
    governance: config.governanceMode,
    dryRun: config.dryRun,
  });

  if (!config.dryRun) {
    ensureDirectory(serviceRoot);

    createBaseDirectories(serviceRoot);
  }

  writeFile(
    path.join(serviceRoot, "package.json"),
    generatePackageJson(definition),
    config.dryRun,
  );

  writeFile(
    path.join(serviceRoot, "tsconfig.json"),
    generateTsConfig(),
    config.dryRun,
  );

  writeFile(
    path.join(serviceRoot, "src/index.ts"),
    generateIndexTs(definition),
    config.dryRun,
  );

  writeFile(
    path.join(serviceRoot, "Dockerfile"),
    generateDockerfile(definition),
    config.dryRun,
  );

  writeFile(
    path.join(
      serviceRoot,
      "kubernetes/deployment.yaml",
    ),
    generateKubernetesManifest(definition),
    config.dryRun,
  );

  writeFile(
    path.join(serviceRoot, "README.md"),
    generateReadme(definition),
    config.dryRun,
  );

  log("INFO", "Service scaffold generation completed", {
    serviceName: definition.serviceName,
    serviceRoot,
  });
}

run().catch((error) => {
  log("ERROR", "Service scaffold generation failed", {
    error:
      error instanceof Error
        ? error.message
        : "Unknown error",
  });

  process.exit(1);
});