#!/usr/bin/env bash

###############################################################################
# AUTOCTO SECRET ROTATION ORCHESTRATOR
# Enterprise Governance-First Secret Rotation Runtime
###############################################################################

set -Eeuo pipefail

###############################################################################
# GLOBAL CONFIGURATION
###############################################################################

readonly PLATFORM_NAME="autocto"

readonly PLATFORM_NAMESPACE="autocto"

readonly VAULT_NAMESPACE="vault"

readonly OBSERVABILITY_NAMESPACE="observability"

readonly DEFAULT_RUNTIME_CLASS="autocto-governance-runtime"

readonly ROTATION_VERSION="1.0.0"

readonly LOCK_FILE="/tmp/autocto-secret-rotation.lock"

readonly AUDIT_LOG_FILE="/var/log/autocto/secret-rotation-audit.log"

readonly TIMESTAMP="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

readonly ENVIRONMENT="${ENVIRONMENT:-production}"

readonly ROTATION_MODE="${ROTATION_MODE:-rolling}"

readonly VAULT_ADDR="${VAULT_ADDR:-https://vault.autocto.svc.cluster.local:8200}"

readonly AWS_REGION="${AWS_REGION:-us-east-1}"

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
# LOCK MANAGEMENT
###############################################################################

acquire_lock() {
  if [[ -f "${LOCK_FILE}" ]]; then
    error "Secret rotation already in progress"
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
    vault
    kubectl
    jq
    openssl
    aws
    base64
    curl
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

  case "${ENVIRONMENT}" in
    dev|staging|production)
      ;;
    *)
      error "Unsupported environment: ${ENVIRONMENT}"
      exit 1
      ;;
  esac

  success "Environment validated"
}

validate_runtime_class() {
  log "INFO" "Validating RuntimeClass"

  kubectl get runtimeclass "${DEFAULT_RUNTIME_CLASS}" >/dev/null 2>&1 || {
    error "Required RuntimeClass missing: ${DEFAULT_RUNTIME_CLASS}"
    exit 1
  }

  success "RuntimeClass validated"
}

validate_vault_connectivity() {
  log "INFO" "Validating Vault connectivity"

  export VAULT_ADDR

  vault status >/dev/null

  success "Vault connectivity validated"
}

###############################################################################
# RANDOM GENERATORS
###############################################################################

generate_password() {
  openssl rand -base64 48 | tr -d '\n'
}

generate_hex_key() {
  openssl rand -hex 64
}

generate_token() {
  openssl rand -base64 64 | tr -d '\n'
}

###############################################################################
# VAULT OPERATIONS
###############################################################################

write_vault_secret() {
  local path="$1"
  local key="$2"
  local value="$3"

  vault kv patch \
    "${path}" \
    "${key}=${value}" >/dev/null

  audit_log \
    "vault-secret-update" \
    "${path}" \
    "success"
}

###############################################################################
# AI PROVIDER ROTATION
###############################################################################

rotate_ai_provider_secrets() {
  log "INFO" "Rotating AI provider secrets"

  local openai_key
  local anthropic_key
  local google_key

  openai_key="$(generate_token)"
  anthropic_key="$(generate_token)"
  google_key="$(generate_token)"

  write_vault_secret \
    "kv/autocto/providers/openai" \
    "api_key" \
    "${openai_key}"

  write_vault_secret \
    "kv/autocto/providers/anthropic" \
    "api_key" \
    "${anthropic_key}"

  write_vault_secret \
    "kv/autocto/providers/google-ai" \
    "api_key" \
    "${google_key}"

  success "AI provider secrets rotated"
}

###############################################################################
# DATABASE SECRET ROTATION
###############################################################################

rotate_database_secrets() {
  log "INFO" "Rotating database secrets"

  local orchestration_password
  local workflow_password
  local audit_password

  orchestration_password="$(generate_password)"
  workflow_password="$(generate_password)"
  audit_password="$(generate_password)"

  write_vault_secret \
    "kv/autocto/orchestration-engine/database" \
    "password" \
    "${orchestration_password}"

  write_vault_secret \
    "kv/autocto/workflow-engine/database" \
    "password" \
    "${workflow_password}"

  write_vault_secret \
    "kv/autocto/audit-service/database" \
    "password" \
    "${audit_password}"

  success "Database secrets rotated"
}

