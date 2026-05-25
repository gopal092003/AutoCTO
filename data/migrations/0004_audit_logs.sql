-- =========================================================
-- AutoCTO Audit Logs & Compliance Migration
-- =========================================================

-- =========================================================
-- Audit Log Categories
-- =========================================================

CREATE TABLE audit_log_categories (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  key TEXT NOT NULL UNIQUE,

  name TEXT NOT NULL,

  description TEXT,

  severity TEXT NOT NULL DEFAULT 'INFO',

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_log_categories_key
ON audit_log_categories(key);

-- =========================================================
-- Extended Audit Logs
-- =========================================================

ALTER TABLE audit_logs
ADD COLUMN category_id TEXT
REFERENCES audit_log_categories(id)
ON DELETE SET NULL;

ALTER TABLE audit_logs
ADD COLUMN status TEXT NOT NULL DEFAULT 'SUCCESS';

ALTER TABLE audit_logs
ADD COLUMN request_id TEXT;

ALTER TABLE audit_logs
ADD COLUMN trace_id TEXT;

ALTER TABLE audit_logs
ADD COLUMN session_id TEXT;

ALTER TABLE audit_logs
ADD COLUMN resource_name TEXT;

ALTER TABLE audit_logs
ADD COLUMN changes JSONB DEFAULT '{}'::JSONB;

ALTER TABLE audit_logs
ADD COLUMN tags TEXT[] DEFAULT ARRAY[]::TEXT[];

ALTER TABLE audit_logs
ADD COLUMN severity TEXT NOT NULL DEFAULT 'INFO';

ALTER TABLE audit_logs
ADD COLUMN occurred_at TIMESTAMPTZ NOT NULL DEFAULT NOW();

CREATE INDEX idx_audit_logs_category_id
ON audit_logs(category_id);

CREATE INDEX idx_audit_logs_status
ON audit_logs(status);

CREATE INDEX idx_audit_logs_request_id
ON audit_logs(request_id);

CREATE INDEX idx_audit_logs_trace_id
ON audit_logs(trace_id);

CREATE INDEX idx_audit_logs_occurred_at
ON audit_logs(occurred_at DESC);

CREATE INDEX idx_audit_logs_severity
ON audit_logs(severity);

CREATE INDEX idx_audit_logs_tags
ON audit_logs
USING GIN(tags);

CREATE INDEX idx_audit_logs_changes
ON audit_logs
USING GIN(changes);

-- =========================================================
-- Security Events
-- =========================================================

CREATE TABLE security_events (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE SET NULL,

  user_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  audit_log_id TEXT
    REFERENCES audit_logs(id)
    ON DELETE SET NULL,

  type TEXT NOT NULL,

  severity TEXT NOT NULL DEFAULT 'MEDIUM',

  source TEXT NOT NULL,

  description TEXT,

  ip_address TEXT,

  user_agent TEXT,

  resolved BOOLEAN NOT NULL DEFAULT FALSE,

  resolved_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  resolved_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_security_events_organization_id
ON security_events(organization_id);

CREATE INDEX idx_security_events_user_id
ON security_events(user_id);

CREATE INDEX idx_security_events_type
ON security_events(type);

CREATE INDEX idx_security_events_severity
ON security_events(severity);

CREATE INDEX idx_security_events_resolved
ON security_events(resolved);

CREATE INDEX idx_security_events_created_at
ON security_events(created_at DESC);

-- =========================================================
-- Compliance Reports
-- =========================================================

CREATE TABLE compliance_reports (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  generated_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  type TEXT NOT NULL,

  period_start TIMESTAMPTZ NOT NULL,

  period_end TIMESTAMPTZ NOT NULL,

  status TEXT NOT NULL DEFAULT 'PENDING',

  summary JSONB DEFAULT '{}'::JSONB,

  storage_key TEXT,

  generated_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_compliance_reports_organization_id
ON compliance_reports(organization_id);

CREATE INDEX idx_compliance_reports_type
ON compliance_reports(type);

CREATE INDEX idx_compliance_reports_status
ON compliance_reports(status);

CREATE INDEX idx_compliance_reports_generated_at
ON compliance_reports(generated_at DESC);

-- =========================================================
-- Audit Log Exports
-- =========================================================

CREATE TABLE audit_log_exports (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  requested_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  format TEXT NOT NULL DEFAULT 'json',

  filters JSONB DEFAULT '{}'::JSONB,

  status TEXT NOT NULL DEFAULT 'PENDING',

  storage_key TEXT,

  expires_at TIMESTAMPTZ,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  completed_at TIMESTAMPTZ
);

CREATE INDEX idx_audit_log_exports_organization_id
ON audit_log_exports(organization_id);

CREATE INDEX idx_audit_log_exports_status
ON audit_log_exports(status);

-- =========================================================
-- API Access Logs
-- =========================================================

CREATE TABLE api_access_logs (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  api_key_id TEXT
    REFERENCES api_keys(id)
    ON DELETE SET NULL,

  user_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE SET NULL,

  method TEXT NOT NULL,

  endpoint TEXT NOT NULL,

  status_code INTEGER NOT NULL,

  latency_ms INTEGER DEFAULT 0,

  ip_address TEXT,

  user_agent TEXT,

  request_size BIGINT DEFAULT 0,

  response_size BIGINT DEFAULT 0,

  request_id TEXT,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_api_access_logs_api_key_id
ON api_access_logs(api_key_id);

CREATE INDEX idx_api_access_logs_user_id
ON api_access_logs(user_id);

CREATE INDEX idx_api_access_logs_endpoint
ON api_access_logs(endpoint);

CREATE INDEX idx_api_access_logs_status_code
ON api_access_logs(status_code);

CREATE INDEX idx_api_access_logs_created_at
ON api_access_logs(created_at DESC);

-- =========================================================
-- Retention Policies
-- =========================================================

CREATE TABLE retention_policies (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  resource_type TEXT NOT NULL,

  retention_days INTEGER NOT NULL,

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    organization_id,
    resource_type
  )
);

CREATE INDEX idx_retention_policies_organization_id
ON retention_policies(organization_id);

CREATE INDEX idx_retention_policies_resource_type
ON retention_policies(resource_type);

-- =========================================================
-- Audit Views
-- =========================================================

CREATE VIEW audit_log_summary AS
SELECT
  organization_id,

  severity,

  status,

  COUNT(*) AS total,

  DATE_TRUNC(
    'day',
    occurred_at
  ) AS day
FROM audit_logs
GROUP BY
  organization_id,
  severity,
  status,
  DATE_TRUNC(
    'day',
    occurred_at
  );

-- =========================================================
-- Triggers
-- =========================================================

CREATE TRIGGER trg_compliance_reports_updated_at
BEFORE UPDATE ON compliance_reports
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_retention_policies_updated_at
BEFORE UPDATE ON retention_policies
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

-- =========================================================
-- Seed Audit Categories
-- =========================================================

INSERT INTO audit_log_categories (
  key,
  name,
  description,
  severity
)
VALUES
(
  'authentication',
  'Authentication',
  'User authentication and authorization events',
  'INFO'
),
(
  'security',
  'Security',
  'Security-related actions and detections',
  'HIGH'
),
(
  'workflow',
  'Workflow',
  'Workflow lifecycle and execution events',
  'INFO'
),
(
  'deployment',
  'Deployment',
  'Deployment and infrastructure changes',
  'MEDIUM'
),
(
  'api',
  'API Access',
  'API requests and integrations',
  'INFO'
),
(
  'compliance',
  'Compliance',
  'Compliance and governance events',
  'HIGH'
);

-- =========================================================
-- Default Retention Policies
-- =========================================================

INSERT INTO retention_policies (
  organization_id,
  resource_type,
  retention_days
)
SELECT
  id,
  'audit_logs',
  365
FROM organizations;

INSERT INTO retention_policies (
  organization_id,
  resource_type,
  retention_days
)
SELECT
  id,
  'security_events',
  730
FROM organizations;

-- =========================================================
-- Migration Complete
-- =========================================================