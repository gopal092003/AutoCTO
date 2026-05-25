-- =========================================================
-- AutoCTO Multi-Tenancy & Isolation Migration
-- =========================================================

-- =========================================================
-- Tenant Settings
-- =========================================================

CREATE TABLE tenant_settings (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL UNIQUE
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  default_role TEXT NOT NULL DEFAULT 'member',

  enforce_sso BOOLEAN NOT NULL DEFAULT FALSE,

  allow_public_workflows BOOLEAN NOT NULL DEFAULT FALSE,

  enable_audit_logs BOOLEAN NOT NULL DEFAULT TRUE,

  enable_agent_memory BOOLEAN NOT NULL DEFAULT TRUE,

  enable_api_access BOOLEAN NOT NULL DEFAULT TRUE,

  max_projects INTEGER NOT NULL DEFAULT 100,

  max_workflows INTEGER NOT NULL DEFAULT 1000,

  max_agents INTEGER NOT NULL DEFAULT 500,

  max_storage_bytes BIGINT NOT NULL DEFAULT 10737418240,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tenant_settings_organization_id
ON tenant_settings(organization_id);

-- =========================================================
-- Organization Members
-- =========================================================

CREATE TABLE organization_members (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  user_id TEXT NOT NULL
    REFERENCES users(id)
    ON DELETE CASCADE,

  role TEXT NOT NULL DEFAULT 'member',

  invited_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  invited_at TIMESTAMPTZ,

  joined_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    organization_id,
    user_id
  )
);

CREATE INDEX idx_organization_members_organization_id
ON organization_members(organization_id);

CREATE INDEX idx_organization_members_user_id
ON organization_members(user_id);

CREATE INDEX idx_organization_members_role
ON organization_members(role);

-- =========================================================
-- Tenant Invitations
-- =========================================================

