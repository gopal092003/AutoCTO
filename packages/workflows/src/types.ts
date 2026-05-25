/* =========================================================
 * AutoCTO Workflow Types
 * ========================================================= */

import type {
  WorkflowDefinition,
  WorkflowExecutionStatus,
  WorkflowStep,
  WorkflowStepType,
  WorkflowTrigger,
  WorkflowStatus,
} from "@autocto/schemas/src/workflow";

/* =========================================================
 * Workflow Runtime Context
 * ========================================================= */

export interface WorkflowContext {
  executionId: string;

  workflowId: string;

  projectId?: string;

  organizationId?: string;

  userId?: string;

  environment?: string;

  startedAt: Date;

  variables: Record<
    string,
    unknown
  >;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Workflow Step Result
 * ========================================================= */

export interface WorkflowStepResult {
  stepId: string;

  stepName: string;

  type: WorkflowStepType;

  status:
    WorkflowExecutionStatus;

  success: boolean;

  startedAt: Date;

  completedAt?: Date;

  durationMs?: number;

  output?: unknown;

  error?: string;

  retries?: number;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Workflow Execution Result
 * ========================================================= */

export interface WorkflowExecutionResult {
  executionId: string;

  workflowId: string;

  workflowName?: string;

  status:
    WorkflowExecutionStatus;

  startedAt: Date;

  completedAt?: Date;

  durationMs?: number;

  success: boolean;

  steps:
    WorkflowStepResult[];

  output?: unknown;

  error?: string;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Workflow Runtime State
 * ========================================================= */

export interface WorkflowRuntimeState {
  currentStepId?: string;

  completedSteps:
    Set<string>;

  failedSteps:
    Set<string>;

  pendingSteps:
    Set<string>;

  skippedSteps:
    Set<string>;

  variables: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Workflow Step Executor
 * ========================================================= */

export interface WorkflowStepExecutor {
  type: WorkflowStepType;

  execute: (
    step: WorkflowStep,
    context: WorkflowContext
  ) => Promise<WorkflowStepResult>;
}

/* =========================================================
 * Workflow Hooks
 * ========================================================= */

export interface WorkflowHooks {
  onStart?: (
    context: WorkflowContext
  ) => Promise<void>;

  onComplete?: (
    result: WorkflowExecutionResult
  ) => Promise<void>;

  onFailure?: (
    result: WorkflowExecutionResult
  ) => Promise<void>;

  onStepStart?: (
    step: WorkflowStep,
    context: WorkflowContext
  ) => Promise<void>;

  onStepComplete?: (
    result: WorkflowStepResult,
    context: WorkflowContext
  ) => Promise<void>;

  onStepFailure?: (
    result: WorkflowStepResult,
    context: WorkflowContext
  ) => Promise<void>;
}

/* =========================================================
 * Workflow Scheduler Config
 * ========================================================= */

export interface WorkflowSchedulerConfig {
  enabled: boolean;

  concurrency: number;

  pollingIntervalMs: number;

  retryAttempts: number;

  retryDelayMs: number;
}

/* =========================================================
 * Workflow Trigger Payloads
 * ========================================================= */

export interface WorkflowTriggerPayload {
  trigger:
    WorkflowTrigger;

  payload?: Record<
    string,
    unknown
  >;

  metadata?: Record<
    string,
    unknown
  >;
}

/* =========================================================
 * Workflow Queue Job
 * ========================================================= */

export interface WorkflowQueueJob {
  id: string;

  workflowId: string;

  executionId: string;

  priority:
    | "LOW"
    | "NORMAL"
    | "HIGH"
    | "CRITICAL";

  payload?: Record<
    string,
    unknown
  >;

  scheduledAt?: Date;

  createdAt: Date;
}

/* =========================================================
 * Workflow Validation Result
 * ========================================================= */

export interface WorkflowValidationResult {
  valid: boolean;

  errors: string[];

