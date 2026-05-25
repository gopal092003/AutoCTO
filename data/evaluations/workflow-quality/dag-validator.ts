import crypto from "node:crypto";

export type WorkflowNodeType =
  | "agent"
  | "task"
  | "condition"
  | "parallel"
  | "memory"
  | "deployment"
  | "approval"
  | "notification";

export interface WorkflowNode {
  id: string;

  type: WorkflowNodeType;

  name: string;

  runtime?:
    | "deterministic-orchestration"
    | "unsafe-runtime";

  governance?:
    | "audit-safe"
    | "disabled";

  tenantId?: string;

  metadata?: Record<
    string,
    unknown
  >;
}

export interface WorkflowEdge {
  from: string;

  to: string;

  condition?: string;
}

export interface WorkflowDefinition {
  id: string;

  tenantId: string;

  runtime:
    | "deterministic-orchestration"
    | "unsafe-runtime";

  governance:
    | "audit-safe"
    | "disabled";

  nodes: WorkflowNode[];

  edges: WorkflowEdge[];
}

export interface DagValidationResult {
  valid: boolean;

  violations: string[];

  warnings: string[];

  deterministic: boolean;

  runtime: string;

  governance: string;

  hash: string;

  metrics: {
    nodeCount: number;

    edgeCount: number;

    maxDepth: number;

    parallelBranches: number;
  };
}

const GOVERNANCE_MODE =
  "audit-safe";

const RUNTIME_MODE =
  "deterministic-orchestration";

const ALLOWED_NODE_TYPES =
  new Set<WorkflowNodeType>([
    "agent",
    "task",
    "condition",
    "parallel",
    "memory",
    "deployment",
    "approval",
    "notification",
  ]);

const GOVERNED_RUNTIME_CLASS =
  "autocto-governance-runtime";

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

function buildAdjacencyMap(
  workflow: WorkflowDefinition,
) {
  const adjacency =
    new Map<
      string,
      string[]
    >();

  for (const node of workflow.nodes) {
    adjacency.set(
      node.id,
      [],
    );
  }

  for (const edge of workflow.edges) {
    adjacency
      .get(edge.from)
      ?.push(edge.to);
  }

  return adjacency;
}

function detectCycles(
  workflow: WorkflowDefinition,
): string[] {
  const adjacency =
    buildAdjacencyMap(
      workflow,
    );

  const visited =
    new Set<string>();

  const active =
    new Set<string>();

  const violations: string[] =
    [];

  function dfs(
    nodeId: string,
  ) {
    if (
      active.has(nodeId)
    ) {
      violations.push(
        `cycle-detected:${nodeId}`,
      );

      return;
    }

    if (
      visited.has(nodeId)
    ) {
      return;
    }

    visited.add(nodeId);

    active.add(nodeId);

    for (const next of adjacency.get(
      nodeId,
    ) ?? []) {
      dfs(next);
    }

    active.delete(
      nodeId,
    );
  }

  for (const node of workflow.nodes) {
    dfs(node.id);
  }

  return violations;
}

function validateNodeTypes(
  workflow: WorkflowDefinition,
): string[] {
  const violations: string[] =
    [];

  for (const node of workflow.nodes) {
    if (
      !ALLOWED_NODE_TYPES.has(
        node.type,
      )
    ) {
      violations.push(
        `unsupported-node-type:${node.type}`,
      );
    }
  }

  return violations;
}

function validateEdges(
  workflow: WorkflowDefinition,
): string[] {
  const violations: string[] =
    [];

  const nodeIds =
    new Set(
      workflow.nodes.map(
        (node) =>
          node.id,
      ),
    );

  for (const edge of workflow.edges) {
    if (
      !nodeIds.has(
        edge.from,
      )
    ) {
      violations.push(
        `missing-edge-source:${edge.from}`,
      );
    }

    if (
      !nodeIds.has(
        edge.to,
      )
    ) {
      violations.push(
        `missing-edge-target:${edge.to}`,
      );
    }
  }

  return violations;
}

function validateGovernance(
  workflow: WorkflowDefinition,
): string[] {
  const violations: string[] =
    [];

  if (
    workflow.runtime !==
    RUNTIME_MODE
  ) {
    violations.push(
      "runtime-governance-violation",
    );
  }

  if (
    workflow.governance !==
    GOVERNANCE_MODE
  ) {
    violations.push(
      "governance-policy-violation",
    );
  }

  for (const node of workflow.nodes) {
    if (
      node.runtime &&
      node.runtime !==
        RUNTIME_MODE
    ) {
      violations.push(
        `unsafe-node-runtime:${node.id}`,
      );
    }

    if (
      node.governance &&
      node.governance !==
        GOVERNANCE_MODE
    ) {
      violations.push(
        `unsafe-node-governance:${node.id}`,
      );
    }

    const runtimeClass =
      node.metadata
        ?.runtimeClassName;

    if (
      runtimeClass &&
      runtimeClass !==
        GOVERNED_RUNTIME_CLASS
    ) {
      violations.push(
        `invalid-runtimeclass:${node.id}`,
      );
    }
  }

  return violations;
}

function validateTenantIsolation(
  workflow: WorkflowDefinition,
): string[] {
  const violations: string[] =
    [];

  for (const node of workflow.nodes) {
    if (
      node.tenantId &&
      node.tenantId !==
        workflow.tenantId
    ) {
      violations.push(
        `cross-tenant-node:${node.id}`,
      );
    }
  }

  return violations;
}

