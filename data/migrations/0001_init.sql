-- =========================================================
-- AutoCTO Initial Database Migration
-- =========================================================

-- =========================================================
-- Extensions
-- =========================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =========================================================
-- Updated At Trigger
-- =========================================================

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- =========================================================
-- Organizations
-- =========================================================

CREATE TABLE organizations (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  name TEXT NOT NULL,

  slug TEXT NOT NULL UNIQUE,

  description TEXT,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_organizations_slug
ON organizations(slug);

-- =========================================================
-- Users
-- =========================================================

CREATE TABLE users (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE SET NULL,

  email TEXT NOT NULL UNIQUE,

  name TEXT,

  avatar_url TEXT,

  role TEXT NOT NULL DEFAULT 'member',

  password_hash TEXT,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email
ON users(email);

CREATE INDEX idx_users_organization_id
ON users(organization_id);

-- =========================================================
-- Sessions
-- =========================================================

CREATE TABLE sessions (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  user_id TEXT NOT NULL
    REFERENCES users(id)
    ON DELETE CASCADE,

  token TEXT NOT NULL UNIQUE,

  expires_at TIMESTAMPTZ NOT NULL,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_sessions_user_id
ON sessions(user_id);

CREATE INDEX idx_sessions_token
ON sessions(token);

-- =========================================================
-- Projects
-- =========================================================

CREATE TABLE projects (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  owner_id TEXT NOT NULL
    REFERENCES users(id)
    ON DELETE CASCADE,

  name TEXT NOT NULL,

  slug TEXT NOT NULL,

  description TEXT,

  repository_url TEXT,

  branch TEXT DEFAULT 'main',

  status TEXT NOT NULL DEFAULT 'ACTIVE',

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    organization_id,
    slug
  )
);

CREATE INDEX idx_projects_organization_id
ON projects(organization_id);

CREATE INDEX idx_projects_owner_id
ON projects(owner_id);

CREATE INDEX idx_projects_slug
ON projects(slug);

-- =========================================================
-- Workflows
-- =========================================================

CREATE TABLE workflows (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  project_id TEXT NOT NULL
    REFERENCES projects(id)
    ON DELETE CASCADE,

  created_by_id TEXT NOT NULL
    REFERENCES users(id)
    ON DELETE CASCADE,

  name TEXT NOT NULL,

  description TEXT,

  version TEXT NOT NULL DEFAULT '1.0.0',

  status TEXT NOT NULL DEFAULT 'DRAFT',

  definition JSONB NOT NULL,

  metadata JSONB DEFAULT '{}'::JSONB,

  last_executed_at TIMESTAMPTZ,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_workflows_project_id
ON workflows(project_id);

CREATE INDEX idx_workflows_created_by_id
ON workflows(created_by_id);

CREATE INDEX idx_workflows_status
ON workflows(status);

-- =========================================================
-- Workflow Executions
-- =========================================================

CREATE TABLE workflow_executions (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT NOT NULL
    REFERENCES workflows(id)
    ON DELETE CASCADE,

  triggered_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  status TEXT NOT NULL DEFAULT 'PENDING',

  input JSONB DEFAULT '{}'::JSONB,

  output JSONB,

  error TEXT,

  started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  completed_at TIMESTAMPTZ,

  duration_ms INTEGER,

  metadata JSONB DEFAULT '{}'::JSONB
);

CREATE INDEX idx_workflow_executions_workflow_id
ON workflow_executions(workflow_id);

CREATE INDEX idx_workflow_executions_status
ON workflow_executions(status);

-- =========================================================
-- Agents
-- =========================================================

CREATE TABLE agents (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT
    REFERENCES workflows(id)
    ON DELETE SET NULL,

  created_by_id TEXT NOT NULL
    REFERENCES users(id)
    ON DELETE CASCADE,

  name TEXT NOT NULL,

  description TEXT,

  role TEXT NOT NULL,

  provider TEXT NOT NULL,

  model TEXT NOT NULL,

  status TEXT NOT NULL DEFAULT 'IDLE',

  configuration JSONB NOT NULL DEFAULT '{}'::JSONB,

  tags TEXT[] DEFAULT ARRAY[]::TEXT[],

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agents_workflow_id
ON agents(workflow_id);

CREATE INDEX idx_agents_provider
ON agents(provider);

CREATE INDEX idx_agents_status
ON agents(status);

-- =========================================================
-- Agent Executions
-- =========================================================

CREATE TABLE agent_executions (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_id TEXT NOT NULL
    REFERENCES agents(id)
    ON DELETE CASCADE,

  workflow_execution_id TEXT
    REFERENCES workflow_executions(id)
    ON DELETE SET NULL,

  success BOOLEAN NOT NULL DEFAULT FALSE,

  input JSONB DEFAULT '{}'::JSONB,

  output JSONB,

  error TEXT,

  tokens_used INTEGER DEFAULT 0,

  latency_ms INTEGER DEFAULT 0,

  estimated_cost NUMERIC(12, 6) DEFAULT 0,

  provider TEXT NOT NULL,

  model TEXT NOT NULL,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agent_executions_agent_id
ON agent_executions(agent_id);

CREATE INDEX idx_agent_executions_workflow_execution_id
ON agent_executions(workflow_execution_id);

-- =========================================================
-- Deployments
-- =========================================================

CREATE TABLE deployments (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  project_id TEXT NOT NULL
    REFERENCES projects(id)
    ON DELETE CASCADE,

  created_by_id TEXT NOT NULL
    REFERENCES users(id)
    ON DELETE CASCADE,

  environment TEXT NOT NULL,

  version TEXT NOT NULL,

  commit_sha TEXT,

  status TEXT NOT NULL DEFAULT 'PENDING',

  configuration JSONB NOT NULL DEFAULT '{}'::JSONB,

  metadata JSONB DEFAULT '{}'::JSONB,

  completed_at TIMESTAMPTZ,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_deployments_project_id
ON deployments(project_id);

CREATE INDEX idx_deployments_status
ON deployments(status);

CREATE INDEX idx_deployments_environment
ON deployments(environment);

-- =========================================================
-- Events
-- =========================================================

CREATE TABLE events (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  type TEXT NOT NULL,

  source TEXT NOT NULL,

  priority TEXT NOT NULL DEFAULT 'NORMAL',

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE SET NULL,

  user_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  payload JSONB NOT NULL DEFAULT '{}'::JSONB,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_events_type
ON events(type);

CREATE INDEX idx_events_source
ON events(source);

CREATE INDEX idx_events_created_at
ON events(created_at DESC);

-- =========================================================
-- Notifications
-- =========================================================

CREATE TABLE notifications (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  user_id TEXT NOT NULL
    REFERENCES users(id)
    ON DELETE CASCADE,

  type TEXT NOT NULL,

  title TEXT NOT NULL,

  message TEXT NOT NULL,

  read BOOLEAN NOT NULL DEFAULT FALSE,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_notifications_user_id
ON notifications(user_id);

CREATE INDEX idx_notifications_read
ON notifications(read);

-- =========================================================
-- API Keys
-- =========================================================

CREATE TABLE api_keys (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  created_by_id TEXT NOT NULL
    REFERENCES users(id)
    ON DELETE CASCADE,

  name TEXT NOT NULL,

  key_hash TEXT NOT NULL UNIQUE,

  last_used_at TIMESTAMPTZ,

  expires_at TIMESTAMPTZ,

  revoked BOOLEAN NOT NULL DEFAULT FALSE,

  scopes TEXT[] DEFAULT ARRAY[]::TEXT[],

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_api_keys_organization_id
ON api_keys(organization_id);

CREATE INDEX idx_api_keys_key_hash
ON api_keys(key_hash);

-- =========================================================
-- Audit Logs
-- =========================================================

CREATE TABLE audit_logs (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE SET NULL,

  user_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  action TEXT NOT NULL,

  resource_type TEXT NOT NULL,

  resource_id TEXT,

  metadata JSONB DEFAULT '{}'::JSONB,

  ip_address TEXT,

  user_agent TEXT,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_organization_id
ON audit_logs(organization_id);

CREATE INDEX idx_audit_logs_user_id
ON audit_logs(user_id);

CREATE INDEX idx_audit_logs_action
ON audit_logs(action);

CREATE INDEX idx_audit_logs_created_at
ON audit_logs(created_at DESC);

-- =========================================================
-- Triggers
-- =========================================================

CREATE TRIGGER trg_organizations_updated_at
BEFORE UPDATE ON organizations
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_projects_updated_at
BEFORE UPDATE ON projects
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_workflows_updated_at
BEFORE UPDATE ON workflows
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_agents_updated_at
BEFORE UPDATE ON agents
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_deployments_updated_at
BEFORE UPDATE ON deployments
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

-- =========================================================
-- Seed Roles
-- =========================================================

INSERT INTO organizations (
  name,
  slug
)
VALUES (
  'AutoCTO',
  'autocto'
);

-- =========================================================
-- Migration Complete
-- =========================================================