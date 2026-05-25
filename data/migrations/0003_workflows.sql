-- =========================================================
-- AutoCTO Workflow Runtime Migration
-- =========================================================

-- =========================================================
-- Workflow Templates
-- =========================================================

CREATE TABLE workflow_templates (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  created_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  name TEXT NOT NULL,

  slug TEXT NOT NULL,

  category TEXT,

  description TEXT,

  version TEXT NOT NULL DEFAULT '1.0.0',

  workflow JSONB NOT NULL,

  public BOOLEAN NOT NULL DEFAULT FALSE,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    organization_id,
    slug
  )
);

CREATE INDEX idx_workflow_templates_organization_id
ON workflow_templates(organization_id);

CREATE INDEX idx_workflow_templates_category
ON workflow_templates(category);

CREATE INDEX idx_workflow_templates_public
ON workflow_templates(public);

-- =========================================================
-- Workflow Step Executions
-- =========================================================

CREATE TABLE workflow_step_executions (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_execution_id TEXT NOT NULL
    REFERENCES workflow_executions(id)
    ON DELETE CASCADE,

  step_id TEXT NOT NULL,

  step_name TEXT NOT NULL,

  step_type TEXT NOT NULL,

  status TEXT NOT NULL DEFAULT 'PENDING',

  input JSONB DEFAULT '{}'::JSONB,

  output JSONB,

  error TEXT,

  retries INTEGER NOT NULL DEFAULT 0,

  started_at TIMESTAMPTZ,

  completed_at TIMESTAMPTZ,

  duration_ms INTEGER,

  metadata JSONB DEFAULT '{}'::JSONB
);

CREATE INDEX idx_workflow_step_executions_workflow_execution_id
ON workflow_step_executions(workflow_execution_id);

CREATE INDEX idx_workflow_step_executions_status
ON workflow_step_executions(status);

CREATE INDEX idx_workflow_step_executions_step_id
ON workflow_step_executions(step_id);

-- =========================================================
-- Workflow Variables
-- =========================================================

CREATE TABLE workflow_runtime_variables (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_execution_id TEXT NOT NULL
    REFERENCES workflow_executions(id)
    ON DELETE CASCADE,

  key TEXT NOT NULL,

  value JSONB DEFAULT '{}'::JSONB,

  secret BOOLEAN NOT NULL DEFAULT FALSE,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    workflow_execution_id,
    key
  )
);

CREATE INDEX idx_workflow_runtime_variables_execution_id
ON workflow_runtime_variables(workflow_execution_id);

-- =========================================================
-- Workflow Schedules
-- =========================================================