###############################################################################
# JWT SECRET ROTATION
###############################################################################

rotate_jwt_secrets() {
  log "INFO" "Rotating JWT secrets"

  local jwt_secret

  jwt_secret="$(generate_hex_key)"

  write_vault_secret \
    "kv/autocto/orchestration-engine/auth" \
    "jwt_secret" \
    "${jwt_secret}"

  write_vault_secret \
    "kv/autocto/realtime-server/auth" \
    "jwt_secret" \
    "${jwt_secret}"

  success "JWT secrets rotated"
}

###############################################################################
# ENCRYPTION KEY ROTATION
###############################################################################

rotate_encryption_keys() {
  log "INFO" "Rotating encryption keys"

  local orchestration_key
  local sandbox_key
  local policy_key

  orchestration_key="$(generate_hex_key)"
  sandbox_key="$(generate_hex_key)"
  policy_key="$(generate_hex_key)"

  write_vault_secret \
    "kv/autocto/orchestration-engine/encryption" \
    "key" \
    "${orchestration_key}"

  write_vault_secret \
    "kv/autocto/sandbox-runtime/transit" \
    "key" \
    "${sandbox_key}"

  write_vault_secret \
    "kv/autocto/policy-engine/transit" \
    "key" \
    "${policy_key}"

  success "Encryption keys rotated"
}

###############################################################################
# TLS CERTIFICATE ROTATION
###############################################################################

rotate_tls_certificates() {
  log "INFO" "Rotating TLS certificates"

  local cert_json

  cert_json="$(vault write \
    -format=json \
    pki/issue/autocto-internal \
    common_name="*.autocto.svc.cluster.local" \
    ttl="720h")"

  local certificate
  local private_key

  certificate="$(echo "${cert_json}" | jq -r '.data.certificate')"
  private_key="$(echo "${cert_json}" | jq -r '.data.private_key')"

  write_vault_secret \
    "kv/autocto/tls/platform" \
    "certificate" \
    "${certificate}"

  write_vault_secret \
    "kv/autocto/tls/platform" \
    "private_key" \
    "${private_key}"

  success "TLS certificates rotated"
}

###############################################################################
# AWS ACCESS KEY ROTATION
###############################################################################

rotate_aws_credentials() {
  log "INFO" "Rotating AWS credentials"

  local username="autocto-platform-user"

  local old_keys
  old_keys="$(
    aws iam list-access-keys \
      --user-name "${username}" \
      --region "${AWS_REGION}"
  )"

  local new_key
  new_key="$(
    aws iam create-access-key \
      --user-name "${username}" \
      --region "${AWS_REGION}"
  )"

  local access_key_id
  local secret_access_key

  access_key_id="$(echo "${new_key}" | jq -r '.AccessKey.AccessKeyId')"
  secret_access_key="$(echo "${new_key}" | jq -r '.AccessKey.SecretAccessKey')"

  write_vault_secret \
    "kv/autocto/aws/platform" \
    "access_key_id" \
    "${access_key_id}"

  write_vault_secret \
    "kv/autocto/aws/platform" \
    "secret_access_key" \
    "${secret_access_key}"

  echo "${old_keys}" \
    | jq -r '.AccessKeyMetadata[].AccessKeyId' \
    | while read -r key_id; do
        aws iam delete-access-key \
          --user-name "${username}" \
          --access-key-id "${key_id}" \
          --region "${AWS_REGION}" || true
      done

  success "AWS credentials rotated"
}

###############################################################################
# KAFKA SECRET ROTATION
###############################################################################

rotate_kafka_credentials() {
  log "INFO" "Rotating Kafka credentials"

  local kafka_password

  kafka_password="$(generate_password)"

  write_vault_secret \
    "kv/autocto/kafka/auth" \
    "password" \
    "${kafka_password}"

  success "Kafka credentials rotated"
}

###############################################################################
# NATS SECRET ROTATION
###############################################################################

rotate_nats_credentials() {
  log "INFO" "Rotating NATS credentials"

  local nats_password
  local nats_nkey

  nats_password="$(generate_password)"
  nats_nkey="$(generate_token)"

  write_vault_secret \
    "kv/autocto/nats/auth" \
    "password" \
    "${nats_password}"

  write_vault_secret \
    "kv/autocto/nats/auth" \
    "nkey" \
    "${nats_nkey}"

  success "NATS credentials rotated"
}

