/* =========================================================
 * AutoCTO Agent Types
 * ========================================================= */

export type AgentRole =
  | "CEO"
  | "CTO"
  | "ENGINEER"
  | "SECURITY"
  | "DEVOPS"
  | "REVIEWER"
  | "SYSTEM";

export type AgentStatus =
  | "IDLE"
  | "INITIALIZING"
  | "PLANNING"
  | "RUNNING"
  | "WAITING"
  | "BLOCKED"
  | "RETRYING"
  | "COMPLETED"
  | "FAILED"
  | "TERMINATED";

export type AgentPriority =
  | "LOW"
  | "MEDIUM"
  | "HIGH"
  | "CRITICAL";

export type AgentExecutionMode =
  | "SEQUENTIAL"
  | "PARALLEL"
  | "ISOLATED";

export interface AgentCapability {
  id: string;

  name: string;

  description: string;

  version: string;

  enabled: boolean;

  permissions: string[];

  tags: string[];
}

export interface AgentPermission {
  resource: string;

  actions: string[];

  constraints?: Record<string, unknown>;
}

export interface AgentRuntimeLimits {
  maxCpuCores: number;

  maxMemoryMb: number;

  maxExecutionTimeSeconds: number;

  allowNetworkAccess: boolean;

  allowFilesystemWrite: boolean;

  allowShellExecution: boolean;
}

export interface AgentMemoryContext {
  episodicMemoryEnabled: boolean;

  semanticMemoryEnabled: boolean;

  workingMemoryEnabled: boolean;

  maxContextWindowTokens: number;

  memoryNamespace?: string;
}

export interface AgentModelConfig {
  provider: "openai" | "anthropic" | "google";

  model: string;

  temperature: number;

  maxTokens: number;

  fallbackModel?: string;

  streamingEnabled: boolean;
}

export interface AgentToolDefinition {
  id: string;

  name: string;

  description: string;

  version: string;

  enabled: boolean;

  timeoutSeconds: number;

  dangerous: boolean;

  requiresApproval: boolean;

  inputSchema?: Record<string, unknown>;

  outputSchema?: Record<string, unknown>;
}

export interface AgentExecutionMetrics {
  totalRuns: number;

  successfulRuns: number;

  failedRuns: number;

  averageLatencyMs: number;

  tokenUsage: number;

  estimatedCostUsd: number;

  lastExecutionAt?: string;
}

export interface AgentHealth {
  status: "HEALTHY" | "DEGRADED" | "UNHEALTHY";

  heartbeatAt: string;

  uptimeSeconds: number;

  activeTasks: number;

  queuedTasks: number;

  errorRate: number;
}

export interface AgentAuditMetadata {
  createdBy: string;

  createdAt: string;

  updatedAt: string;

  version: string;

  checksum?: string;
}

export interface Agent {
  id: string;

  organizationId: string;

  projectId?: string;

  name: string;

  slug: string;

  role: AgentRole;

  description: string;

  status: AgentStatus;

  priority: AgentPriority;

  executionMode: AgentExecutionMode;

  capabilities: AgentCapability[];

  permissions: AgentPermission[];

  runtimeLimits: AgentRuntimeLimits;

  memory: AgentMemoryContext;

  model: AgentModelConfig;

  tools: AgentToolDefinition[];

  metrics: AgentExecutionMetrics;

  health: AgentHealth;

  tags: string[];

  enabled: boolean;

  sandboxed: boolean;

  audit: AgentAuditMetadata;
}

export interface AgentTask {
  id: string;

  agentId: string;

  workflowId: string;

  projectId: string;

  title: string;

  description: string;

  status:
    | "PENDING"
    | "RUNNING"
    | "COMPLETED"
    | "FAILED"
    | "CANCELLED";

  priority: AgentPriority;

  input: Record<string, unknown>;

  output?: Record<string, unknown>;

  error?: string;

  startedAt?: string;

  completedAt?: string;

  retryCount: number;
}

export interface AgentExecutionEvent {
  id: string;

  agentId: string;

  workflowId?: string;

  type:
    | "STARTED"
    | "COMPLETED"
    | "FAILED"
    | "RETRY"
    | "WAITING"
    | "MESSAGE"
    | "APPROVAL_REQUIRED";

  timestamp: string;

  payload?: Record<string, unknown>;

  metadata?: Record<string, unknown>;
}

export interface AgentCommunicationMessage {
  id: string;

  senderAgentId: string;

  receiverAgentId: string;

  workflowId?: string;

  type:
    | "COMMAND"
    | "STATUS_UPDATE"
    | "RESULT"
    | "REQUEST"
    | "ERROR";

  content: string;

  payload?: Record<string, unknown>;

  createdAt: string;
}

export interface AgentCheckpoint {
  id: string;

  agentId: string;

  workflowId: string;

  checkpointNumber: number;

  state: Record<string, unknown>;

  createdAt: string;
}

export interface AgentExecutionResult<T = unknown> {
  success: boolean;

  data?: T;

  error?: string;

  durationMs: number;

  tokenUsage?: number;

  estimatedCostUsd?: number;
}