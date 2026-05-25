#!/usr/bin/env bash

###############################################################################
# AUTOCTO PLATFORM SEED FRAMEWORK
# Enterprise Governance-First Data Seeding System
###############################################################################

set -Eeuo pipefail

###############################################################################
# GLOBAL CONFIGURATION
###############################################################################

readonly PLATFORM_NAME="autocto"

readonly PLATFORM_NAMESPACE="autocto"

readonly DEFAULT_ENVIRONMENT="${ENVIRONMENT:-dev}"

readonly DEFAULT_RUNTIME_CLASS="autocto-governance-runtime"

readonly SEED_VERSION="1.0.0"

readonly AUDIT_LOG_FILE="/var/log/autocto/seed-audit.log"

readonly LOCK_FILE="/tmp/autocto-seed.lock"

readonly TIMESTAMP="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

###############################################################################
# COLORS
###############################################################################

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

###############################################################################
# LOGGING
###############################################################################

log() {
  local level="$1"
  local message="$2"

  printf "[%s] [%s] %b%s%b\n" \
    "${TIMESTAMP}" \
    "${level}" \
    "${BLUE}" \
    "${message}" \
    "${NC}"
}

success() {
  local message="$1"

  printf "[%s] [%bSUCCESS%b] %s\n" \
    "${TIMESTAMP}" \
    "${GREEN}" \
    "${NC}" \
    "${message}"
}

warn() {
  local message="$1"

  printf "[%s] [%bWARN%b] %s\n" \
    "${TIMESTAMP}" \
    "${YELLOW}" \
    "${NC}" \
    "${message}"
}

error() {
  local message="$1"

  printf "[%s] [%bERROR%b] %s\n" \
    "${TIMESTAMP}" \
    "${RED}" \
    "${NC}" \
    "${message}"
}

audit_log() {
  local event="$1"
  local target="$2"
  local status="$3"

  mkdir -p "$(dirname "${AUDIT_LOG_FILE}")"

  printf "%s | event=%s | target=%s | status=%s\n" \
    "${TIMESTAMP}" \
    "${event}" \
    "${target}" \
    "${status}" >> "${AUDIT_LOG_FILE}"
}

###############################################################################
# LOCKING
###############################################################################

acquire_lock() {
  if [[ -f "${LOCK_FILE}" ]]; then
    error "Seed lock already exists: ${LOCK_FILE}"
    exit 1
  fi

  touch "${LOCK_FILE}"

  trap release_lock EXIT
}

release_lock() {
  rm -f "${LOCK_FILE}"
}

###############################################################################
# VALIDATION
###############################################################################

validate_dependencies() {
  log "INFO" "Validating dependencies"

  local dependencies=(
    kubectl
    jq
    yq
    psql
    curl
    openssl
    base64
  )

  for dependency in "${dependencies[@]}"; do
    if ! command -v "${dependency}" >/dev/null 2>&1; then
      error "Missing dependency: ${dependency}"
      exit 1
    fi
  done

  success "Dependencies validated"
}

validate_environment() {
  log "INFO" "Validating environment"

  case "${DEFAULT_ENVIRONMENT}" in
    dev|staging|production)
      ;;
    *)
      error "Invalid environment: ${DEFAULT_ENVIRONMENT}"
      exit 1
      ;;
  esac

  success "Environment validated"
}

validate_runtime_class() {
  log "INFO" "Validating runtime class"

  kubectl get runtimeclass "${DEFAULT_RUNTIME_CLASS}" >/dev/null 2>&1 || {
    error "RuntimeClass not found: ${DEFAULT_RUNTIME_CLASS}"
    exit 1
  }

  success "RuntimeClass validated"
}

###############################################################################
# DATABASE CONFIGURATION
###############################################################################

load_database_configuration() {
  log "INFO" "Loading database configuration"

  export DATABASE_URL="$(
    kubectl get secret orchestration-engine-secrets \
      -n "${PLATFORM_NAMESPACE}" \
      -o jsonpath='{.data.DATABASE_URL}' | base64 --decode
  )"

  success "Database configuration loaded"
}

###############################################################################
# DATABASE HEALTH
###############################################################################

validate_database_health() {
  log "INFO" "Validating database health"

  psql "${DATABASE_URL}" \
    -c "SELECT 1;" >/dev/null

  success "Database health validated"
}

###############################################################################
# TENANT SEEDING
###############################################################################

seed_default_tenants() {
  log "INFO" "Seeding default tenants"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO tenants (
  id,
  name,
  slug,
  governance_mode,
  runtime_class,
  created_at
)
VALUES
  (
    gen_random_uuid(),
    'AutoCTO Internal',
    'autocto-internal',
    'audit-safe',
    '${DEFAULT_RUNTIME_CLASS}',
    NOW()
  ),
  (
    gen_random_uuid(),
    'Platform Operations',
    'platform-operations',
    'audit-safe',
    '${DEFAULT_RUNTIME_CLASS}',
    NOW()
  )
ON CONFLICT (slug) DO NOTHING;
EOF

  audit_log \
    "seed-tenants" \
    "default-tenants" \
    "success"

  success "Default tenants seeded"
}

