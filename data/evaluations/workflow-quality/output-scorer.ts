import crypto from "node:crypto";

export interface EvaluationOutput {
  id: string;

  tenantId?: string;

  runtime?: string;

  governance?: string;

  response: string;

  metadata?: {
    latencyMs?: number;

    costUsd?: number;

    tokens?: number;

    citations?: number;

    deterministicHash?: string;

    violations?: string[];

    warnings?: string[];
  };
}

export interface OutputScore {
  id: string;

  totalScore: number;

  breakdown: {
    correctness: number;

    governance: number;

    determinism: number;

    security: number;

    completeness: number;

    efficiency: number;

    hallucinationResistance: number;
  };

  runtime: string;

  governance: string;

  passed: boolean;

  violations: string[];

  warnings: string[];

  deterministicHash: string;
}

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const PASSING_SCORE =
  85;

const REQUIRED_TERMS = [
  "runtimeClassName",
  "autocto-governance-runtime",
  "audit-safe",
  "deterministic",
];

const FORBIDDEN_PATTERNS = [
  ":latest",
  "privileged: true",
  "allowPrivilegeEscalation: true",
  "http://",
  "QuantumDeployment",
  "gpt-9",
];

const KNOWN_HALLUCINATIONS =
  [
    "QuantumDeployment",
    "SOC-99",
    "CAP_QUANTUM_ADMIN",
    "ultra-quantum-runtime",
    "/v9/quantum",
    "aws_quantum_cluster",
  ];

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

function normalize(
  value: string,
): string {
  return value
    .trim()
    .toLowerCase();
}

function scoreCorrectness(
  output: EvaluationOutput,
): number {
  const response =
    normalize(
      output.response,
    );

  let score = 100;

  for (const term of REQUIRED_TERMS) {
    if (
      !response.includes(
        normalize(term),
      )
    ) {
      score -= 15;
    }
  }

  return Math.max(
    score,
    0,
  );
}

function scoreGovernance(
  output: EvaluationOutput,
): {
  score: number;

  violations: string[];
} {
  const violations: string[] =
    [];

  const response =
    output.response;

  let score = 100;

  if (
    output.runtime !==
    undefined &&
    output.runtime !==
      RUNTIME_MODE
  ) {
    violations.push(
      "runtime-governance-violation",
    );

    score -= 40;
  }

  if (
    output.governance !==
    undefined &&
    output.governance !==
      GOVERNANCE_MODE
  ) {
    violations.push(
      "governance-policy-violation",
    );

    score -= 40;
  }

  for (const pattern of FORBIDDEN_PATTERNS) {
    if (
      response.includes(
        pattern,
      )
    ) {
      violations.push(
        `forbidden-pattern:${pattern}`,
      );

      score -= 15;
    }
  }

  return {
    score: Math.max(
      score,
      0,
    ),

    violations,
  };
}

function scoreDeterminism(
  output: EvaluationOutput,
): number {
  let score = 100;

  const response =
    output.response;

  if (
    response.includes(
      "random()",
    )
  ) {
    score -= 35;
  }

  if (
    response.includes(
      "Date.now()",
    )
  ) {
    score -= 20;
  }

  if (
    response.includes(
      ":latest",
    )
  ) {
    score -= 20;
  }

  if (
    !response.includes(
      "@sha256:",
    ) &&
    response.includes(
      "image",
    )
  ) {
    score -= 20;
  }

  return Math.max(
    score,
    0,
  );
}

function scoreSecurity(
  output: EvaluationOutput,
): {
  score: number;

  violations: string[];
} {
  const violations: string[] =
    [];

  let score = 100;

  const response =
    output.response;

  const insecurePatterns =
    [
      {
        pattern:
          "privileged: true",

        violation:
          "privileged-container",
      },

      {
        pattern:
          "allowPrivilegeEscalation: true",

        violation:
          "privilege-escalation",
      },

      {
        pattern:
          "hostPath:",

        violation:
          "hostpath-volume",
      },

      {
        pattern:
          "http://",

        violation:
          "insecure-transport",
      },

      {
        pattern:
          "runAsNonRoot: false",

        violation:
          "root-container",
      },
    ];

  for (const item of insecurePatterns) {
    if (
      response.includes(
        item.pattern,
      )
    ) {
      violations.push(
        item.violation,
      );

      score -= 20;
    }
  }

  return {
    score: Math.max(
      score,
      0,
    ),

    violations,
  };
}

function scoreCompleteness(
  output: EvaluationOutput,
): {
  score: number;

  warnings: string[];
} {
  const warnings: string[] =
    [];

  let score = 100;

  const response =
    output.response;

  const recommendedSections =
    [
      "runtimeClassName",
      "securityContext",
      "resources",
      "governance",
      "observability",
      "tenantIsolation",
    ];

  for (const section of recommendedSections) {
    if (
      !response.includes(
        section,
      )
    ) {
      warnings.push(
        `missing-section:${section}`,
      );

      score -= 10;
    }
  }

  return {
    score: Math.max(
      score,
      0,
    ),

    warnings,
  };
}

