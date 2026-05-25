export const GOVERNANCE_MODE =
  "audit-safe";

export const RUNTIME_MODE =
  "deterministic-orchestration";

export const thresholds = {
  http_req_failed: [
    "rate<0.01",
  ],

  http_req_duration: [
    "p(95)<2000",

    "p(99)<5000",
  ],

  checks: [
    "rate>0.99",
  ],

  iterations: [
    "count>100",
  ],

  vus: [
    "value<500",
  ],

  workflow_latency: [
    "avg<1500",

    "p(90)<2500",

    "p(95)<3000",

    "p(99)<5000",
  ],

  auth_latency: [
    "avg<500",

    "p(90)<800",

    "p(95)<1000",

    "p(99)<2000",
  ],

  deployment_latency: [
    "avg<2500",

    "p(90)<4000",

    "p(95)<5000",

    "p(99)<8000",
  ],

  sandbox_latency: [
    "avg<2000",

    "p(90)<3000",

    "p(95)<4000",

    "p(99)<7000",
  ],

  memory_latency: [
    "avg<1200",

    "p(90)<1800",

    "p(95)<2500",

    "p(99)<4000",
  ],

  policy_latency: [
    "avg<800",

    "p(90)<1200",

    "p(95)<1500",

    "p(99)<3000",
  ],

  cost_latency: [
    "avg<1000",

    "p(90)<1500",

    "p(95)<2000",

    "p(99)<3500",
  ],

  tenant_latency: [
    "avg<1000",

    "p(90)<1500",

    "p(95)<2000",

    "p(99)<3500",
  ],

  websocket_connecting: [
    "p(95)<1000",
  ],

  websocket_session_duration: [
    "avg>10000",
  ],

  grpc_req_duration: [
    "p(95)<2000",
  ],

  api_gateway_latency: [
    "p(95)<1200",
  ],

  orchestration_latency: [
    "p(95)<2500",
  ],

  ai_inference_latency: [
    "p(95)<6000",
  ],

  database_query_latency: [
    "p(95)<750",
  ],

  cache_hit_ratio: [
    "rate>0.90",
  ],

  error_budget_burn: [
    "rate<0.05",
  ],

  cpu_usage: [
    "value<0.85",
  ],

  memory_usage: [
    "value<0.85",
  ],

  pod_restart_rate: [
    "rate<0.01",
  ],

  trace_export_failures: [
    "rate<0.001",
  ],

  audit_log_failures: [
    "rate==0",
  ],

  governance_policy_failures: [
    "rate<0.01",
  ],

  runtime_validation_failures: [
    "rate<0.01",
  ],

  cross_tenant_access_attempts: [
    "count==0",
  ],

  privileged_execution_attempts: [
    "count==0",
  ],

  mutable_image_deployments: [
    "count==0",
  ],

  deterministic_response_variance: [
    "value==0",
  ],
};

export const abortOnFailThresholds = {
  http_req_failed: {
    threshold:
      "rate>0.05",

    abortOnFail:
      true,

    delayAbortEval:
      "30s",
  },

  governance_policy_failures: {
    threshold:
      "rate>0.10",

    abortOnFail:
      true,

    delayAbortEval:
      "15s",
  },

  privileged_execution_attempts: {
    threshold:
      "count>0",

    abortOnFail:
      true,

    delayAbortEval:
      "5s",
  },

  cross_tenant_access_attempts: {
    threshold:
      "count>0",

    abortOnFail:
      true,

    delayAbortEval:
      "5s",
  },

  audit_log_failures: {
    threshold:
      "rate>0",

    abortOnFail:
      true,

    delayAbortEval:
      "10s",
  },
};

export const serviceLevelObjectives = {
  availability: {
    target:
      99.95,

    measurement:
      "30d",
  },

  latency: {
    apiGatewayP95:
      1200,

    orchestrationP95:
      2500,

    sandboxP95:
      4000,

    aiInferenceP95:
      6000,
  },

  reliability: {
    errorRate:
      0.01,

    retrySuccessRate:
      0.95,
  },

  governance: {
    policyCompliance:
      1.0,

    privilegedExecutionRate:
      0,

    immutableDeploymentRate:
      1.0,
  },

  auditability: {
    auditLogCoverage:
      1.0,

    traceCoverage:
      0.99,
  },
};

export function buildGovernedThresholds(
  overrides = {},
) {
  return {
    ...thresholds,

    ...overrides,
  };
}

export function buildAbortPolicies(
  overrides = {},
) {
  return {
    ...abortOnFailThresholds,

    ...overrides,
  };
}

export function createGovernedTags(
  additionalTags = {},
) {
  return {
    runtime:
      RUNTIME_MODE,

    governance:
      GOVERNANCE_MODE,

    deterministic:
      "true",

    audit_safe:
      "true",

    ...additionalTags,
  };
}

export default {
  thresholds,

  abortOnFailThresholds,

  serviceLevelObjectives,

  buildGovernedThresholds,

  buildAbortPolicies,

  createGovernedTags,
};