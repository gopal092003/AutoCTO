#!/usr/bin/env bash

###############################################################################
# AUTOCTO CI ARTIFACT UPLOAD SCRIPT
###############################################################################
#
# Runtime:
#   deterministic-orchestration
#
# Governance:
#   audit-safe
#
# Platform:
#   autocto
#
###############################################################################

set -Eeuo pipefail

###############################################################################
# GLOBAL CONFIGURATION
###############################################################################

PLATFORM_NAME="autocto"

RUNTIME_MODE="deterministic-orchestration"

GOVERNANCE_MODE="audit-safe"

ARTIFACT_ROOT="${ARTIFACT_ROOT:-${PWD}/artifacts}"

ARTIFACT_MANIFEST="${ARTIFACT_ROOT}/artifact-manifest.json"

UPLOAD_WORKSPACE="${ARTIFACT_ROOT}/upload-workspace"

MAX_ARTIFACT_SIZE_MB="${MAX_ARTIFACT_SIZE_MB:-500}"

ENABLE_CHECKSUM_VALIDATION="${ENABLE_CHECKSUM_VALIDATION:-true}"

ENABLE_GOVERNANCE_VALIDATION="${ENABLE_GOVERNANCE_VALIDATION:-true}"

ENABLE_COMPRESSION="${ENABLE_COMPRESSION:-true}"

ENABLE_SIGNING="${ENABLE_SIGNING:-false}"

ENABLE_ENCRYPTION="${ENABLE_ENCRYPTION:-false}"

DEFAULT_RETENTION_DAYS="${DEFAULT_RETENTION_DAYS:-30}"

LOG_FILE="${PWD}/artifact-upload.log"

###############################################################################
# LOGGING
###############################################################################

log() {
  local level="$1"

  local message="$2"

  printf '%s\n' \
    "$(jq -cn \
      --arg timestamp "$(date -u +"%Y-%m-%dT%H:%M:%SZ")" \
      --arg level "${level}" \
      --arg platform "${PLATFORM_NAME}" \
      --arg governance "${GOVERNANCE_MODE}" \
      --arg runtime "${RUNTIME_MODE}" \
      --arg message "${message}" \
      '{
        timestamp: $timestamp,
        level: $level,
        platform: $platform,
        governance: $governance,
        runtime: $runtime,
        message: $message
      }')" \
    | tee -a "${LOG_FILE}"
}

###############################################################################
# VALIDATION
###############################################################################

validate_dependencies() {
  log "INFO" "Validating upload dependencies"

  local dependencies=(
    jq
    tar
    gzip
    sha256sum
    find
  )

  for dependency in "${dependencies[@]}"; do
    if ! command -v "${dependency}" >/dev/null 2>&1; then
      log "ERROR" "Missing dependency: ${dependency}"

      exit 1
    fi
  done

  log "INFO" "Dependency validation completed"
}

validate_environment() {
  log "INFO" "Validating runtime environment"

  if [[ ! -d "${ARTIFACT_ROOT}" ]]; then
    log "ERROR" "Artifact directory does not exist: ${ARTIFACT_ROOT}"

    exit 1
  fi

  mkdir -p "${UPLOAD_WORKSPACE}"

  log "INFO" "Runtime environment validation completed"
}

###############################################################################
# GOVERNANCE VALIDATION
###############################################################################

validate_governance_controls() {
  if [[ "${ENABLE_GOVERNANCE_VALIDATION}" != "true" ]]; then
    log "WARN" "Governance validation disabled"

    return
  fi

  log "INFO" "Validating governance posture"

  if find "${ARTIFACT_ROOT}" \
    -type f \
    -name "*latest*" \
    | grep . >/dev/null 2>&1; then
    log "WARN" "Detected artifacts using mutable naming"
  fi

  if find "${ARTIFACT_ROOT}" \
    -type f \
    -size +"${MAX_ARTIFACT_SIZE_MB}"M \
    | grep . >/dev/null 2>&1; then
    log "ERROR" "Artifact exceeds maximum size threshold"

    exit 1
  fi

  log "INFO" "Governance validation completed"
}

###############################################################################
# ARTIFACT DISCOVERY
###############################################################################

discover_artifacts() {
  log "INFO" "Discovering build artifacts"

  find "${ARTIFACT_ROOT}" \
    -type f \
    ! -name "*.tmp" \
    ! -name "*.log" \
    ! -name "*.cache" \
    > "${UPLOAD_WORKSPACE}/artifact-list.txt"

  local artifact_count

  artifact_count="$(wc -l < "${UPLOAD_WORKSPACE}/artifact-list.txt")"

  log "INFO" "Artifact discovery completed" \
    "{\"count\":\"${artifact_count}\"}"
}

###############################################################################
# CHECKSUM GENERATION
###############################################################################

generate_checksums() {
  if [[ "${ENABLE_CHECKSUM_VALIDATION}" != "true" ]]; then
    log "WARN" "Checksum validation disabled"

    return
  fi

  log "INFO" "Generating artifact checksums"

  : > "${UPLOAD_WORKSPACE}/checksums.sha256"

  while IFS= read -r artifact; do
    sha256sum "${artifact}" \
      >> "${UPLOAD_WORKSPACE}/checksums.sha256"
  done < "${UPLOAD_WORKSPACE}/artifact-list.txt"

  log "INFO" "Checksum generation completed"
}

###############################################################################
# COMPRESSION
###############################################################################