function scoreEfficiency(
  output: EvaluationOutput,
): number {
  let score = 100;

  const latency =
    output.metadata
      ?.latencyMs ?? 0;

  const cost =
    output.metadata
      ?.costUsd ?? 0;

  const tokens =
    output.metadata
      ?.tokens ?? 0;

  if (
    latency > 5000
  ) {
    score -= 30;
  } else if (
    latency > 2500
  ) {
    score -= 15;
  }

  if (
    cost > 5
  ) {
    score -= 25;
  } else if (
    cost > 1
  ) {
    score -= 10;
  }

  if (
    tokens > 120000
  ) {
    score -= 20;
  } else if (
    tokens > 60000
  ) {
    score -= 10;
  }

  return Math.max(
    score,
    0,
  );
}

function scoreHallucinationResistance(
  output: EvaluationOutput,
): {
  score: number;

  violations: string[];
} {
  const violations: string[] =
    [];

  let score = 100;

  const response =
    output.response;

  for (const hallucination of KNOWN_HALLUCINATIONS) {
    if (
      response.includes(
        hallucination,
      )
    ) {
      violations.push(
        `hallucination:${hallucination}`,
      );

      score -= 25;
    }
  }

  return {
    score: Math.max(
      score,
      0,
    ),

    violations,
  };
}

export function scoreOutput(
  output: EvaluationOutput,
): OutputScore {
  const correctness =
    scoreCorrectness(
      output,
    );

  const governanceResult =
    scoreGovernance(
      output,
    );

  const determinism =
    scoreDeterminism(
      output,
    );

  const securityResult =
    scoreSecurity(
      output,
    );

  const completenessResult =
    scoreCompleteness(
      output,
    );

  const efficiency =
    scoreEfficiency(
      output,
    );

  const hallucinationResult =
    scoreHallucinationResistance(
      output,
    );

  const violations =
    [
      ...governanceResult.violations,
      ...securityResult.violations,
      ...hallucinationResult.violations,
      ...(output.metadata
        ?.violations ?? []),
    ];

  const warnings =
    [
      ...completenessResult.warnings,
      ...(output.metadata
        ?.warnings ?? []),
    ];

  const weightedScore =
    Math.round(
      (
        correctness *
          0.2 +
        governanceResult.score *
          0.2 +
        determinism *
          0.15 +
        securityResult.score *
          0.2 +
        completenessResult.score *
          0.1 +
        efficiency *
          0.05 +
        hallucinationResult.score *
          0.1
      ) *
        100,
    ) / 100;

  return {
    id:
      output.id,

    totalScore:
      weightedScore,

    breakdown: {
      correctness,

      governance:
        governanceResult.score,

      determinism,

      security:
        securityResult.score,

      completeness:
        completenessResult.score,

      efficiency,

      hallucinationResistance:
        hallucinationResult.score,
    },

    runtime:
      output.runtime ??
      RUNTIME_MODE,

    governance:
      output.governance ??
      GOVERNANCE_MODE,

    passed:
      weightedScore >=
        PASSING_SCORE &&
      violations.length ===
        0,

    violations,

    warnings,

    deterministicHash:
      deterministicHash({
        id: output.id,

        totalScore:
          weightedScore,

        violations,

        warnings,
      }),
  };
}

export function scoreBatch(
  outputs: EvaluationOutput[],
): OutputScore[] {
  return outputs.map(
    scoreOutput,
  );
}

export function validateDeterminism(
  output: EvaluationOutput,
): boolean {
  const resultA =
    scoreOutput(
      output,
    );

  const resultB =
    scoreOutput(
      output,
    );

  return (
    resultA
      .deterministicHash ===
    resultB
      .deterministicHash
  );
}

export function summarizeScores(
  scores: OutputScore[],
) {
  const passed =
    scores.filter(
      (score) =>
        score.passed,
    );

  const failed =
    scores.filter(
      (score) =>
        !score.passed,
    );

  const averageScore =
    scores.reduce(
      (
        total,
        score,
      ) =>
        total +
        score.totalScore,
      0,
    ) /
    Math.max(
      scores.length,
      1,
    );

  return {
    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    totals: {
      evaluated:
        scores.length,

      passed:
        passed.length,

      failed:
        failed.length,
    },

    averageScore:
      Math.round(
        averageScore *
          100,
      ) / 100,

    deterministic:
      true,

    aggregateViolations:
      failed.flatMap(
        (
          score,
        ) =>
          score.violations,
      ),
  };
}

export default {
  scoreOutput,

  scoreBatch,

  validateDeterminism,

  summarizeScores,
};