/* =========================================================
 * AutoCTO Workflow Types
 * ========================================================= */

export type WorkflowStatus =
  | "DRAFT"
  | "QUEUED"
  | "RUNNING"
  | "WAITING"
  | "PAUSED"
  | "COMPLETED"
  | "FAILED"
  | "CANCELLED"
  | "ROLLED_BACK";

export type WorkflowPriority =
  | "LOW"
  | "MEDIUM"
  | "HIGH"
  | "CRITICAL";

export type WorkflowStepType =
  | "AGENT_CALL"
  | "CONDITION"
  | "PARALLEL"
  | "SEQUENTIAL"
  | "WAIT"
  | "APPROVAL"
  | "DEPLOYMENT"
  | "SECURITY_SCAN"
  | "NOTIFICATION"
  | "CUSTOM";

export type WorkflowTriggerType =
  | "MANUAL"
  | "API"
  | "WEBHOOK"
  | "SCHEDULE"
  | "SYSTEM"
  | "EVENT";

export interface WorkflowMetadata {
  createdAt: string;

  updatedAt: string;

  createdBy: string;

  version: string;

  tags: string[];
}

export interface WorkflowExecutionWindow {
  startedAt?: string;

  completedAt?: string;

  durationMs?: number;
}

export interface WorkflowRetryPolicy {
  enabled: boolean;

  maxRetries: number;

  retryDelayMs: number;

  exponentialBackoff: boolean;
}

export interface WorkflowResourceLimits {
  maxExecutionTimeSeconds: number;

  maxParallelSteps: number;

  maxMemoryMb?: number;

  maxCpuCores?: number;
}

export interface WorkflowApprovalConfig {
  required: boolean;

  approvers?: string[];

  timeoutSeconds?: number;
}

export interface WorkflowCondition {
  expression: string;

  description?: string;
}

export interface WorkflowStepInput {
  [key: string]: unknown;
}

export interface WorkflowStepOutput {
  [key: string]: unknown;
}

export interface WorkflowStepError {
  code: string;

  message: string;

  details?: Record<string, unknown>;
}

export interface WorkflowStep {
  id: string;

  name: string;

  description?: string;

  type: WorkflowStepType;

  status:
    | "PENDING"
    | "RUNNING"
    | "WAITING"
    | "COMPLETED"
    | "FAILED"
    | "SKIPPED";

  agentId?: string;

  dependsOn?: string[];

  nextSteps?: string[];

  condition?: WorkflowCondition;

  input?: WorkflowStepInput;

  output?: WorkflowStepOutput;

  error?: WorkflowStepError;

  retryPolicy?: WorkflowRetryPolicy;

  approval?: WorkflowApprovalConfig;

  execution: WorkflowExecutionWindow;
}

export interface WorkflowExecutionMetrics {
  totalSteps: number;

  completedSteps: number;

  failedSteps: number;

  skippedSteps: number;

  runningSteps: number;

  averageStepDurationMs: number;

  estimatedCostUsd: number;

  tokenUsage: number;
}

export interface WorkflowCheckpoint {
  id: string;

  workflowId: string;

  stepId?: string;

  checkpointNumber: number;

  snapshot: Record<string, unknown>;

  createdAt: string;
}

export interface WorkflowReplayConfig {
  enabled: boolean;

  replayFromStepId?: string;

  restoreCheckpointId?: string;
}

export interface WorkflowEvent {
  id: string;

  workflowId: string;

  stepId?: string;

  type:
    | "WORKFLOW_STARTED"
    | "WORKFLOW_COMPLETED"
    | "WORKFLOW_FAILED"
    | "STEP_STARTED"
    | "STEP_COMPLETED"
    | "STEP_FAILED"
    | "APPROVAL_REQUIRED"
    | "APPROVED"
    | "RETRY_TRIGGERED";

  timestamp: string;

  payload?: Record<string, unknown>;
}

export interface WorkflowTrigger {
  type: WorkflowTriggerType;

  triggeredBy?: string;

  source?: string;

  eventName?: string;

  scheduleCron?: string;

  webhookId?: string;
}

export interface WorkflowTemplate {
  id: string;

  name: string;

  description: string;

  category:
    | "STARTUP_MVP"
    | "FULLSTACK"
    | "API_ONLY"
    | "SECURITY_AUDIT"
    | "DEPLOYMENT"
    | "CUSTOM";

  version: string;

  steps: WorkflowStep[];
}

export interface WorkflowSecurityConfig {
  sandboxExecution: boolean;

  policyValidation: boolean;

  requireDeploymentApproval: boolean;

  secretScanning: boolean;

  dependencyAudit: boolean;
}

export interface Workflow {
  id: string;

  organizationId: string;

  projectId: string;

  name: string;

  description?: string;

  status: WorkflowStatus;

  priority: WorkflowPriority;

  trigger: WorkflowTrigger;

  steps: WorkflowStep[];

  metrics: WorkflowExecutionMetrics;

  checkpoints: WorkflowCheckpoint[];

  replay: WorkflowReplayConfig;

  security: WorkflowSecurityConfig;

  resourceLimits: WorkflowResourceLimits;

  execution: WorkflowExecutionWindow;

  events: WorkflowEvent[];

  metadata: WorkflowMetadata;
}

export interface CreateWorkflowInput {
  projectId: string;

  name: string;

  description?: string;

  priority?: WorkflowPriority;

  templateId?: string;

  trigger?: Partial<WorkflowTrigger>;

  steps?: WorkflowStep[];
}

export interface UpdateWorkflowInput {
  name?: string;

  description?: string;

  status?: WorkflowStatus;

  priority?: WorkflowPriority;
}

export interface WorkflowSearchFilters {
  organizationId?: string;

  projectId?: string;

  status?: WorkflowStatus[];

  priority?: WorkflowPriority[];

  triggerType?: WorkflowTriggerType[];

  search?: string;
}

export interface WorkflowPagination {
  page: number;

  limit: number;

  total: number;

  totalPages: number;
}

export interface WorkflowListResponse {
  workflows: Workflow[];

  pagination: WorkflowPagination;
}

export interface WorkflowExecutionResult<T = unknown> {
  success: boolean;

  workflowId: string;

  data?: T;

  error?: WorkflowStepError;

  completedSteps: number;

  failedSteps: number;

  durationMs: number;

  tokenUsage?: number;

  estimatedCostUsd?: number;
}

export interface WorkflowDAGNode {
  id: string;

  label: string;

  type: WorkflowStepType;

  status: WorkflowStep["status"];

  position?: {
    x: number;

    y: number;
  };
}

export interface WorkflowDAGEdge {
  id: string;

  source: string;

  target: string;

  animated?: boolean;
}

export interface WorkflowVisualization {
  nodes: WorkflowDAGNode[];

  edges: WorkflowDAGEdge[];
}