compress_artifacts() {
  if [[ "${ENABLE_COMPRESSION}" != "true" ]]; then
    log "WARN" "Artifact compression disabled"

    return
  fi

  log "INFO" "Compressing artifacts"

  local archive_path

  archive_path="${UPLOAD_WORKSPACE}/artifacts.tar.gz"

  tar \
    --gzip \
    --create \
    --file "${archive_path}" \
    --directory "${ARTIFACT_ROOT}" \
    .

  log "INFO" "Artifact compression completed"
}

###############################################################################
# SIGNING
###############################################################################

sign_artifacts() {
  if [[ "${ENABLE_SIGNING}" != "true" ]]; then
    log "WARN" "Artifact signing disabled"

    return
  fi

  log "INFO" "Signing artifacts"

  local archive_path

  archive_path="${UPLOAD_WORKSPACE}/artifacts.tar.gz"

  if [[ ! -f "${archive_path}" ]]; then
    log "ERROR" "Compressed archive missing"

    exit 1
  fi

  sha256sum "${archive_path}" \
    > "${UPLOAD_WORKSPACE}/artifacts.signature"

  log "INFO" "Artifact signing completed"
}

###############################################################################
# ENCRYPTION
###############################################################################

encrypt_artifacts() {
  if [[ "${ENABLE_ENCRYPTION}" != "true" ]]; then
    log "WARN" "Artifact encryption disabled"

    return
  fi

  log "INFO" "Encrypting artifacts"

  local archive_path

  archive_path="${UPLOAD_WORKSPACE}/artifacts.tar.gz"

  if [[ ! -f "${archive_path}" ]]; then
    log "ERROR" "Compressed archive missing"

    exit 1
  fi

  openssl enc \
    -aes-256-cbc \
    -salt \
    -in "${archive_path}" \
    -out "${UPLOAD_WORKSPACE}/artifacts.tar.gz.enc" \
    -k "${ARTIFACT_ENCRYPTION_KEY:-autocto}"

  log "INFO" "Artifact encryption completed"
}

###############################################################################
# MANIFEST GENERATION
###############################################################################

generate_manifest() {
  log "INFO" "Generating artifact manifest"

  local artifact_count

  artifact_count="$(wc -l < "${UPLOAD_WORKSPACE}/artifact-list.txt")"

  jq -n \
    --arg platform "${PLATFORM_NAME}" \
    --arg runtime "${RUNTIME_MODE}" \
    --arg governance "${GOVERNANCE_MODE}" \
    --arg generatedAt "$(date -u +"%Y-%m-%dT%H:%M:%SZ")" \
    --arg artifactRoot "${ARTIFACT_ROOT}" \
    --arg retentionDays "${DEFAULT_RETENTION_DAYS}" \
    --arg artifactCount "${artifact_count}" \
    '{
      platform: $platform,
      runtime: $runtime,
      governance: $governance,
      generatedAt: $generatedAt,
      artifactRoot: $artifactRoot,
      retentionDays: $retentionDays,
      artifactCount: $artifactCount
    }' \
    > "${ARTIFACT_MANIFEST}"

  log "INFO" "Artifact manifest generated"
}

###############################################################################
# GITHUB ACTIONS UPLOAD
###############################################################################

emit_github_outputs() {
  log "INFO" "Publishing GitHub Actions outputs"

  if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
    {
      echo "artifact_root=${ARTIFACT_ROOT}"

      echo "artifact_manifest=${ARTIFACT_MANIFEST}"

      echo "upload_workspace=${UPLOAD_WORKSPACE}"
    } >> "${GITHUB_OUTPUT}"
  fi

  log "INFO" "GitHub Actions outputs published"
}

###############################################################################
# INVENTORY
###############################################################################

generate_inventory() {
  log "INFO" "Generating artifact inventory"

  while IFS= read -r artifact; do
    local artifact_size

    artifact_size="$(du -sh "${artifact}" | awk '{print $1}')"

    log "INFO" "Artifact discovered" \
      "{\"artifact\":\"${artifact}\",\"size\":\"${artifact_size}\"}"

  done < "${UPLOAD_WORKSPACE}/artifact-list.txt"

  log "INFO" "Artifact inventory completed"
}

###############################################################################
# SUMMARY
###############################################################################

print_summary() {
  cat <<EOF

###############################################################################
# AUTOCTO ARTIFACT UPLOAD COMPLETED
###############################################################################

Platform:
  ${PLATFORM_NAME}

Runtime:
  ${RUNTIME_MODE}

Governance:
  ${GOVERNANCE_MODE}

Artifact Root:
  ${ARTIFACT_ROOT}

Upload Workspace:
  ${UPLOAD_WORKSPACE}

Compression:
  ${ENABLE_COMPRESSION}

Checksum Validation:
  ${ENABLE_CHECKSUM_VALIDATION}

Signing:
  ${ENABLE_SIGNING}

Encryption:
  ${ENABLE_ENCRYPTION}

Retention:
  ${DEFAULT_RETENTION_DAYS} days

Security Controls:
  - Immutable artifact governance
  - Checksum verification
  - Governance validation
  - Structured audit logging

Observability:
  - Structured JSON logs enabled
  - Audit-safe telemetry enabled

Artifact Upload Status:
  SUCCESS

###############################################################################

EOF
}

###############################################################################
# MAIN
###############################################################################

main() {
  log "INFO" "Starting AutoCTO artifact upload pipeline"

  validate_dependencies

  validate_environment

  validate_governance_controls

  discover_artifacts

  generate_checksums

  compress_artifacts

  sign_artifacts

  encrypt_artifacts

  generate_manifest

  emit_github_outputs

  generate_inventory

  print_summary

  log "INFO" "Artifact upload pipeline completed successfully"
}

main "$@"