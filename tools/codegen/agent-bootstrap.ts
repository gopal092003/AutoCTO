import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import crypto from "node:crypto";

interface AgentDefinition {
  agentName: string;
  description?: string;
  namespace?: string;
  runtime?: "deterministic-orchestration";
  governance?: "audit-safe";
  model?: string;
  provider?: "openai" | "anthropic" | "google-ai";
  memoryEnabled?: boolean;
  toolsEnabled?: boolean;
  sandboxEnabled?: boolean;
  approvalRequired?: boolean;
  maxConcurrency?: number;
  maxTokens?: number;
  enableTracing?: boolean;
  enableMetrics?: boolean;
  enableAudit?: boolean;
  enablePolicies?: boolean;
}

interface BootstrapConfig {
  outputDirectory: string;
  governanceMode: string;
  runtime: string;
  dryRun: boolean;
}

const GOVERNANCE_MODE = "audit-safe";

const RUNTIME_MODE = "deterministic-orchestration";

const DEFAULT_NAMESPACE = "autocto";

const DEFAULT_MODEL = "gpt-5.5";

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

function getConfig(): BootstrapConfig {
  return {
    outputDirectory:
      process.env.AGENT_OUTPUT_DIRECTORY ??
      path.resolve(process.cwd(), "agents"),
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
      "Missing required argument: --input=<agent-definition.json>",
    );
  }

  const inputPath = inputArg.split("=")[1];

  if (!fs.existsSync(inputPath)) {
    throw new Error(
      `Agent definition file not found: ${inputPath}`,
    );
  }

  return path.resolve(inputPath);
}

function loadAgentDefinition(
  filePath: string,
): AgentDefinition {
  const raw = fs.readFileSync(filePath, "utf8");

  const parsed = JSON.parse(raw) as AgentDefinition;

  if (!parsed.agentName) {
    throw new Error(
      "Invalid agent definition: agentName missing",
    );
  }

  return parsed;
}

function ensureDirectory(directory: string): void {
  fs.mkdirSync(directory, {
    recursive: true,
  });
}

function createDirectories(agentRoot: string): void {
  const directories = [
    "src",
    "src/runtime",
    "src/governance",
    "src/memory",
    "src/tools",
    "src/workflows",
    "src/policies",
    "src/telemetry",
    "src/prompts",
    "src/audit",
    "kubernetes",
    "docs",
    "tests",
  ];

  for (const directory of directories) {
    ensureDirectory(
      path.join(agentRoot, directory),
    );
  }
}

function generateAgentId(
  agentName: string,
): string {
  return crypto
    .createHash("sha256")
    .update(agentName)
    .digest("hex")
    .slice(0, 16);
}

function generatePackageJson(
  definition: AgentDefinition,
): string {
  return JSON.stringify(
    {
      name: definition.agentName,
      version: "0.1.0",
      private: true,
      description:
        definition.description ??
        `${definition.agentName} autonomous agent`,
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
        pino: "^9.4.0",
        zod: "^3.23.8",
        "@opentelemetry/api": "^1.9.0",
        "prom-client": "^15.1.3",
      },
      devDependencies: {
        typescript: "^5.6.2",
        tsx: "^4.19.1",
        vitest: "^2.1.2",
        eslint: "^9.12.0",
        "@types/node": "^22.7.4",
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
      },
      include: ["src/**/*"],
      exclude: ["node_modules", "dist"],
    },
    null,
    2,
  );
}