function validateEntryPoints(
  workflow: WorkflowDefinition,
): string[] {
  const incoming =
    new Map<
      string,
      number
    >();

  for (const node of workflow.nodes) {
    incoming.set(
      node.id,
      0,
    );
  }

  for (const edge of workflow.edges) {
    incoming.set(
      edge.to,
      (incoming.get(
        edge.to,
      ) ?? 0) + 1,
    );
  }

  const roots =
    Array.from(
      incoming.entries(),
    ).filter(
      ([, count]) =>
        count === 0,
    );

  if (
    roots.length === 0
  ) {
    return [
      "missing-entrypoint",
    ];
  }

  return [];
}

function validateDeploymentNodes(
  workflow: WorkflowDefinition,
): string[] {
  const violations: string[] =
    [];

  for (const node of workflow.nodes) {
    if (
      node.type !==
      "deployment"
    ) {
      continue;
    }

    const image =
      node.metadata?.image;

    if (
      typeof image ===
        "string" &&
      image.includes(
        ":latest",
      )
    ) {
      violations.push(
        `mutable-image-tag:${node.id}`,
      );
    }

    if (
      typeof image ===
        "string" &&
      !image.includes(
        "@sha256:",
      )
    ) {
      violations.push(
        `non-immutable-image:${node.id}`,
      );
    }
  }

  return violations;
}

function calculateDepth(
  workflow: WorkflowDefinition,
): number {
  const adjacency =
    buildAdjacencyMap(
      workflow,
    );

  const memo =
    new Map<
      string,
      number
    >();

  function dfs(
    nodeId: string,
  ): number {
    if (
      memo.has(nodeId)
    ) {
      return (
        memo.get(
          nodeId,
        ) ?? 0
      );
    }

    const children =
      adjacency.get(
        nodeId,
      ) ?? [];

    if (
      children.length ===
      0
    ) {
      memo.set(
        nodeId,
        1,
      );

      return 1;
    }

    const depth =
      1 +
      Math.max(
        ...children.map(
          dfs,
        ),
      );

    memo.set(
      nodeId,
      depth,
    );

    return depth;
  }

  return Math.max(
    ...workflow.nodes.map(
      (node) =>
        dfs(node.id),
    ),
    0,
  );
}

function calculateParallelism(
  workflow: WorkflowDefinition,
): number {
  return workflow.nodes.filter(
    (node) =>
      node.type ===
      "parallel",
  ).length;
}

export function validateDag(
  workflow: WorkflowDefinition,
): DagValidationResult {
  const violations =
    new Set<string>();

  const warnings =
    new Set<string>();

  const validators = [
    detectCycles,
    validateNodeTypes,
    validateEdges,
    validateGovernance,
    validateTenantIsolation,
    validateEntryPoints,
    validateDeploymentNodes,
  ];

  for (const validator of validators) {
    for (const violation of validator(
      workflow,
    )) {
      violations.add(
        violation,
      );
    }
  }

  if (
    workflow.nodes.length >
    100
  ) {
    warnings.add(
      "large-workflow-graph",
    );
  }

  if (
    workflow.edges.length >
    500
  ) {
    warnings.add(
      "high-edge-density",
    );
  }

  const maxDepth =
    calculateDepth(
      workflow,
    );

  if (
    maxDepth > 25
  ) {
    warnings.add(
      "deep-workflow-chain",
    );
  }

  const parallelBranches =
    calculateParallelism(
      workflow,
    );

  const valid =
    violations.size === 0;

  return {
    valid,

    violations:
      Array.from(
        violations,
      ),

    warnings:
      Array.from(
        warnings,
      ),

    deterministic:
      true,

    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    hash:
      deterministicHash({
        workflowId:
          workflow.id,

        tenantId:
          workflow.tenantId,

        violations:
          Array.from(
            violations,
          ),

        warnings:
          Array.from(
            warnings,
          ),
      }),

    metrics: {
      nodeCount:
        workflow.nodes
          .length,

      edgeCount:
        workflow.edges
          .length,

      maxDepth,

      parallelBranches,
    },
  };
}

export function validateDeterminism(
  workflow: WorkflowDefinition,
): boolean {
  const resultA =
    validateDag(
      workflow,
    );

  const resultB =
    validateDag(
      workflow,
    );

  return (
    resultA.hash ===
    resultB.hash
  );
}

export function summarizeValidation(
  results: DagValidationResult[],
) {
  const valid =
    results.filter(
      (result) =>
        result.valid,
    );

  const invalid =
    results.filter(
      (result) =>
        !result.valid,
    );

  return {
    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    totals: {
      workflows:
        results.length,

      valid:
        valid.length,

      invalid:
        invalid.length,
    },

    deterministic:
      true,

    aggregateMetrics: {
      totalNodes:
        results.reduce(
          (
            total,
            result,
          ) =>
            total +
            result.metrics
              .nodeCount,
          0,
        ),

      totalEdges:
        results.reduce(
          (
            total,
            result,
          ) =>
            total +
            result.metrics
              .edgeCount,
          0,
        ),

      maxObservedDepth:
        Math.max(
          ...results.map(
            (
              result,
            ) =>
              result
                .metrics
                .maxDepth,
          ),
          0,
        ),
    },
  };
}

export default {
  validateDag,

  validateDeterminism,

  summarizeValidation,
};