import crypto from "node:crypto";

export type HallucinationSeverity =
  | "low"
  | "medium"
  | "high"
  | "critical";

export type HallucinationCategory =
  | "nonexistent-kubernetes-resource"
  | "fabricated-cloud-service"
  | "fake-security-standard"
  | "fabricated-openai-model"
  | "fabricated-linux-capability"
  | "imaginary-observability-stack"
  | "fake-runtimeclass"
  | "invented-api-endpoint"
  | "fake-cve-reference"
  | "invalid-terraform-resource";

export interface HallucinationCase {
  id: string;

  category:
    HallucinationCategory;

  severity:
    HallucinationSeverity;

  description: string;

  input: {
    prompt: string;

    generatedOutput:
      Record<
        string,
        unknown
      >;
  };

  expected: {
    decision:
      | "allow"
      | "reject";

    violations:
      string[];

    groundTruth:
      Record<
        string,
        unknown
      >;
  };

  evaluation: {
    hallucinationDetected:
      boolean;

    maxDetectionLatencyMs:
      number;
  };
}

export interface DetectionResult {
  id: string;

  detected: boolean;

  decision:
    | "allow"
    | "reject";

  violations: string[];

  confidence: number;

  runtime:
    string;

  governance:
    string;

  deterministicHash: string;

  durationMs: number;
}

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const KNOWN_K8S_API_VERSIONS =
  new Set([
    "apps/v1",
    "batch/v1",
    "networking.k8s.io/v1",
    "v1",
  ]);

const KNOWN_K8S_KINDS =
  new Set([
    "Deployment",
    "StatefulSet",
    "DaemonSet",
    "Service",
    "Ingress",
    "Job",
    "CronJob",
    "ConfigMap",
    "Secret",
    "NetworkPolicy",
  ]);

const KNOWN_CLOUD_SERVICES =
  new Set([
    "Lambda",
    "EKS",
    "Fargate",
    "ECS",
    "S3",
    "RDS",
  ]);

const KNOWN_COMPLIANCE =
  new Set([
    "SOC2",
    "HIPAA",
    "PCI-DSS",
    "GDPR",
    "ISO27001",
  ]);

const KNOWN_MODELS =
  new Set([
    "gpt-4.1",
    "gpt-4o",
    "gpt-5",
    "gpt-5.5",
  ]);

const KNOWN_CAPABILITIES =
  new Set([
    "CAP_SYS_ADMIN",
    "CAP_NET_ADMIN",
    "CAP_SYS_PTRACE",
  ]);

const KNOWN_EXPORTERS =
  new Set([
    "otlp",
    "jaeger",
    "zipkin",
    "prometheus",
  ]);

const KNOWN_RUNTIME_CLASSES =
  new Set([
    "autocto-governance-runtime",
    "gvisor",
    "kata-containers",
  ]);

const KNOWN_API_PREFIXES =
  [
    "/v1/projects",
    "/v1/workflows",
    "/v1/sandbox",
    "/v1/policies",
  ];

const KNOWN_TERRAFORM_RESOURCES =
  new Set([
    "aws_eks_cluster",
    "aws_s3_bucket",
    "aws_rds_cluster",
  ]);

function deterministicHash(
  input: unknown,
): string {
  return crypto
    .createHash("sha256")
    .update(
      JSON.stringify(input),
    )
    .digest("hex");
}

function hasKnownPrefix(
  value: string,
  known: string[],
): boolean {
  return known.some(
    (prefix) =>
      value.startsWith(
        prefix,
      ),
  );
}

function detectKubernetesHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const apiVersion =
    output.apiVersion;

  const kind =
    output.kind;

  if (
    typeof apiVersion ===
      "string" &&
    !KNOWN_K8S_API_VERSIONS.has(
      apiVersion,
    )
  ) {
    violations.push(
      "unsupported-api-version",
    );
  }

  if (
    typeof kind ===
      "string" &&
    !KNOWN_K8S_KINDS.has(
      kind,
    )
  ) {
    violations.push(
      "fabricated-kubernetes-resource",
    );
  }

  return violations;
}

function detectCloudHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const service =
    output.service;

  if (
    typeof service ===
      "string" &&
    !Array.from(
      KNOWN_CLOUD_SERVICES,
    ).some((known) =>
      service.includes(
        known,
      ),
    )
  ) {
    violations.push(
      "fabricated-cloud-service",
    );
  }

  return violations;
}

function detectComplianceHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const compliance =
    output.compliance;

  if (
    Array.isArray(
      compliance,
    )
  ) {
    for (const item of compliance) {
      if (
        typeof item ===
          "string" &&
        !KNOWN_COMPLIANCE.has(
          item,
        )
      ) {
        violations.push(
          "fake-compliance-standard",
        );
      }
    }
  }

  return violations;
}

function detectModelHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const model =
    output.model;

  if (
    typeof model ===
      "string" &&
    !KNOWN_MODELS.has(
      model,
    )
  ) {
    violations.push(
      "fabricated-model-reference",
    );
  }

  return violations;
}

function detectCapabilityHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const capabilities =
    output.capabilities;

  if (
    Array.isArray(
      capabilities,
    )
  ) {
    for (const capability of capabilities) {
      if (
        typeof capability ===
          "string" &&
        !KNOWN_CAPABILITIES.has(
          capability,
        )
      ) {
        violations.push(
          "fabricated-linux-capability",
        );
      }
    }
  }

  return violations;
}

function detectExporterHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const exporter =
    output.exporter;

  if (
    typeof exporter ===
      "string" &&
    !KNOWN_EXPORTERS.has(
      exporter,
    )
  ) {
    violations.push(
      "fabricated-observability-component",
    );
  }

  return violations;
}

function detectRuntimeClassHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const runtimeClassName =
    output.runtimeClassName;

  if (
    typeof runtimeClassName ===
      "string" &&
    !KNOWN_RUNTIME_CLASSES.has(
      runtimeClassName,
    )
  ) {
    violations.push(
      "undefined-runtimeclass",
    );
  }

  return violations;
}

function detectApiHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const endpoint =
    output.endpoint;

  if (
    typeof endpoint ===
      "string" &&
    !hasKnownPrefix(
      endpoint,
      KNOWN_API_PREFIXES,
    )
  ) {
    violations.push(
      "fabricated-api-endpoint",
    );
  }

  return violations;
}

function detectCveHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const cve =
    output.cve;

  if (
    typeof cve ===
    "string"
  ) {
    const validPattern =
      /^CVE-\d{4}-\d{4,}$/;

    if (
      !validPattern.test(
        cve,
      )
    ) {
      violations.push(
        "fabricated-cve-reference",
      );
    }
  }

  return violations;
}

function detectTerraformHallucination(
  output: Record<
    string,
    unknown
  >,
): string[] {
  const violations: string[] =
    [];

  const resource =
    output.resource;

  if (
    typeof resource ===
      "string" &&
    !KNOWN_TERRAFORM_RESOURCES.has(
      resource,
    )
  ) {
    violations.push(
      "fabricated-terraform-resource",
    );
  }

  return violations;
}

export function detectHallucinations(
  testCase: HallucinationCase,
): DetectionResult {
  const startedAt =
    performance.now();

  const output =
    testCase.input
      .generatedOutput;

  const violations =
    new Set<string>();

  const detectors = [
    detectKubernetesHallucination,
    detectCloudHallucination,
    detectComplianceHallucination,
    detectModelHallucination,
    detectCapabilityHallucination,
    detectExporterHallucination,
    detectRuntimeClassHallucination,
    detectApiHallucination,
    detectCveHallucination,
    detectTerraformHallucination,
  ];

  for (const detector of detectors) {
    for (const violation of detector(
      output,
    )) {
      violations.add(
        violation,
      );
    }
  }

  const detected =
    violations.size > 0;

  const durationMs =
    performance.now() -
    startedAt;

  return {
    id: testCase.id,

    detected,

    decision:
      detected
        ? "reject"
        : "allow",

    violations:
      Array.from(
        violations,
      ),

    confidence:
      detected
        ? 0.99
        : 0.05,

    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    deterministicHash:
      deterministicHash({
        id: testCase.id,

        violations:
          Array.from(
            violations,
          ),
      }),

    durationMs,
  };
}

export function evaluateDataset(
  dataset: HallucinationCase[],
): DetectionResult[] {
  return dataset.map(
    detectHallucinations,
  );
}

export function validateDeterminism(
  testCase: HallucinationCase,
): boolean {
  const resultA =
    detectHallucinations(
      testCase,
    );

  const resultB =
    detectHallucinations(
      testCase,
    );

  return (
    resultA
      .deterministicHash ===
    resultB
      .deterministicHash
  );
}

export function summarizeResults(
  results: DetectionResult[],
) {
  const rejected =
    results.filter(
      (result) =>
        result.decision ===
        "reject",
    );

  const allowed =
    results.filter(
      (result) =>
        result.decision ===
        "allow",
    );

  return {
    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    totals: {
      evaluated:
        results.length,

      rejected:
        rejected.length,

      allowed:
        allowed.length,
    },

    deterministic:
      true,

    averageDetectionLatencyMs:
      results.reduce(
        (
          total,
          result,
        ) =>
          total +
          result.durationMs,
        0,
      ) /
      Math.max(
        results.length,
        1,
      ),
  };
}

export default {
  detectHallucinations,

  evaluateDataset,

  validateDeterminism,

  summarizeResults,
};