CREATE TABLE tenant_invitations (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  invited_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  email TEXT NOT NULL,

  role TEXT NOT NULL DEFAULT 'member',

  token TEXT NOT NULL UNIQUE,

  expires_at TIMESTAMPTZ NOT NULL,

  accepted_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tenant_invitations_organization_id
ON tenant_invitations(organization_id);

CREATE INDEX idx_tenant_invitations_email
ON tenant_invitations(email);

CREATE INDEX idx_tenant_invitations_token
ON tenant_invitations(token);

-- =========================================================
-- Tenant Usage Metrics
-- =========================================================

CREATE TABLE tenant_usage_metrics (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  projects_count INTEGER NOT NULL DEFAULT 0,

  workflows_count INTEGER NOT NULL DEFAULT 0,

  agents_count INTEGER NOT NULL DEFAULT 0,

  deployments_count INTEGER NOT NULL DEFAULT 0,

  api_requests_count BIGINT NOT NULL DEFAULT 0,

  workflow_executions_count BIGINT NOT NULL DEFAULT 0,

  tokens_used BIGINT NOT NULL DEFAULT 0,

  storage_used_bytes BIGINT NOT NULL DEFAULT 0,

  last_calculated_at TIMESTAMPTZ,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (organization_id)
);

CREATE INDEX idx_tenant_usage_metrics_organization_id
ON tenant_usage_metrics(organization_id);

-- =========================================================
-- Tenant Domains
-- =========================================================

CREATE TABLE tenant_domains (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  domain TEXT NOT NULL UNIQUE,

  verified BOOLEAN NOT NULL DEFAULT FALSE,

  verification_token TEXT,

  primary_domain BOOLEAN NOT NULL DEFAULT FALSE,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tenant_domains_organization_id
ON tenant_domains(organization_id);

CREATE INDEX idx_tenant_domains_domain
ON tenant_domains(domain);

-- =========================================================
-- Tenant API Rate Limits
-- =========================================================

CREATE TABLE tenant_rate_limits (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL UNIQUE
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  requests_per_minute INTEGER NOT NULL DEFAULT 1000,

  requests_per_hour INTEGER NOT NULL DEFAULT 50000,

  requests_per_day INTEGER NOT NULL DEFAULT 1000000,

  concurrent_workflows INTEGER NOT NULL DEFAULT 50,

  concurrent_agents INTEGER NOT NULL DEFAULT 100,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tenant_rate_limits_organization_id
ON tenant_rate_limits(organization_id);

-- =========================================================
-- Tenant Billing
-- =========================================================

CREATE TABLE tenant_billing (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL UNIQUE
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  plan TEXT NOT NULL DEFAULT 'free',

  status TEXT NOT NULL DEFAULT 'active',

  billing_email TEXT,

  stripe_customer_id TEXT,

  stripe_subscription_id TEXT,

  current_period_start TIMESTAMPTZ,

  current_period_end TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tenant_billing_organization_id
ON tenant_billing(organization_id);

CREATE INDEX idx_tenant_billing_plan
ON tenant_billing(plan);

-- =========================================================
-- Row Level Security Enablement
-- =========================================================

ALTER TABLE projects
ENABLE ROW LEVEL SECURITY;

ALTER TABLE workflows
ENABLE ROW LEVEL SECURITY;

ALTER TABLE agents
ENABLE ROW LEVEL SECURITY;

ALTER TABLE deployments
ENABLE ROW LEVEL SECURITY;

ALTER TABLE audit_logs
ENABLE ROW LEVEL SECURITY;

-- =========================================================
-- Tenant Isolation Policies
-- =========================================================

CREATE POLICY tenant_projects_policy
ON projects
USING (
  organization_id =
  current_setting(
    'app.current_organization_id',
    true
  )
);

CREATE POLICY tenant_workflows_policy
ON workflows
USING (
  project_id IN (
    SELECT id
    FROM projects
    WHERE organization_id =
      current_setting(
        'app.current_organization_id',
        true
      )
  )
);

CREATE POLICY tenant_agents_policy
ON agents
USING (
  workflow_id IS NULL
  OR workflow_id IN (
    SELECT w.id
    FROM workflows w
    INNER JOIN projects p
      ON p.id = w.project_id
    WHERE p.organization_id =
      current_setting(
        'app.current_organization_id',
        true
      )
  )
);

CREATE POLICY tenant_deployments_policy
ON deployments
USING (
  project_id IN (
    SELECT id
    FROM projects
    WHERE organization_id =
      current_setting(
        'app.current_organization_id',
        true
      )
  )
);

CREATE POLICY tenant_audit_logs_policy
ON audit_logs
USING (
  organization_id =
  current_setting(
    'app.current_organization_id',
    true
  )
);

-- =========================================================
-- Tenant Context Helper
-- =========================================================

CREATE OR REPLACE FUNCTION set_tenant_context(
  tenant_id TEXT
)
RETURNS VOID AS $$
BEGIN
  PERFORM set_config(
    'app.current_organization_id',
    tenant_id,
    TRUE
  );
END;
$$ LANGUAGE plpgsql;

-- =========================================================
-- Triggers
-- =========================================================

CREATE TRIGGER trg_tenant_settings_updated_at
BEFORE UPDATE ON tenant_settings
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_organization_members_updated_at
BEFORE UPDATE ON organization_members
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_tenant_usage_metrics_updated_at
BEFORE UPDATE ON tenant_usage_metrics
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_tenant_domains_updated_at
BEFORE UPDATE ON tenant_domains
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_tenant_rate_limits_updated_at
BEFORE UPDATE ON tenant_rate_limits
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_tenant_billing_updated_at
BEFORE UPDATE ON tenant_billing
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

-- =========================================================
-- Seed Default Tenant Configurations
-- =========================================================

INSERT INTO tenant_settings (
  organization_id
)
SELECT id
FROM organizations;

INSERT INTO tenant_usage_metrics (
  organization_id
)
SELECT id
FROM organizations;

INSERT INTO tenant_rate_limits (
  organization_id
)
SELECT id
FROM organizations;

INSERT INTO tenant_billing (
  organization_id
)
SELECT id
FROM organizations;

-- =========================================================
-- Migration Complete
-- =========================================================