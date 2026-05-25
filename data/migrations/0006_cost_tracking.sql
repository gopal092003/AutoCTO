-- =========================================================
-- AutoCTO Cost Tracking & Usage Analytics Migration
-- =========================================================

-- =========================================================
-- Provider Pricing
-- =========================================================

CREATE TABLE provider_pricing (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  provider TEXT NOT NULL,

  model TEXT NOT NULL,

  input_cost_per_1k NUMERIC(14, 8) NOT NULL,

  output_cost_per_1k NUMERIC(14, 8) NOT NULL,

  currency TEXT NOT NULL DEFAULT 'USD',

  effective_from TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    provider,
    model,
    effective_from
  )
);

CREATE INDEX idx_provider_pricing_provider
ON provider_pricing(provider);

CREATE INDEX idx_provider_pricing_model
ON provider_pricing(model);

-- =========================================================
-- Cost Records
-- =========================================================

CREATE TABLE cost_records (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  project_id TEXT
    REFERENCES projects(id)
    ON DELETE SET NULL,

  workflow_execution_id TEXT
    REFERENCES workflow_executions(id)
    ON DELETE SET NULL,

  agent_execution_id TEXT
    REFERENCES agent_executions(id)
    ON DELETE SET NULL,

  provider TEXT NOT NULL,

  model TEXT NOT NULL,

  resource_type TEXT NOT NULL,

  input_tokens INTEGER DEFAULT 0,

  output_tokens INTEGER DEFAULT 0,

  total_tokens INTEGER GENERATED ALWAYS AS (
    input_tokens + output_tokens
  ) STORED,

  estimated_cost NUMERIC(14, 6) NOT NULL DEFAULT 0,

  currency TEXT NOT NULL DEFAULT 'USD',

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_cost_records_organization_id
ON cost_records(organization_id);

CREATE INDEX idx_cost_records_project_id
ON cost_records(project_id);

CREATE INDEX idx_cost_records_provider
ON cost_records(provider);

CREATE INDEX idx_cost_records_model
ON cost_records(model);

CREATE INDEX idx_cost_records_created_at
ON cost_records(created_at DESC);

-- =========================================================
-- Usage Aggregates
-- =========================================================

CREATE TABLE usage_aggregates (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  project_id TEXT
    REFERENCES projects(id)
    ON DELETE CASCADE,

  period TEXT NOT NULL,

  period_start TIMESTAMPTZ NOT NULL,

  period_end TIMESTAMPTZ NOT NULL,

  total_requests BIGINT NOT NULL DEFAULT 0,

  total_workflow_executions BIGINT NOT NULL DEFAULT 0,

  total_agent_executions BIGINT NOT NULL DEFAULT 0,

  total_input_tokens BIGINT NOT NULL DEFAULT 0,

  total_output_tokens BIGINT NOT NULL DEFAULT 0,

  total_cost NUMERIC(14, 6) NOT NULL DEFAULT 0,

  currency TEXT NOT NULL DEFAULT 'USD',

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_usage_aggregates_organization_id
ON usage_aggregates(organization_id);

CREATE INDEX idx_usage_aggregates_project_id
ON usage_aggregates(project_id);

CREATE INDEX idx_usage_aggregates_period
ON usage_aggregates(period);

CREATE INDEX idx_usage_aggregates_period_start
ON usage_aggregates(period_start);

-- =========================================================
-- Budget Limits
-- =========================================================

CREATE TABLE budget_limits (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  project_id TEXT
    REFERENCES projects(id)
    ON DELETE CASCADE,

  monthly_budget NUMERIC(14, 2) NOT NULL,

  alert_threshold_percent INTEGER NOT NULL DEFAULT 80,

  hard_limit BOOLEAN NOT NULL DEFAULT FALSE,

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  currency TEXT NOT NULL DEFAULT 'USD',

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_budget_limits_organization_id
ON budget_limits(organization_id);

CREATE INDEX idx_budget_limits_project_id
ON budget_limits(project_id);

-- =========================================================
-- Budget Alerts
-- =========================================================

CREATE TABLE budget_alerts (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  budget_limit_id TEXT NOT NULL
    REFERENCES budget_limits(id)
    ON DELETE CASCADE,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  project_id TEXT
    REFERENCES projects(id)
    ON DELETE CASCADE,

  threshold_percent INTEGER NOT NULL,

  current_spend NUMERIC(14, 2) NOT NULL,

  budget_amount NUMERIC(14, 2) NOT NULL,

  acknowledged BOOLEAN NOT NULL DEFAULT FALSE,

  acknowledged_by_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  acknowledged_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_budget_alerts_budget_limit_id
ON budget_alerts(budget_limit_id);

CREATE INDEX idx_budget_alerts_organization_id
ON budget_alerts(organization_id);

CREATE INDEX idx_budget_alerts_acknowledged
ON budget_alerts(acknowledged);

-- =========================================================
-- Cost Forecasts
-- =========================================================

CREATE TABLE cost_forecasts (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  project_id TEXT
    REFERENCES projects(id)
    ON DELETE CASCADE,

  forecast_period TEXT NOT NULL,

  predicted_cost NUMERIC(14, 2) NOT NULL,

  confidence_score NUMERIC(5, 2),

  based_on_days INTEGER NOT NULL DEFAULT 30,

  metadata JSONB DEFAULT '{}'::JSONB,

  generated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_cost_forecasts_organization_id
ON cost_forecasts(organization_id);

CREATE INDEX idx_cost_forecasts_project_id
ON cost_forecasts(project_id);

-- =========================================================
-- Invoice Records
-- =========================================================

CREATE TABLE invoices (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  organization_id TEXT NOT NULL
    REFERENCES organizations(id)
    ON DELETE CASCADE,

  invoice_number TEXT NOT NULL UNIQUE,

  billing_period_start TIMESTAMPTZ NOT NULL,

  billing_period_end TIMESTAMPTZ NOT NULL,

  subtotal NUMERIC(14, 2) NOT NULL,

  tax NUMERIC(14, 2) NOT NULL DEFAULT 0,

  total NUMERIC(14, 2) NOT NULL,

  currency TEXT NOT NULL DEFAULT 'USD',

  status TEXT NOT NULL DEFAULT 'PENDING',

  issued_at TIMESTAMPTZ,

  paid_at TIMESTAMPTZ,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_invoices_organization_id
ON invoices(organization_id);

CREATE INDEX idx_invoices_status
ON invoices(status);

CREATE INDEX idx_invoices_invoice_number
ON invoices(invoice_number);

-- =========================================================
-- Invoice Line Items
-- =========================================================

CREATE TABLE invoice_line_items (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  invoice_id TEXT NOT NULL
    REFERENCES invoices(id)
    ON DELETE CASCADE,

  description TEXT NOT NULL,

  quantity NUMERIC(14, 4) NOT NULL DEFAULT 1,

  unit_price NUMERIC(14, 6) NOT NULL,

  total NUMERIC(14, 2) NOT NULL,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_invoice_line_items_invoice_id
ON invoice_line_items(invoice_id);

-- =========================================================
-- Materialized Usage Summary
-- =========================================================

CREATE MATERIALIZED VIEW usage_summary AS
SELECT
  organization_id,

  DATE_TRUNC(
    'month',
    created_at
  ) AS month,

  provider,

  model,

  COUNT(*) AS executions,

  SUM(input_tokens) AS total_input_tokens,

  SUM(output_tokens) AS total_output_tokens,

  SUM(estimated_cost) AS total_cost
FROM cost_records
GROUP BY
  organization_id,
  DATE_TRUNC(
    'month',
    created_at
  ),
  provider,
  model;

CREATE INDEX idx_usage_summary_org_month
ON usage_summary(
  organization_id,
  month
);

-- =========================================================
-- Triggers
-- =========================================================

CREATE TRIGGER trg_usage_aggregates_updated_at
BEFORE UPDATE ON usage_aggregates
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_budget_limits_updated_at
BEFORE UPDATE ON budget_limits
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

-- =========================================================
-- Seed Default Pricing
-- =========================================================

INSERT INTO provider_pricing (
  provider,
  model,
  input_cost_per_1k,
  output_cost_per_1k
)
VALUES
(
  'openai',
  'gpt-4o',
  0.0050,
  0.0150
),
(
  'openai',
  'gpt-4.1',
  0.0100,
  0.0300
),
(
  'anthropic',
  'claude-3-7-sonnet',
  0.0030,
  0.0150
),
(
  'google',
  'gemini-2.5-pro',
  0.0025,
  0.0100
);

-- =========================================================
-- Migration Complete
-- =========================================================