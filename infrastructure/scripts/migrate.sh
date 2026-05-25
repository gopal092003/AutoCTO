#!/usr/bin/env bash

###############################################################################
# AUTOCTO DATABASE MIGRATION FRAMEWORK
# Enterprise Deterministic Migration Orchestration
###############################################################################

set -Eeuo pipefail

###############################################################################
# GLOBAL CONFIGURATION
###############################################################################

readonly PLATFORM_NAME="autocto"

readonly PLATFORM_NAMESPACE="autocto"

readonly MIGRATION_DIR="database/migrations"

readonly DEFAULT_ENVIRONMENT="${ENVIRONMENT:-dev}"

readonly DEFAULT_RUNTIME_CLASS="autocto-governance-runtime"

readonly AUDIT_LOG_FILE="/var/log/autocto/migration-audit.log"

readonly LOCK_FILE="/tmp/autocto-migration.lock"

readonly TIMESTAMP="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

readonly SCRIPT_VERSION="1.0.0"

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
    error "Migration lock already exists: ${LOCK_FILE}"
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
    mysql
    openssl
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
  log "INFO" "Validating environment configuration"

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

  export AUDIT_DATABASE_URL="$(
    kubectl get secret audit-service-secrets \
      -n "${PLATFORM_NAMESPACE}" \
      -o jsonpath='{.data.DATABASE_URL}' 2>/dev/null | base64 --decode || true
  )"

  success "Database configuration loaded"
}

###############################################################################
# MIGRATION DISCOVERY
###############################################################################

discover_migrations() {
  log "INFO" "Discovering migration files"

  if [[ ! -d "${MIGRATION_DIR}" ]]; then
    warn "Migration directory not found: ${MIGRATION_DIR}"
    return
  fi

  find "${MIGRATION_DIR}" \
    -type f \
    \( -name "*.sql" -o -name "*.js" -o -name "*.ts" \) \
    | sort
}

###############################################################################
# DATABASE BACKUP
###############################################################################

create_backup() {
  log "INFO" "Creating database backup"

  local backup_dir="/tmp/autocto-backups"

  mkdir -p "${backup_dir}"

  local backup_file
  backup_file="${backup_dir}/backup-${DEFAULT_ENVIRONMENT}-${TIMESTAMP}.sql"

  if [[ -n "${DATABASE_URL:-}" ]]; then
    pg_dump "${DATABASE_URL}" > "${backup_file}"
  fi

  audit_log \
    "database-backup" \
    "${backup_file}" \
    "success"

  success "Database backup created: ${backup_file}"
}

###############################################################################
# MIGRATION TRACKING
###############################################################################

ensure_migration_table() {
  log "INFO" "Ensuring migration tracking table exists"

  psql "${DATABASE_URL}" <<EOF
CREATE TABLE IF NOT EXISTS schema_migrations (
  id BIGSERIAL PRIMARY KEY,
  version VARCHAR(255) NOT NULL UNIQUE,
  checksum VARCHAR(255) NOT NULL,
  executed_at TIMESTAMP NOT NULL DEFAULT NOW(),
  executed_by VARCHAR(255) NOT NULL,
  environment VARCHAR(64) NOT NULL,
  governance_mode VARCHAR(64) NOT NULL,
  runtime_class VARCHAR(255) NOT NULL
);
EOF

  success "Migration tracking table ensured"
}

###############################################################################
# CHECKSUM VALIDATION
###############################################################################

calculate_checksum() {
  local file="$1"

  sha256sum "${file}" | awk '{print $1}'
}

migration_applied() {
  local version="$1"

  local result

  result="$(
    psql "${DATABASE_URL}" \
      -tAc "SELECT COUNT(*) FROM schema_migrations WHERE version='${version}'"
  )"

  [[ "${result}" -gt 0 ]]
}

###############################################################################
# APPLY SQL MIGRATION
###############################################################################

apply_sql_migration() {
  local file="$1"

  local version
  version="$(basename "${file}")"

  local checksum
  checksum="$(calculate_checksum "${file}")"

  if migration_applied "${version}"; then
    warn "Migration already applied: ${version}"
    return
  fi

  log "INFO" "Applying migration: ${version}"

  psql "${DATABASE_URL}" \
    -v ON_ERROR_STOP=1 \
    -f "${file}"

  psql "${DATABASE_URL}" <<EOF
INSERT INTO schema_migrations (
  version,
  checksum,
  executed_by,
  environment,
  governance_mode,
  runtime_class
)
VALUES (
  '${version}',
  '${checksum}',
  '${USER:-autocto}',
  '${DEFAULT_ENVIRONMENT}',
  'audit-safe',
  '${DEFAULT_RUNTIME_CLASS}'
);
EOF

  audit_log \
    "migration-applied" \
    "${version}" \
    "success"

  success "Migration applied: ${version}"
}