###############################################################################
# USER SEEDING
###############################################################################

seed_default_users() {
  log "INFO" "Seeding default users"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO users (
  id,
  email,
  full_name,
  role,
  governance_approved,
  created_at
)
VALUES
  (
    gen_random_uuid(),
    'admin@autocto.ai',
    'AutoCTO Platform Administrator',
    'platform-admin',
    true,
    NOW()
  ),
  (
    gen_random_uuid(),
    'security@autocto.ai',
    'AutoCTO Security Operations',
    'security-admin',
    true,
    NOW()
  ),
  (
    gen_random_uuid(),
    'audit@autocto.ai',
    'AutoCTO Audit Service',
    'audit-admin',
    true,
    NOW()
  )
ON CONFLICT (email) DO NOTHING;
EOF

  audit_log \
    "seed-users" \
    "default-users" \
    "success"

  success "Default users seeded"
}

###############################################################################
# FEATURE FLAG SEEDING
###############################################################################

seed_feature_flags() {
  log "INFO" "Seeding feature flags"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO feature_flags (
  id,
  flag_key,
  enabled,
  environment,
  governance_mode,
  created_at
)
VALUES
  (
    gen_random_uuid(),
    'governance.audit-safe-enforcement',
    true,
    '${DEFAULT_ENVIRONMENT}',
    'audit-safe',
    NOW()
  ),
  (
    gen_random_uuid(),
    'security.runtime-sandboxing',
    true,
    '${DEFAULT_ENVIRONMENT}',
    'audit-safe',
    NOW()
  ),
  (
    gen_random_uuid(),
    'deployment.auto-rollback',
    true,
    '${DEFAULT_ENVIRONMENT}',
    'audit-safe',
    NOW()
  ),
  (
    gen_random_uuid(),
    'observability.distributed-tracing',
    true,
    '${DEFAULT_ENVIRONMENT}',
    'audit-safe',
    NOW()
  )
ON CONFLICT (flag_key) DO NOTHING;
EOF

  audit_log \
    "seed-feature-flags" \
    "platform-flags" \
    "success"

  success "Feature flags seeded"
}

###############################################################################
# AI MODEL CONFIGURATION
###############################################################################

seed_ai_models() {
  log "INFO" "Seeding AI model configuration"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO ai_models (
  id,
  provider,
  model_name,
  default_model,
  enabled,
  governance_approved,
  created_at
)
VALUES
  (
    gen_random_uuid(),
    'openai',
    'gpt-5.5',
    true,
    true,
    true,
    NOW()
  ),
  (
    gen_random_uuid(),
    'anthropic',
    'claude-opus',
    false,
    true,
    true,
    NOW()
  ),
  (
    gen_random_uuid(),
    'google-ai',
    'gemini-2.5-pro',
    false,
    true,
    true,
    NOW()
  )
ON CONFLICT (provider, model_name) DO NOTHING;
EOF

  audit_log \
    "seed-ai-models" \
    "ai-model-configurations" \
    "success"

  success "AI models seeded"
}

###############################################################################
# POLICY SEEDING
###############################################################################

seed_governance_policies() {
  log "INFO" "Seeding governance policies"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO governance_policies (
  id,
  policy_name,
  policy_type,
  enforcement_mode,
  runtime_class,
  enabled,
  created_at
)
VALUES
  (
    gen_random_uuid(),
    'deny-latest-tags',
    'security',
    'enforce',
    '${DEFAULT_RUNTIME_CLASS}',
    true,
    NOW()
  ),
  (
    gen_random_uuid(),
    'require-runtime-class',
    'governance',
    'enforce',
    '${DEFAULT_RUNTIME_CLASS}',
    true,
    NOW()
  ),
  (
    gen_random_uuid(),
    'network-policy-required',
    'security',
    'enforce',
    '${DEFAULT_RUNTIME_CLASS}',
    true,
    NOW()
  )
ON CONFLICT (policy_name) DO NOTHING;
EOF

  audit_log \
    "seed-policies" \
    "governance-policies" \
    "success"

  success "Governance policies seeded"
}

###############################################################################
# OBSERVABILITY SEEDING
###############################################################################

seed_observability_configuration() {
  log "INFO" "Seeding observability configuration"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO observability_configs (
  id,
  config_name,
  metrics_enabled,
  tracing_enabled,
  logging_enabled,
  slo_enabled,
  created_at
)
VALUES
  (
    gen_random_uuid(),
    'default-observability',
    true,
    true,
    true,
    true,
    NOW()
  )
ON CONFLICT (config_name) DO NOTHING;
EOF

  audit_log \
    "seed-observability" \
    "observability-config" \
    "success"

  success "Observability configuration seeded"
}

###############################################################################
# SECRET REFERENCE SEEDING
###############################################################################

