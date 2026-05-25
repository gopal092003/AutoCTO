/* =========================================================
 * AutoCTO Project Types
 * ========================================================= */

import type {
  Agent,
  AgentExecutionEvent,
} from "./agent.types";

export type ProjectStatus =
  | "DRAFT"
  | "PLANNING"
  | "ARCHITECTING"
  | "DEVELOPING"
  | "TESTING"
  | "SECURITY_REVIEW"
  | "DEPLOYING"
  | "RUNNING"
  | "PAUSED"
  | "FAILED"
  | "ARCHIVED";

export type ProjectVisibility =
  | "PRIVATE"
  | "INTERNAL"
  | "ORGANIZATION";

export type ProjectEnvironment =
  | "DEVELOPMENT"
  | "STAGING"
  | "PRODUCTION";

export type ProjectFramework =
  | "NEXTJS"
  | "FASTAPI"
  | "EXPRESS"
  | "NESTJS"
  | "DJANGO"
  | "FLASK"
  | "SPRING_BOOT"
  | "CUSTOM";

export type ProjectDeploymentProvider =
  | "VERCEL"
  | "RENDER"
  | "AWS"
  | "GCP"
  | "AZURE"
  | "KUBERNETES"
  | "CUSTOM";

export interface ProjectOwner {
  id: string;

  name: string;

  email: string;

  githubUsername?: string;

  avatarUrl?: string;
}

export interface ProjectRepository {
  provider: "github" | "gitlab" | "bitbucket";

  repositoryName: string;

  repositoryUrl: string;

  defaultBranch: string;

  private: boolean;
}

export interface ProjectTechStack {
  frontend?: {
    framework: ProjectFramework;

    language: string;

    styling?: string;

    stateManagement?: string;
  };

  backend?: {
    framework: ProjectFramework;

    language: string;

    apiStyle?: "REST" | "GRAPHQL" | "gRPC";
  };

  database?: {
    provider: string;

    orm?: string;
  };

  infrastructure?: {
    provider: string;

    orchestration?: string;

    containerization?: string;
  };

  aiProviders?: string[];
}

export interface ProjectEnvironmentConfig {
  environment: ProjectEnvironment;

  deploymentProvider: ProjectDeploymentProvider;

  apiBaseUrl?: string;

  frontendUrl?: string;

  region?: string;

  autoDeployEnabled: boolean;

  protected: boolean;
}

export interface ProjectBudget {
  maxMonthlyBudgetUsd: number;

  currentUsageUsd: number;

  tokenBudget: number;

  tokenUsage: number;

  alertsEnabled: boolean;
}

export interface ProjectMetrics {
  totalAgents: number;

  activeWorkflows: number;

  totalDeployments: number;

  successfulDeployments: number;

  failedDeployments: number;

  averageBuildTimeMs: number;

  averageDeploymentTimeMs: number;

  estimatedMonthlyCostUsd: number;

  uptimePercentage?: number;
}

export interface ProjectSecurityConfig {
  sandboxEnabled: boolean;

  policyEnforcementEnabled: boolean;

  dependencyScanningEnabled: boolean;

  secretScanningEnabled: boolean;

  deploymentApprovalsRequired: boolean;

  complianceProfiles: Array<
    "SOC2" | "GDPR" | "ISO27001"
  >;
}

export interface ProjectFeatureFlags {
  enableRealtimeLogs: boolean;

  enableWorkflowReplay: boolean;

  enableAutoRecovery: boolean;

  enableMultiAgentPlanning: boolean;

  enableCostGovernance: boolean;

  enableSandboxRuntime: boolean;

  enableAuditTrail: boolean;
}

export interface ProjectAuditMetadata {
  createdAt: string;

  updatedAt: string;

  createdBy: string;

  lastDeploymentAt?: string;

  archivedAt?: string;
}

export interface ProjectDeployment {
  id: string;

  environment: ProjectEnvironment;

  provider: ProjectDeploymentProvider;

  status:
    | "PENDING"
    | "BUILDING"
    | "DEPLOYING"
    | "HEALTH_CHECKING"
    | "SUCCESS"
    | "FAILED"
    | "ROLLED_BACK";

  version: string;

  commitSha: string;

  deploymentUrl?: string;

  logsUrl?: string;

  startedAt: string;

  completedAt?: string;

  triggeredBy: string;

  rollbackAvailable: boolean;
}

export interface ProjectWorkflowSummary {
  id: string;

  name: string;

  status:
    | "PENDING"
    | "RUNNING"
    | "COMPLETED"
    | "FAILED"
    | "CANCELLED";

  startedAt?: string;

  completedAt?: string;

  totalSteps: number;

  completedSteps: number;
}

export interface Project {
  id: string;

  organizationId: string;

  name: string;

  slug: string;

  description: string;

  vision?: string;

  status: ProjectStatus;

  visibility: ProjectVisibility;

  owner: ProjectOwner;

  repository?: ProjectRepository;

  techStack: ProjectTechStack;

  environments: ProjectEnvironmentConfig[];

  budget: ProjectBudget;

  metrics: ProjectMetrics;

  security: ProjectSecurityConfig;

  featureFlags: ProjectFeatureFlags;

  tags: string[];

  agents: Agent[];

  workflows: ProjectWorkflowSummary[];

  deployments: ProjectDeployment[];

  recentEvents: AgentExecutionEvent[];

  audit: ProjectAuditMetadata;
}

export interface CreateProjectInput {
  name: string;

  description: string;

  vision?: string;

  organizationId: string;

  visibility?: ProjectVisibility;

  techStack?: Partial<ProjectTechStack>;

  tags?: string[];
}

export interface UpdateProjectInput {
  name?: string;

  description?: string;

  vision?: string;

  status?: ProjectStatus;

  visibility?: ProjectVisibility;

  tags?: string[];

  featureFlags?: Partial<ProjectFeatureFlags>;
}

export interface ProjectSearchFilters {
  organizationId?: string;

  ownerId?: string;

  status?: ProjectStatus[];

  visibility?: ProjectVisibility[];

  tags?: string[];

  search?: string;
}

export interface ProjectPagination {
  page: number;

  limit: number;

  total: number;

  totalPages: number;
}

export interface ProjectListResponse {
  projects: Project[];

  pagination: ProjectPagination;
}

export interface ProjectHealth {
  status:
    | "HEALTHY"
    | "DEGRADED"
    | "UNHEALTHY";

  uptimePercentage: number;

  activeIncidents: number;

  failedWorkflows: number;

  failingAgents: number;

  lastCheckedAt: string;
}

export interface ProjectSnapshot {
  id: string;

  projectId: string;

  version: string;

  workflowState: Record<string, unknown>;

  deploymentState: Record<string, unknown>;

  createdAt: string;
}