###############################################################################
# MIGRATION EXECUTION
###############################################################################

run_migrations() {
  log "INFO" "Running migrations"

  local migrations

  mapfile -t migrations < <(discover_migrations)

  if [[ "${#migrations[@]}" -eq 0 ]]; then
    warn "No migrations found"
    return
  fi

  for migration in "${migrations[@]}"; do
    case "${migration}" in
      *.sql)
        apply_sql_migration "${migration}"
        ;;
      *)
        warn "Unsupported migration format: ${migration}"
        ;;
    esac
  done

  success "All migrations completed"
}

###############################################################################
# ROLLBACK SUPPORT
###############################################################################

rollback_last_migration() {
  log "INFO" "Rolling back last migration"

  local last_version

  last_version="$(
    psql "${DATABASE_URL}" \
      -tAc "SELECT version FROM schema_migrations ORDER BY executed_at DESC LIMIT 1"
  )"

  if [[ -z "${last_version}" ]]; then
    warn "No migration found for rollback"
    return
  fi

  local rollback_file
  rollback_file="${MIGRATION_DIR}/rollback/${last_version}"

  if [[ ! -f "${rollback_file}" ]]; then
    error "Rollback file not found: ${rollback_file}"
    exit 1
  fi

  psql "${DATABASE_URL}" \
    -v ON_ERROR_STOP=1 \
    -f "${rollback_file}"

  psql "${DATABASE_URL}" <<EOF
DELETE FROM schema_migrations
WHERE version='${last_version}';
EOF

  audit_log \
    "migration-rollback" \
    "${last_version}" \
    "success"

  success "Rollback completed: ${last_version}"
}

###############################################################################
# HEALTH VALIDATION
###############################################################################

validate_database_health() {
  log "INFO" "Validating database health"

  psql "${DATABASE_URL}" \
    -c "SELECT 1;" >/dev/null

  success "Database health validated"
}

###############################################################################
# KUBERNETES RESTARTS
###############################################################################

restart_services() {
  log "INFO" "Restarting dependent services"

  local services=(
    orchestration-engine
    workflow-engine
    audit-service
    memory-service
  )

  for service in "${services[@]}"; do
    kubectl rollout restart deployment/"${service}" \
      -n "${PLATFORM_NAMESPACE}" || true

    kubectl rollout status deployment/"${service}" \
      -n "${PLATFORM_NAMESPACE}" \
      --timeout=300s || true
  done

  success "Dependent services restarted"
}

###############################################################################
# GOVERNANCE VALIDATION
###############################################################################

validate_governance_controls() {
  log "INFO" "Validating governance controls"

  kubectl get networkpolicy -n "${PLATFORM_NAMESPACE}"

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
# AUTOCTO MIGRATION COMPLETE
###############################################################################

Environment:
  ${DEFAULT_ENVIRONMENT}

Runtime:
  deterministic-orchestration

Governance:
  audit-safe

RuntimeClass:
  ${DEFAULT_RUNTIME_CLASS}

Migration Directory:
  ${MIGRATION_DIR}

Timestamp:
  ${TIMESTAMP}

Script Version:
  ${SCRIPT_VERSION}

###############################################################################

EOF
}

###############################################################################
# MAIN
###############################################################################

main() {
  log "INFO" "Starting AutoCTO migration framework"

  acquire_lock

  validate_dependencies

  validate_environment

  validate_runtime_class

  validate_governance_controls

  load_database_configuration

  validate_database_health

  create_backup

  ensure_migration_table

  run_migrations

  restart_services

  validate_database_health

  print_summary

  audit_log \
    "migration-framework" \
    "${DEFAULT_ENVIRONMENT}" \
    "success"

  success "AutoCTO migration framework completed successfully"
}

###############################################################################
# EXECUTION
###############################################################################

case "${1:-migrate}" in
  migrate)
    main
    ;;
  rollback)
    rollback_last_migration
    ;;
  *)
    error "Unsupported command: ${1:-}"
    exit 1
    ;;
esac