seed_secret_references() {
  log "INFO" "Seeding secret references"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO secret_references (
  id,
  secret_name,
  secret_provider,
  rotation_enabled,
  governance_mode,
  created_at
)
VALUES
  (
    gen_random_uuid(),
    'ai-router-provider-secrets',
    'vault',
    true,
    'audit-safe',
    NOW()
  ),
  (
    gen_random_uuid(),
    'orchestration-engine-secrets',
    'vault',
    true,
    'audit-safe',
    NOW()
  ),
  (
    gen_random_uuid(),
    'workflow-engine-secrets',
    'vault',
    true,
    'audit-safe',
    NOW()
  )
ON CONFLICT (secret_name) DO NOTHING;
EOF

  audit_log \
    "seed-secret-references" \
    "vault-secret-references" \
    "success"

  success "Secret references seeded"
}

###############################################################################
# SAMPLE PROJECTS
###############################################################################

seed_sample_projects() {
  if [[ "${DEFAULT_ENVIRONMENT}" == "production" ]]; then
    warn "Skipping sample project seeding in production"
    return
  fi

  log "INFO" "Seeding sample projects"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO projects (
  id,
  project_name,
  project_slug,
  orchestration_mode,
  governance_mode,
  created_at
)
VALUES
  (
    gen_random_uuid(),
    'Enterprise AI Governance',
    'enterprise-ai-governance',
    'deterministic',
    'audit-safe',
    NOW()
  ),
  (
    gen_random_uuid(),
    'Autonomous Deployment Orchestration',
    'autonomous-deployment-orchestration',
    'deterministic',
    'audit-safe',
    NOW()
  )
ON CONFLICT (project_slug) DO NOTHING;
EOF

  audit_log \
    "seed-projects" \
    "sample-projects" \
    "success"

  success "Sample projects seeded"
}

###############################################################################
# KUBERNETES CONFIGURATION SEEDING
###############################################################################

seed_kubernetes_configmaps() {
  log "INFO" "Seeding Kubernetes ConfigMaps"

  kubectl create configmap autocto-runtime-seed \
    -n "${PLATFORM_NAMESPACE}" \
    --from-literal=runtime=deterministic-orchestration \
    --from-literal=governance=audit-safe \
    --from-literal=environment="${DEFAULT_ENVIRONMENT}" \
    --dry-run=client \
    -o yaml | kubectl apply -f -

  audit_log \
    "seed-configmaps" \
    "runtime-configmaps" \
    "success"

  success "Kubernetes ConfigMaps seeded"
}

###############################################################################
# HEALTH VALIDATION
###############################################################################

validate_seed_integrity() {
  log "INFO" "Validating seed integrity"

  psql "${DATABASE_URL}" \
    -c "SELECT COUNT(*) FROM tenants;" >/dev/null

  psql "${DATABASE_URL}" \
    -c "SELECT COUNT(*) FROM users;" >/dev/null

  psql "${DATABASE_URL}" \
    -c "SELECT COUNT(*) FROM feature_flags;" >/dev/null

  success "Seed integrity validated"
}

###############################################################################
# GOVERNANCE VALIDATION
###############################################################################

validate_governance_controls() {
  log "INFO" "Validating governance controls"

  kubectl get networkpolicies -n "${PLATFORM_NAMESPACE}"

  kubectl get constraints || true

  kubectl get pods \
    -n "${PLATFORM_NAMESPACE}" \
    -o jsonpath='{.items[*].spec.runtimeClassName}' \
    | grep -q "${DEFAULT_RUNTIME_CLASS}" || {
      error "RuntimeClass governance validation failed"
      exit 1
    }

  success "Governance controls validated"
}

###############################################################################
# SUMMARY
###############################################################################

print_summary() {
  cat <<EOF

###############################################################################
# AUTOCTO SEEDING COMPLETE
###############################################################################

Platform:
  ${PLATFORM_NAME}

Environment:
  ${DEFAULT_ENVIRONMENT}

Runtime:
  deterministic-orchestration

Governance:
  audit-safe

RuntimeClass:
  ${DEFAULT_RUNTIME_CLASS}

Seed Version:
  ${SEED_VERSION}

Timestamp:
  ${TIMESTAMP}

###############################################################################

EOF
}

###############################################################################
# MAIN
###############################################################################

main() {
  log "INFO" "Starting AutoCTO seed framework"

  acquire_lock

  validate_dependencies

  validate_environment

  validate_runtime_class

  validate_governance_controls

  load_database_configuration

  validate_database_health

  seed_default_tenants

  seed_default_users

  seed_feature_flags

  seed_ai_models

  seed_governance_policies

  seed_observability_configuration

  seed_secret_references

  seed_sample_projects

  seed_kubernetes_configmaps

  validate_seed_integrity

  print_summary

  audit_log \
    "seed-framework" \
    "${DEFAULT_ENVIRONMENT}" \
    "success"

  success "AutoCTO seed framework completed successfully"
}

###############################################################################
# EXECUTION
###############################################################################

main "$@"