CREATE TABLE workflow_schedules (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT NOT NULL
    REFERENCES workflows(id)
    ON DELETE CASCADE,

  cron_expression TEXT NOT NULL,

  timezone TEXT NOT NULL DEFAULT 'UTC',

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  last_run_at TIMESTAMPTZ,

  next_run_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_workflow_schedules_workflow_id
ON workflow_schedules(workflow_id);

CREATE INDEX idx_workflow_schedules_enabled
ON workflow_schedules(enabled);

CREATE INDEX idx_workflow_schedules_next_run_at
ON workflow_schedules(next_run_at);

-- =========================================================
-- Workflow Queue
-- =========================================================

CREATE TABLE workflow_queue_jobs (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT NOT NULL
    REFERENCES workflows(id)
    ON DELETE CASCADE,

  workflow_execution_id TEXT
    REFERENCES workflow_executions(id)
    ON DELETE SET NULL,

  priority TEXT NOT NULL DEFAULT 'NORMAL',

  status TEXT NOT NULL DEFAULT 'PENDING',

  payload JSONB DEFAULT '{}'::JSONB,

  attempts INTEGER NOT NULL DEFAULT 0,

  max_attempts INTEGER NOT NULL DEFAULT 3,

  scheduled_at TIMESTAMPTZ,

  started_at TIMESTAMPTZ,

  completed_at TIMESTAMPTZ,

  failed_at TIMESTAMPTZ,

  error TEXT,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_workflow_queue_jobs_workflow_id
ON workflow_queue_jobs(workflow_id);

CREATE INDEX idx_workflow_queue_jobs_status
ON workflow_queue_jobs(status);

CREATE INDEX idx_workflow_queue_jobs_priority
ON workflow_queue_jobs(priority);

CREATE INDEX idx_workflow_queue_jobs_scheduled_at
ON workflow_queue_jobs(scheduled_at);

-- =========================================================
-- Workflow Webhooks
-- =========================================================

CREATE TABLE workflow_webhooks (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT NOT NULL
    REFERENCES workflows(id)
    ON DELETE CASCADE,

  name TEXT NOT NULL,

  path TEXT NOT NULL UNIQUE,

  method TEXT NOT NULL DEFAULT 'POST',

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  secret TEXT,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_workflow_webhooks_workflow_id
ON workflow_webhooks(workflow_id);

CREATE INDEX idx_workflow_webhooks_path
ON workflow_webhooks(path);

-- =========================================================
-- Workflow Events
-- =========================================================

CREATE TABLE workflow_events (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT
    REFERENCES workflows(id)
    ON DELETE CASCADE,

  workflow_execution_id TEXT
    REFERENCES workflow_executions(id)
    ON DELETE CASCADE,

  event_type TEXT NOT NULL,

  payload JSONB DEFAULT '{}'::JSONB,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_workflow_events_workflow_id
ON workflow_events(workflow_id);

CREATE INDEX idx_workflow_events_execution_id
ON workflow_events(workflow_execution_id);

CREATE INDEX idx_workflow_events_event_type
ON workflow_events(event_type);

CREATE INDEX idx_workflow_events_created_at
ON workflow_events(created_at DESC);

-- =========================================================
-- Workflow Locks
-- =========================================================

CREATE TABLE workflow_locks (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT NOT NULL
    REFERENCES workflows(id)
    ON DELETE CASCADE,

  locked_by TEXT NOT NULL,

  acquired_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  expires_at TIMESTAMPTZ NOT NULL,

  metadata JSONB DEFAULT '{}'::JSONB
);

CREATE INDEX idx_workflow_locks_workflow_id
ON workflow_locks(workflow_id);

CREATE INDEX idx_workflow_locks_expires_at
ON workflow_locks(expires_at);

-- =========================================================
-- Workflow Metrics
-- =========================================================

CREATE TABLE workflow_metrics (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_id TEXT NOT NULL
    REFERENCES workflows(id)
    ON DELETE CASCADE,

  total_executions BIGINT NOT NULL DEFAULT 0,

  successful_executions BIGINT NOT NULL DEFAULT 0,

  failed_executions BIGINT NOT NULL DEFAULT 0,

  cancelled_executions BIGINT NOT NULL DEFAULT 0,

  average_execution_time_ms INTEGER DEFAULT 0,

  average_step_time_ms INTEGER DEFAULT 0,

  last_execution_at TIMESTAMPTZ,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (workflow_id)
);

CREATE INDEX idx_workflow_metrics_workflow_id
ON workflow_metrics(workflow_id);

-- =========================================================
-- Workflow Artifacts
-- =========================================================

CREATE TABLE workflow_artifacts (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  workflow_execution_id TEXT NOT NULL
    REFERENCES workflow_executions(id)
    ON DELETE CASCADE,

  step_execution_id TEXT
    REFERENCES workflow_step_executions(id)
    ON DELETE SET NULL,

  type TEXT NOT NULL,

  name TEXT NOT NULL,

  mime_type TEXT,

  size BIGINT DEFAULT 0,

  storage_key TEXT NOT NULL,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_workflow_artifacts_execution_id
ON workflow_artifacts(workflow_execution_id);

CREATE INDEX idx_workflow_artifacts_step_execution_id
ON workflow_artifacts(step_execution_id);

CREATE INDEX idx_workflow_artifacts_type
ON workflow_artifacts(type);

-- =========================================================
-- Triggers
-- =========================================================

CREATE TRIGGER trg_workflow_templates_updated_at
BEFORE UPDATE ON workflow_templates
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_workflow_runtime_variables_updated_at
BEFORE UPDATE ON workflow_runtime_variables
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_workflow_schedules_updated_at
BEFORE UPDATE ON workflow_schedules
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_workflow_queue_jobs_updated_at
BEFORE UPDATE ON workflow_queue_jobs
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_workflow_webhooks_updated_at
BEFORE UPDATE ON workflow_webhooks
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_workflow_metrics_updated_at
BEFORE UPDATE ON workflow_metrics
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

-- =========================================================
-- Seed Default Workflow Templates
-- =========================================================

INSERT INTO workflow_templates (
  name,
  slug,
  category,
  description,
  workflow,
  public
)
VALUES (
  'Basic Deployment',
  'basic-deployment',
  'deployment',
  'Basic CI/CD deployment workflow',
  '{
    "version": "1.0.0",
    "trigger": {
      "type": "MANUAL",
      "enabled": true,
      "timezone": "UTC"
    },
    "variables": [],
    "steps": [],
    "parallel": false,
    "timeoutMs": 600000
  }'::JSONB,
  TRUE
);

-- =========================================================
-- Migration Complete
-- =========================================================