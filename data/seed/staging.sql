-- =========================================================
-- AutoCTO Staging Seed Data
-- =========================================================

-- =========================================================
-- Organizations
-- =========================================================

INSERT INTO organizations (
  id,
  name,
  slug,
  description
)
VALUES
(
  'org_staging_autocto',
  'AutoCTO Staging',
  'autocto-staging',
  'Staging environment organization'
),
(
  'org_partner',
  'Partner Sandbox',
  'partner-sandbox',
  'Partner integration testing tenant'
);

-- =========================================================
-- Users
-- =========================================================

INSERT INTO users (
  id,
  organization_id,
  email,
  name,
  role,
  password_hash
)
VALUES
(
  'staging_admin',
  'org_staging_autocto',
  'admin@staging.autocto.dev',
  'Staging Admin',
  'admin',
  '$2b$10$staginghash'
),
(
  'staging_ops',
  'org_staging_autocto',
  'ops@staging.autocto.dev',
  'Operations Engineer',
  'developer',
  '$2b$10$staginghash'
),
(
  'partner_user',
  'org_partner',
  'partner@sandbox.dev',
  'Partner User',
  'member',
  '$2b$10$partnerhash'
);

-- =========================================================
-- Organization Members
-- =========================================================

INSERT INTO organization_members (
  organization_id,
  user_id,
  role,
  joined_at
)
VALUES
(
  'org_staging_autocto',
  'staging_admin',
  'owner',
  NOW()
),
(
  'org_staging_autocto',
  'staging_ops',
  'developer',
  NOW()
),
(
  'org_partner',
  'partner_user',
  'member',
  NOW()
);

-- =========================================================
-- Projects
-- =========================================================

INSERT INTO projects (
  id,
  organization_id,
  owner_id,
  name,
  slug,
  description,
  repository_url,
  branch,
  status
)
VALUES
(
  'project_staging_platform',
  'org_staging_autocto',
  'staging_admin',
  'AutoCTO Platform Staging',
  'platform-staging',
  'Staging deployment of the AutoCTO platform',
  'https://github.com/gopal092003/autocto',
  'develop',
  'ACTIVE'
),
(
  'project_partner_api',
  'org_partner',
  'partner_user',
  'Partner API Automation',
  'partner-api',
  'Partner workflow automation sandbox',
  'https://github.com/example/partner-api',
  'staging',
  'ACTIVE'
);

-- =========================================================
-- Workflows
-- =========================================================

INSERT INTO workflows (
  id,
  project_id,
  created_by_id,
  name,
  description,
  version,
  status,
  definition
)
VALUES
(
  'workflow_staging_release',
  'project_staging_platform',
  'staging_admin',
  'Staging Release Pipeline',
  'Automated staging release workflow',
  '2.0.0',
  'ACTIVE',
  '{
    "version": "2.0.0",
    "trigger": {
      "type": "SCHEDULE",
      "enabled": true,
      "timezone": "UTC"
    },
    "variables": [
      {
        "key": "environment",
        "type": "string",
        "required": true,
        "defaultValue": "staging"
      }
    ],
    "steps": [
      {
        "id": "build",
        "name": "Build Application",
        "type": "SCRIPT",
        "enabled": true,
        "timeoutMs": 600000,
        "retryAttempts": 2,
        "retryDelayMs": 2000,
        "dependsOn": [],
        "configuration": {
          "script": "pnpm install && pnpm build"
        },
        "conditions": []
      },
      {
        "id": "integration_tests",
        "name": "Run Integration Tests",
        "type": "SCRIPT",
        "enabled": true,
        "timeoutMs": 900000,
        "retryAttempts": 2,
        "retryDelayMs": 5000,
        "dependsOn": ["build"],
        "configuration": {
          "script": "pnpm test:integration"
        },
        "conditions": []
      },
      {
        "id": "deploy_staging",
        "name": "Deploy To Staging",
        "type": "HTTP",
        "enabled": true,
        "timeoutMs": 300000,
        "retryAttempts": 3,
        "retryDelayMs": 3000,
        "dependsOn": ["integration_tests"],
        "configuration": {
          "method": "POST",
          "url": "https://staging.autocto.dev/deploy"
        },
        "conditions": []
      }
    ],
    "parallel": false,
    "timeoutMs": 1800000
  }'::JSONB
);

