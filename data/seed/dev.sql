-- =========================================================
-- AutoCTO Capabilities & Feature Registry Migration
-- =========================================================

-- =========================================================
-- Capability Registry
-- =========================================================

CREATE TABLE capabilities (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  key TEXT NOT NULL UNIQUE,

  name TEXT NOT NULL,

  description TEXT,

  category TEXT NOT NULL,

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  experimental BOOLEAN NOT NULL DEFAULT FALSE,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_capabilities_key
ON capabilities(key);

CREATE INDEX idx_capabilities_category
ON capabilities(category);

CREATE INDEX idx_capabilities_enabled
ON capabilities(enabled);

-- =========================================================
-- Tenant Capabilities
-- =========================================================

CREATE TABLE tenant_capabilities (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  capability_id TEXT NOT NULL
    REFERENCES capabilities(id)
    ON DELETE CASCADE,

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  configuration JSONB DEFAULT '{}'::JSONB,

  granted_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  granted_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  expires_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  UNIQUE (
    organization_id,
    capability_id
  )
);

CREATE INDEX idx_tenant_capabilities_organization_id
ON tenant_capabilities(organization_id);

CREATE INDEX idx_tenant_capabilities_capability_id
ON tenant_capabilities(capability_id);

CREATE INDEX idx_tenant_capabilities_enabled
ON tenant_capabilities(enabled);

-- =========================================================
-- Agent Capabilities
-- =========================================================

CREATE TABLE agent_capabilities (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_id TEXT NOT NULL
    REFERENCES agents(id)
    ON DELETE CASCADE,

  capability_id TEXT NOT NULL
    REFERENCES capabilities(id)
    ON DELETE CASCADE,

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  configuration JSONB DEFAULT '{}'::JSONB,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    agent_id,
    capability_id
  )
);

CREATE INDEX idx_agent_capabilities_agent_id
ON agent_capabilities(agent_id);

CREATE INDEX idx_agent_capabilities_capability_id
ON agent_capabilities(capability_id);

-- =========================================================
-- Workflow Capabilities
-- =========================================================

CREATE TABLE workflow_capabilities (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT NOT NULL
    REFERENCES workflows(id)
    ON DELETE CASCADE,

  capability_id TEXT NOT NULL
    REFERENCES capabilities(id)
    ON DELETE CASCADE,

  required BOOLEAN NOT NULL DEFAULT FALSE,

  configuration JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    workflow_id,
    capability_id
  )
);

CREATE INDEX idx_workflow_capabilities_workflow_id
ON workflow_capabilities(workflow_id);

CREATE INDEX idx_workflow_capabilities_capability_id
ON workflow_capabilities(capability_id);

-- =========================================================
-- Capability Usage Metrics
-- =========================================================

CREATE TABLE capability_usage_metrics (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  capability_id TEXT NOT NULL
    REFERENCES capabilities(id)
    ON DELETE CASCADE,

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  executions BIGINT NOT NULL DEFAULT 0,

  failures BIGINT NOT NULL DEFAULT 0,

  average_latency_ms INTEGER DEFAULT 0,

  total_cost NUMERIC(14, 6) DEFAULT 0,

  last_used_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    capability_id,
    organization_id
  )
);

CREATE INDEX idx_capability_usage_metrics_capability_id
ON capability_usage_metrics(capability_id);

CREATE INDEX idx_capability_usage_metrics_organization_id
ON capability_usage_metrics(organization_id);

-- =========================================================
-- Capability Dependencies
-- =========================================================

CREATE TABLE capability_dependencies (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  capability_id TEXT NOT NULL
    REFERENCES capabilities(id)
    ON DELETE CASCADE,

  depends_on_capability_id TEXT NOT NULL
    REFERENCES capabilities(id)
    ON DELETE CASCADE,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    capability_id,
    depends_on_capability_id
  )
);

CREATE INDEX idx_capability_dependencies_capability_id
ON capability_dependencies(capability_id);

CREATE INDEX idx_capability_dependencies_depends_on
ON capability_dependencies(depends_on_capability_id);