function generateAgentRuntime(
  definition: AgentDefinition,
): string {
  return `
import express from "express";

const app = express();

const PORT = process.env.PORT ?? 8080;

const AGENT_NAME = "${definition.agentName}";

const AGENT_ID = "${generateAgentId(
    definition.agentName,
  )}";

const MODEL = "${
    definition.model ?? DEFAULT_MODEL
  }";

const PROVIDER = "${
    definition.provider ?? "openai"
  }";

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

app.post("/v1/agent/execute", async (req, res) => {
  const requestId = crypto.randomUUID();

  const payload = req.body;

  console.log(JSON.stringify({
    requestId,
    agent: AGENT_NAME,
    runtime: "${RUNTIME_MODE}",
    governance: "${GOVERNANCE_MODE}",
    event: "agent_execution_started",
  }));

  return res.status(200).json({
    requestId,
    status: "accepted",
    agent: AGENT_NAME,
    model: MODEL,
    provider: PROVIDER,
    deterministic: true,
  });
});

app.listen(PORT, () => {
  console.log(JSON.stringify({
    status: "started",
    agent: AGENT_NAME,
    runtime: "${RUNTIME_MODE}",
    governance: "${GOVERNANCE_MODE}",
    port: PORT,
  }));
});
`.trimStart();
}

function generateGovernancePolicy(
  definition: AgentDefinition,
): string {
  return `
package autocto.agent.${definition.agentName}

default allow = false

allow {
  input.runtime == "deterministic-orchestration"
  input.governance == "audit-safe"
  input.security.runAsNonRoot == true
  input.security.readOnlyRootFilesystem == true
}

deny[msg] {
  input.image_tag == "latest"
  msg := "latest image tags prohibited"
}

deny[msg] {
  input.security.allowPrivilegeEscalation == true
  msg := "privilege escalation prohibited"
}
`.trimStart();
}

function generatePromptTemplate(
  definition: AgentDefinition,
): string {
  return `
# SYSTEM PROMPT

You are ${definition.agentName}.

## Runtime

- deterministic-orchestration
- audit-safe governance

## Responsibilities

${definition.description ?? "Execute governed agent workflows."}

## Security Constraints

- Never bypass governance policies
- Never execute unsafe code
- Never expose secrets
- Never use unapproved tools
- Respect tenant isolation
- Preserve deterministic execution

## AI Provider

${definition.provider ?? "openai"}

## Default Model

${definition.model ?? DEFAULT_MODEL}

## Governance Requirements

- Audit logging mandatory
- Human approval enforcement enabled
- Policy validation mandatory
- Trace propagation mandatory
`.trimStart();
}

function generateKubernetesManifest(
  definition: AgentDefinition,
): string {
  const namespace =
    definition.namespace ?? DEFAULT_NAMESPACE;

  return `
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ${definition.agentName}

  namespace: ${namespace}

  labels:
    app.kubernetes.io/name: ${definition.agentName}

    app.kubernetes.io/component: ai-agent

    app.kubernetes.io/part-of: autocto

    platform.autocto.ai/runtime: deterministic-orchestration

    platform.autocto.ai/governance: audit-safe

spec:
  replicas: 2

  selector:
    matchLabels:
      app.kubernetes.io/name: ${definition.agentName}

  template:
    metadata:
      labels:
        app.kubernetes.io/name: ${definition.agentName}

        app.kubernetes.io/component: ai-agent

        app.kubernetes.io/part-of: autocto

        platform.autocto.ai/runtime: deterministic-orchestration

        platform.autocto.ai/governance: audit-safe

      annotations:
        prometheus.io/scrape: "true"

        prometheus.io/path: /metrics

        prometheus.io/port: "8080"

    spec:
      runtimeClassName: autocto-governance-runtime

      serviceAccountName: ${definition.agentName}

      securityContext:
        runAsNonRoot: true

        seccompProfile:
          type: RuntimeDefault

      containers:
        - name: ${definition.agentName}

          image: ghcr.io/autocto/${definition.agentName}:v1.0.0

          imagePullPolicy: IfNotPresent

          ports:
            - name: http

              containerPort: 8080

          env:
            - name: AGENT_NAME
              value: "${definition.agentName}"

            - name: GOVERNANCE_MODE
              value: "audit-safe"

            - name: RUNTIME_MODE
              value: "deterministic-orchestration"

            - name: DEFAULT_MODEL
              value: "${
                definition.model ?? DEFAULT_MODEL
              }"

          securityContext:
            runAsNonRoot: true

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
              cpu: 250m

              memory: 256Mi

            limits:
              cpu: 1000m

              memory: 1Gi

---
apiVersion: v1
kind: Service
metadata:
  name: ${definition.agentName}

  namespace: ${namespace}

spec:
  type: ClusterIP

  selector:
    app.kubernetes.io/name: ${definition.agentName}

  ports:
    - name: http

      port: 80

      targetPort: 8080
`.trimStart();
}