-- =========================================================
-- Workflow Schedules
-- =========================================================

INSERT INTO workflow_schedules (
  workflow_id,
  cron_expression,
  timezone,
  enabled
)
VALUES
(
  'workflow_staging_release',
  '0 */4 * * *',
  'UTC',
  TRUE
);

-- =========================================================
-- Agents
-- =========================================================

INSERT INTO agents (
  id,
  workflow_id,
  created_by_id,
  name,
  description,
  role,
  provider,
  model,
  status,
  configuration,
  tags
)
VALUES
(
  'agent_staging_qa',
  'workflow_staging_release',
  'staging_admin',
  'QA Validation Agent',
  'Automated QA and regression analysis',
  'qa',
  'openai',
  'gpt-4.1',
  'IDLE',
  '{
    "temperature": 0.1,
    "maxTokens": 8192,
    "streaming": true,
    "retries": 3,
    "timeoutMs": 45000
  }'::JSONB,
  ARRAY['qa', 'testing', 'staging']
),
(
  'agent_release_monitor',
  'workflow_staging_release',
  'staging_ops',
  'Release Monitor',
  'Monitors release health and deployment status',
  'monitoring',
  'google',
  'gemini-2.5-pro',
  'IDLE',
  '{
    "temperature": 0.2,
    "maxTokens": 4096,
    "streaming": true,
    "retries": 2,
    "timeoutMs": 30000
  }'::JSONB,
  ARRAY['monitoring', 'deployment']
);

-- =========================================================
-- Agent Tools
-- =========================================================

INSERT INTO agent_tools (
  agent_id,
  name,
  description,
  enabled,
  timeout_ms,
  permissions
)
VALUES
(
  'agent_staging_qa',
  'playwright_runner',
  'Execute browser integration tests',
  TRUE,
  120000,
  ARRAY['browser:execute']
),
(
  'agent_release_monitor',
  'metrics_query',
  'Query deployment metrics and telemetry',
  TRUE,
  30000,
  ARRAY['metrics:read']
);

-- =========================================================
-- Deployments
-- =========================================================

INSERT INTO deployments (
  id,
  project_id,
  created_by_id,
  environment,
  version,
  commit_sha,
  status,
  configuration
)
VALUES
(
  'deployment_staging_2026_001',
  'project_staging_platform',
  'staging_admin',
  'staging',
  'v2.0.0-rc1',
  'stagingabc123',
  'SUCCESS',
  '{
    "provider": "kubernetes",
    "strategy": "blue-green",
    "autoRollback": true,
    "region": "ap-south-1"
  }'::JSONB
);

-- =========================================================
-- API Keys
-- =========================================================

INSERT INTO api_keys (
  id,
  organization_id,
  created_by_id,
  name,
  key_hash,
  scopes
)
VALUES
(
  'apikey_staging',
  'org_staging_autocto',
  'staging_admin',
  'Staging API Key',
  'hashed_staging_key',
  ARRAY[
    'projects:read',
    'projects:write',
    'workflows:execute',
    'deployments:write',
    'agents:execute'
  ]
);

-- =========================================================
-- Tenant Settings
-- =========================================================

INSERT INTO tenant_settings (
  organization_id,
  default_role,
  enforce_sso,
  allow_public_workflows,
  max_projects,
  max_workflows,
  max_agents
)
VALUES
(
  'org_staging_autocto',
  'member',
  TRUE,
  FALSE,
  250,
  5000,
  1000
),
(
  'org_partner',
  'member',
  FALSE,
  TRUE,
  25,
  250,
  50
)
ON CONFLICT (
  organization_id
)
DO NOTHING;

-- =========================================================
-- Tenant Billing
-- =========================================================

INSERT INTO tenant_billing (
  organization_id,
  plan,
  status,
  billing_email
)
VALUES
(
  'org_staging_autocto',
  'enterprise',
  'active',
  'finance@staging.autocto.dev'
),
(
  'org_partner',
  'pro',
  'active',
  'billing@partner.dev'
)
ON CONFLICT (
  organization_id
)
DO NOTHING;