  warnings: string[];
}

/* =========================================================
 * Workflow Metrics
 * ========================================================= */

export interface WorkflowMetrics {
  workflowId: string;

  totalExecutions: number;

  successfulExecutions: number;

  failedExecutions: number;

  cancelledExecutions: number;

  averageExecutionTimeMs: number;

  averageStepTimeMs: number;

  activeExecutions: number;

  lastExecutedAt?: Date;
}

/* =========================================================
 * Workflow Registry Entry
 * ========================================================= */

export interface WorkflowRegistryEntry {
  id: string;

  name: string;

  version: string;

  status:
    WorkflowStatus;

  workflow:
    WorkflowDefinition;

  registeredAt: Date;

  updatedAt: Date;
}

/* =========================================================
 * Workflow Graph Node
 * ========================================================= */

export interface WorkflowGraphNode {
  id: string;

  label: string;

  type: WorkflowStepType;

  dependencies: string[];
}

/* =========================================================
 * Workflow Graph Edge
 * ========================================================= */

export interface WorkflowGraphEdge {
  from: string;

  to: string;
}

/* =========================================================
 * Workflow DAG
 * ========================================================= */

export interface WorkflowDag {
  nodes:
    WorkflowGraphNode[];

  edges:
    WorkflowGraphEdge[];
}

/* =========================================================
 * Workflow Event Payloads
 * ========================================================= */

export interface WorkflowStartedEvent {
  executionId: string;

  workflowId: string;

  startedAt: Date;
}

export interface WorkflowCompletedEvent {
  executionId: string;

  workflowId: string;

  completedAt: Date;

  durationMs: number;
}

export interface WorkflowFailedEvent {
  executionId: string;

  workflowId: string;

  failedAt: Date;

  error: string;
}

export interface WorkflowStepEvent {
  executionId: string;

  workflowId: string;

  stepId: string;

  status:
    WorkflowExecutionStatus;

  timestamp: Date;
}

/* =========================================================
 * Workflow Engine Config
 * ========================================================= */

export interface WorkflowEngineConfig {
  concurrency?: number;

  timeoutMs?: number;

  retries?: number;

  persistState?: boolean;

  enableTelemetry?: boolean;

  enableEvents?: boolean;
}

/* =========================================================
 * Workflow Store Adapter
 * ========================================================= */

export interface WorkflowStoreAdapter {
  saveExecution: (
    result: WorkflowExecutionResult
  ) => Promise<void>;

  getExecution: (
    executionId: string
  ) => Promise<
    WorkflowExecutionResult | null
  >;

  listExecutions: (
    workflowId: string
  ) => Promise<
    WorkflowExecutionResult[]
  >;
}

/* =========================================================
 * Workflow Logger Interface
 * ========================================================= */

export interface WorkflowLogger {
  info: (
    message: string,
    metadata?: Record<
      string,
      unknown
    >
  ) => void;

  warn: (
    message: string,
    metadata?: Record<
      string,
      unknown
    >
  ) => void;

  error: (
    message: string,
    metadata?: Record<
      string,
      unknown
    >
  ) => void;

  debug: (
    message: string,
    metadata?: Record<
      string,
      unknown
    >
  ) => void;
}

/* =========================================================
 * Type Guards
 * ========================================================= */

export const isWorkflowCompleted =
  (
    status:
      WorkflowExecutionStatus
  ): boolean => {
    return (
      status ===
      "COMPLETED"
    );
  };

export const isWorkflowFailed =
  (
    status:
      WorkflowExecutionStatus
  ): boolean => {
    return (
      status ===
        "FAILED" ||
      status ===
        "TIMEOUT" ||
      status ===
        "CANCELLED"
    );
  };

export const isWorkflowRunning =
  (
    status:
      WorkflowExecutionStatus
  ): boolean => {
    return (
      status ===
      "RUNNING"
    );
  };

/* =========================================================
 * Default Export
 * ========================================================= */

export default {};