function generateReadme(
  definition: AgentDefinition,
): string {
  return `
# ${definition.agentName}

## Overview

${definition.description ?? "Governed AI agent runtime."}

---

# Runtime

- deterministic-orchestration
- audit-safe governance
- RuntimeClass enforced

---

# AI Configuration

| Property | Value |
|---|---|
| Provider | ${
    definition.provider ?? "openai"
  } |
| Model | ${
    definition.model ?? DEFAULT_MODEL
  } |
| Approval Required | ${
    definition.approvalRequired ?? true
  } |
| Sandbox Enabled | ${
    definition.sandboxEnabled ?? true
  } |

---

# Security Controls

- runAsNonRoot
- RuntimeDefault seccomp
- readOnlyRootFilesystem
- ALL capabilities dropped
- allowPrivilegeEscalation disabled

---

# Governance

- Deterministic orchestration enforced
- Audit-safe runtime enabled
- OPA-compatible policy controls
- Trace propagation mandatory
- Human approval workflows supported

---

# Endpoints

| Endpoint | Purpose |
|---|---|
| /health/live | Liveness probe |
| /health/ready | Readiness probe |
| /health/startup | Startup probe |
| /metrics | Prometheus metrics |
| /v1/agent/execute | Agent execution |

---

# Observability

- Prometheus enabled
- OpenTelemetry compatible
- Structured JSON logging
- Governance audit telemetry

---

# Kubernetes

Deployment manifests located in:

\`\`\`
kubernetes/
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
    loadAgentDefinition(inputPath);

  const agentRoot = path.join(
    config.outputDirectory,
    definition.agentName,
  );

  log("INFO", "Bootstrapping governed AI agent", {
    agentName: definition.agentName,
    governance: config.governanceMode,
    runtime: config.runtime,
    outputDirectory: agentRoot,
    dryRun: config.dryRun,
  });

  if (!config.dryRun) {
    ensureDirectory(agentRoot);

    createDirectories(agentRoot);
  }

  writeFile(
    path.join(agentRoot, "package.json"),
    generatePackageJson(definition),
    config.dryRun,
  );

  writeFile(
    path.join(agentRoot, "tsconfig.json"),
    generateTsConfig(),
    config.dryRun,
  );

  writeFile(
    path.join(agentRoot, "src/index.ts"),
    generateAgentRuntime(definition),
    config.dryRun,
  );

  writeFile(
    path.join(
      agentRoot,
      "src/policies/governance.rego",
    ),
    generateGovernancePolicy(definition),
    config.dryRun,
  );

  writeFile(
    path.join(
      agentRoot,
      "src/prompts/system.md",
    ),
    generatePromptTemplate(definition),
    config.dryRun,
  );

  writeFile(
    path.join(
      agentRoot,
      "kubernetes/deployment.yaml",
    ),
    generateKubernetesManifest(definition),
    config.dryRun,
  );

  writeFile(
    path.join(agentRoot, "README.md"),
    generateReadme(definition),
    config.dryRun,
  );

  log("INFO", "Agent bootstrap completed", {
    agentName: definition.agentName,
    outputDirectory: agentRoot,
  });
}

run().catch((error) => {
  log("ERROR", "Agent bootstrap failed", {
    error:
      error instanceof Error
        ? error.message
        : "Unknown error",
  });

  process.exit(1);
});