-- =========================================================
-- Capability Access Logs
-- =========================================================

CREATE TABLE capability_access_logs (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  capability_id TEXT NOT NULL
    REFERENCES capabilities(id)
    ON DELETE CASCADE,

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE SET NULL,

  user_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  agent_id TEXT
    REFERENCES agents(id)
    ON DELETE SET NULL,

  workflow_execution_id TEXT
    REFERENCES workflow_executions(id)
    ON DELETE SET NULL,

  success BOOLEAN NOT NULL DEFAULT TRUE,

  latency_ms INTEGER DEFAULT 0,

  error TEXT,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_capability_access_logs_capability_id
ON capability_access_logs(capability_id);

CREATE INDEX idx_capability_access_logs_organization_id
ON capability_access_logs(organization_id);

CREATE INDEX idx_capability_access_logs_created_at
ON capability_access_logs(created_at DESC);

-- =========================================================
-- Feature Flags
-- =========================================================

CREATE TABLE feature_flags (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  key TEXT NOT NULL UNIQUE,

  name TEXT NOT NULL,

  description TEXT,

  enabled BOOLEAN NOT NULL DEFAULT FALSE,

  rollout_percentage INTEGER NOT NULL DEFAULT 0,

  environment TEXT DEFAULT 'production',

  conditions JSONB DEFAULT '{}'::JSONB,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_feature_flags_key
ON feature_flags(key);

CREATE INDEX idx_feature_flags_enabled
ON feature_flags(enabled);

CREATE INDEX idx_feature_flags_environment
ON feature_flags(environment);

-- =========================================================
-- Tenant Feature Flags
-- =========================================================

CREATE TABLE tenant_feature_flags (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  feature_flag_id TEXT NOT NULL
    REFERENCES feature_flags(id)
    ON DELETE CASCADE,

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    organization_id,
    feature_flag_id
  )
);

CREATE INDEX idx_tenant_feature_flags_organization_id
ON tenant_feature_flags(organization_id);

CREATE INDEX idx_tenant_feature_flags_feature_flag_id
ON tenant_feature_flags(feature_flag_id);

-- =========================================================
-- Triggers
-- =========================================================

CREATE TRIGGER trg_capabilities_updated_at
BEFORE UPDATE ON capabilities
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_capability_usage_metrics_updated_at
BEFORE UPDATE ON capability_usage_metrics
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_feature_flags_updated_at
BEFORE UPDATE ON feature_flags
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

-- =========================================================
-- Seed Capabilities
-- =========================================================

INSERT INTO capabilities (
  key,
  name,
  description,
  category
)
VALUES
(
  'workflow.execution',
  'Workflow Execution',
  'Execute and orchestrate workflows',
  'workflow'
),
(
  'agent.reasoning',
  'Agent Reasoning',
  'Advanced AI reasoning and planning',
  'ai'
),
(
  'deployment.automation',
  'Deployment Automation',
  'Automated deployments and rollbacks',
  'deployment'
),
(
  'audit.logging',
  'Audit Logging',
  'Security and compliance audit logs',
  'security'
),
(
  'realtime.websocket',
  'Realtime WebSocket',
  'Realtime event subscriptions',
  'platform'
),
(
  'cost.tracking',
  'Cost Tracking',
  'Track AI and infrastructure costs',
  'billing'
);

-- =========================================================
-- Seed Feature Flags
-- =========================================================

INSERT INTO feature_flags (
  key,
  name,
  description,
  enabled,
  rollout_percentage
)
VALUES
(
  'new-workflow-engine',
  'New Workflow Engine',
  'Enable v2 distributed workflow runtime',
  TRUE,
  100
),
(
  'agent-memory-v2',
  'Agent Memory V2',
  'Enhanced persistent memory layer',
  FALSE,
  10
),
(
  'realtime-collaboration',
  'Realtime Collaboration',
  'Collaborative workflow editing',
  FALSE,
  5
);

-- =========================================================
-- Migration Complete
-- =========================================================