-- =========================================================
-- Workflow Metrics
-- =========================================================

INSERT INTO workflow_metrics (
  workflow_id,
  total_executions,
  successful_executions,
  failed_executions,
  cancelled_executions,
  average_execution_time_ms,
  average_step_time_ms
)
VALUES
(
  'workflow_staging_release',
  128,
  119,
  6,
  3,
  26450,
  8200
)
ON CONFLICT (
  workflow_id
)
DO NOTHING;

-- =========================================================
-- Agent Metrics
-- =========================================================

INSERT INTO agent_metrics (
  agent_id,
  executions_count,
  success_count,
  failure_count,
  average_latency_ms,
  total_tokens_used,
  estimated_total_cost
)
VALUES
(
  'agent_staging_qa',
  310,
  302,
  8,
  2800,
  2450000,
  128.440000
),
(
  'agent_release_monitor',
  212,
  207,
  5,
  1800,
  970000,
  44.730000
)
ON CONFLICT (
  agent_id
)
DO NOTHING;

-- =========================================================
-- Capability Assignment
-- =========================================================

INSERT INTO tenant_capabilities (
  organization_id,
  capability_id,
  enabled
)
SELECT
  'org_staging_autocto',
  id,
  TRUE
FROM capabilities;

INSERT INTO tenant_capabilities (
  organization_id,
  capability_id,
  enabled
)
SELECT
  'org_partner',
  id,
  CASE
    WHEN key IN (
      'workflow.execution',
      'agent.reasoning',
      'realtime.websocket'
    )
    THEN TRUE
    ELSE FALSE
  END
FROM capabilities;

-- =========================================================
-- Feature Flags
-- =========================================================

INSERT INTO tenant_feature_flags (
  organization_id,
  feature_flag_id,
  enabled
)
SELECT
  'org_staging_autocto',
  id,
  TRUE
FROM feature_flags;

-- =========================================================
-- Notifications
-- =========================================================

INSERT INTO notifications (
  user_id,
  type,
  title,
  message
)
VALUES
(
  'staging_admin',
  'deployment',
  'Staging Deployment Completed',
  'Blue-green deployment completed successfully in staging.'
),
(
  'staging_ops',
  'monitoring',
  'Latency Spike Detected',
  'Average workflow execution latency exceeded threshold.'
);

-- =========================================================
-- Audit Logs
-- =========================================================

INSERT INTO audit_logs (
  organization_id,
  user_id,
  action,
  resource_type,
  resource_id,
  severity,
  status,
  metadata
)
VALUES
(
  'org_staging_autocto',
  'staging_admin',
  'workflow.execute',
  'workflow',
  'workflow_staging_release',
  'INFO',
  'SUCCESS',
  '{"environment":"staging"}'::JSONB
),
(
  'org_staging_autocto',
  'staging_ops',
  'deployment.promote',
  'deployment',
  'deployment_staging_2026_001',
  'MEDIUM',
  'SUCCESS',
  '{"strategy":"blue-green"}'::JSONB
);

-- =========================================================
-- Cost Records
-- =========================================================

INSERT INTO cost_records (
  organization_id,
  project_id,
  provider,
  model,
  resource_type,
  input_tokens,
  output_tokens,
  estimated_cost
)
VALUES
(
  'org_staging_autocto',
  'project_staging_platform',
  'openai',
  'gpt-4.1',
  'agent_execution',
  54000,
  21000,
  1.170000
),
(
  'org_staging_autocto',
  'project_staging_platform',
  'google',
  'gemini-2.5-pro',
  'agent_execution',
  28000,
  17000,
  0.495000
);

-- =========================================================
-- Usage Aggregates
-- =========================================================

INSERT INTO usage_aggregates (
  organization_id,
  project_id,
  period,
  period_start,
  period_end,
  total_requests,
  total_workflow_executions,
  total_agent_executions,
  total_input_tokens,
  total_output_tokens,
  total_cost
)
VALUES
(
  'org_staging_autocto',
  'project_staging_platform',
  'monthly',
  DATE_TRUNC('month', NOW()),
  NOW(),
  84210,
  128,
  522,
  820000,
  410000,
  173.22
);

-- =========================================================
-- Seed Complete
-- =========================================================