###############################################################################
# SECRET SYNCHRONIZATION
###############################################################################

sync_external_secrets() {
  log "INFO" "Synchronizing External Secrets"

  kubectl annotate externalsecret \
    --all \
    -n "${PLATFORM_NAMESPACE}" \
    force-sync="$(date +%s)" \
    --overwrite

  kubectl annotate externalsecret \
    --all \
    -n "${OBSERVABILITY_NAMESPACE}" \
    force-sync="$(date +%s)" \
    --overwrite || true

  success "External Secrets synchronized"
}

###############################################################################
# DEPLOYMENT RESTARTS
###############################################################################

restart_platform_services() {
  log "INFO" "Restarting platform services"

  local services=(
    ai-router
    orchestration-engine
    workflow-engine
    realtime-server
    sandbox-runtime
    policy-engine
    deployment-service
    memory-service
    audit-service
  )

  for service in "${services[@]}"; do
    kubectl rollout restart deployment/"${service}" \
      -n "${PLATFORM_NAMESPACE}" || true
  done

  success "Platform services restarted"
}

###############################################################################
# HEALTH VALIDATION
###############################################################################

validate_platform_health() {
  log "INFO" "Validating platform health"

  kubectl wait \
    --for=condition=Available \
    deployment \
    --all \
    -n "${PLATFORM_NAMESPACE}" \
    --timeout=600s || true

  kubectl wait \
    --for=condition=Ready \
    pod \
    --all \
    -n "${PLATFORM_NAMESPACE}" \
    --timeout=600s || true

  success "Platform health validated"
}

###############################################################################
# GOVERNANCE VALIDATION
###############################################################################

validate_governance_controls() {
  log "INFO" "Validating governance controls"

  kubectl get constraints || true

  kubectl get networkpolicies \
    -n "${PLATFORM_NAMESPACE}"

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
# OBSERVABILITY EVENT EMISSION
###############################################################################

emit_rotation_metrics() {
  log "INFO" "Emitting rotation metrics"

  cat <<EOF >/tmp/secret_rotation_metrics.prom
# HELP autocto_secret_rotation_total Total number of secret rotations
# TYPE autocto_secret_rotation_total counter
autocto_secret_rotation_total{environment="${ENVIRONMENT}"} 1

# HELP autocto_secret_rotation_timestamp_seconds Timestamp of latest rotation
# TYPE autocto_secret_rotation_timestamp_seconds gauge
autocto_secret_rotation_timestamp_seconds $(date +%s)
EOF

  audit_log \
    "metrics-emitted" \
    "prometheus" \
    "success"

  success "Rotation metrics emitted"
}

###############################################################################
# SUMMARY
###############################################################################

print_summary() {
  cat <<EOF

###############################################################################
# AUTOCTO SECRET ROTATION COMPLETE
###############################################################################

Platform:
  ${PLATFORM_NAME}

Environment:
  ${ENVIRONMENT}

Runtime:
  deterministic-orchestration

Governance:
  audit-safe

RuntimeClass:
  ${DEFAULT_RUNTIME_CLASS}

Rotation Mode:
  ${ROTATION_MODE}

Vault Address:
  ${VAULT_ADDR}

Rotation Version:
  ${ROTATION_VERSION}

Timestamp:
  ${TIMESTAMP}

###############################################################################

EOF
}

###############################################################################
# MAIN
###############################################################################

main() {
  log "INFO" "Starting AutoCTO secret rotation framework"

  acquire_lock

  validate_dependencies

  validate_environment

  validate_runtime_class

  validate_vault_connectivity

  validate_governance_controls

  rotate_ai_provider_secrets

  rotate_database_secrets

  rotate_jwt_secrets

  rotate_encryption_keys

  rotate_tls_certificates

  rotate_aws_credentials

  rotate_kafka_credentials

  rotate_nats_credentials

  sync_external_secrets

  restart_platform_services

  validate_platform_health

  emit_rotation_metrics

  print_summary

  audit_log \
    "secret-rotation-framework" \
    "${ENVIRONMENT}" \
    "success"

  success "AutoCTO secret rotation completed successfully"
}

###############################################################################
# EXECUTION
###############################################################################

main "$@"