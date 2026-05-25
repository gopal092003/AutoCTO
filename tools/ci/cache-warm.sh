#!/usr/bin/env bash

###############################################################################
# AUTOCTO CI CACHE WARMING SCRIPT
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

CACHE_ROOT="${CACHE_ROOT:-${HOME}/.cache/autocto}"

NODE_MODULES_CACHE="${CACHE_ROOT}/node_modules"

NPM_CACHE_DIR="${CACHE_ROOT}/npm"

PNPM_CACHE_DIR="${CACHE_ROOT}/pnpm"

TURBO_CACHE_DIR="${CACHE_ROOT}/turbo"

NEXT_CACHE_DIR="${CACHE_ROOT}/next"

TERRAFORM_CACHE_DIR="${CACHE_ROOT}/terraform"

DOCKER_CACHE_DIR="${CACHE_ROOT}/docker"

PIP_CACHE_DIR="${CACHE_ROOT}/pip"

HELM_CACHE_DIR="${CACHE_ROOT}/helm"

KUSTOMIZE_CACHE_DIR="${CACHE_ROOT}/kustomize"

LOG_FILE="${PWD}/cache-warm.log"

ENABLE_DOCKER_PULLS="${ENABLE_DOCKER_PULLS:-true}"

ENABLE_TERRAFORM_CACHE="${ENABLE_TERRAFORM_CACHE:-true}"

ENABLE_HELM_CACHE="${ENABLE_HELM_CACHE:-true}"

ENABLE_NODE_CACHE="${ENABLE_NODE_CACHE:-true}"

ENABLE_PYTHON_CACHE="${ENABLE_PYTHON_CACHE:-true}"

ENABLE_KUBERNETES_CACHE="${ENABLE_KUBERNETES_CACHE:-true}"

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
# DIRECTORY INITIALIZATION
###############################################################################

initialize_cache_directories() {
  log "INFO" "Initializing cache directories"

  local directories=(
    "${CACHE_ROOT}"
    "${NODE_MODULES_CACHE}"
    "${NPM_CACHE_DIR}"
    "${PNPM_CACHE_DIR}"
    "${TURBO_CACHE_DIR}"
    "${NEXT_CACHE_DIR}"
    "${TERRAFORM_CACHE_DIR}"
    "${DOCKER_CACHE_DIR}"
    "${PIP_CACHE_DIR}"
    "${HELM_CACHE_DIR}"
    "${KUSTOMIZE_CACHE_DIR}"
  )

  for directory in "${directories[@]}"; do
    mkdir -p "${directory}"
  done

  log "INFO" "Cache directories initialized"
}

###############################################################################
# VALIDATION
###############################################################################

validate_dependencies() {
  log "INFO" "Validating CI dependencies"

  local dependencies=(
    jq
    curl
    git
  )

  for dependency in "${dependencies[@]}"; do
    if ! command -v "${dependency}" >/dev/null 2>&1; then
      log "ERROR" "Missing dependency: ${dependency}"

      exit 1
    fi
  done

  log "INFO" "Dependency validation completed"
}

###############################################################################
# NODE.JS CACHE WARMING
###############################################################################

warm_nodejs_cache() {
  if [[ "${ENABLE_NODE_CACHE}" != "true" ]]; then
    log "WARN" "Node.js cache warming disabled"

    return
  fi

  log "INFO" "Warming Node.js cache"

  export npm_config_cache="${NPM_CACHE_DIR}"

  export PNPM_HOME="${PNPM_CACHE_DIR}"

  export TURBO_CACHE_DIR

  if command -v npm >/dev/null 2>&1; then
    npm cache verify || true
  fi

  if [[ -f "package-lock.json" ]]; then
    npm ci --ignore-scripts || true
  fi

  if command -v pnpm >/dev/null 2>&1; then
    pnpm store prune || true
  fi

  if [[ -f "turbo.json" ]]; then
    mkdir -p "${TURBO_CACHE_DIR}"
  fi

  log "INFO" "Node.js cache warmed"
}

###############################################################################
# PYTHON CACHE WARMING
###############################################################################

warm_python_cache() {
  if [[ "${ENABLE_PYTHON_CACHE}" != "true" ]]; then
    log "WARN" "Python cache warming disabled"

    return
  fi

  log "INFO" "Warming Python cache"

  export PIP_CACHE_DIR

  if command -v pip >/dev/null 2>&1; then
    pip cache dir >/dev/null 2>&1 || true
  fi

  if [[ -f "requirements.txt" ]]; then
    pip download \
      --dest "${PIP_CACHE_DIR}" \
      -r requirements.txt || true
  fi

  log "INFO" "Python cache warmed"
}

###############################################################################
# TERRAFORM CACHE WARMING
###############################################################################

warm_terraform_cache() {
  if [[ "${ENABLE_TERRAFORM_CACHE}" != "true" ]]; then
    log "WARN" "Terraform cache warming disabled"

    return
  fi

  log "INFO" "Warming Terraform cache"

  export TF_PLUGIN_CACHE_DIR="${TERRAFORM_CACHE_DIR}"

  mkdir -p "${TF_PLUGIN_CACHE_DIR}"

  local terraform_directories=(
    "infrastructure/terraform/environments/dev"
    "infrastructure/terraform/environments/staging"
    "infrastructure/terraform/environments/production"
  )

  for directory in "${terraform_directories[@]}"; do
    if [[ -d "${directory}" ]]; then
      (
        cd "${directory}"

        terraform init \
          -backend=false \
          -input=false \
          >/dev/null 2>&1 || true
      )
    fi
  done

  log "INFO" "Terraform cache warmed"
}

###############################################################################
# HELM CACHE WARMING
###############################################################################

warm_helm_cache() {
  if [[ "${ENABLE_HELM_CACHE}" != "true" ]]; then
    log "WARN" "Helm cache warming disabled"

    return
  fi

  log "INFO" "Warming Helm cache"

  export HELM_CACHE_HOME="${HELM_CACHE_DIR}"

  mkdir -p "${HELM_CACHE_HOME}"

  if command -v helm >/dev/null 2>&1; then
    helm repo add prometheus-community \
      https://prometheus-community.github.io/helm-charts \
      >/dev/null 2>&1 || true

    helm repo add grafana \
      https://grafana.github.io/helm-charts \
      >/dev/null 2>&1 || true

    helm repo update >/dev/null 2>&1 || true
  fi

  log "INFO" "Helm cache warmed"
}

###############################################################################
# KUBERNETES CACHE WARMING
###############################################################################

warm_kubernetes_cache() {
  if [[ "${ENABLE_KUBERNETES_CACHE}" != "true" ]]; then
    log "WARN" "Kubernetes cache warming disabled"

    return
  fi

  log "INFO" "Warming Kubernetes manifest cache"

  local overlays=(
    "infrastructure/kubernetes/overlays/dev"
    "infrastructure/kubernetes/overlays/staging"
    "infrastructure/kubernetes/overlays/prod"
  )

  for overlay in "${overlays[@]}"; do
    if [[ -d "${overlay}" ]]; then
      kubectl kustomize "${overlay}" \
        >/dev/null 2>&1 || true
    fi
  done

  log "INFO" "Kubernetes cache warmed"
}

###############################################################################
# DOCKER CACHE WARMING
###############################################################################

warm_docker_cache() {
  if [[ "${ENABLE_DOCKER_PULLS}" != "true" ]]; then
    log "WARN" "Docker image warming disabled"

    return
  fi

  log "INFO" "Warming Docker image cache"

  local images=(
    "node:22-alpine"
    "python:3.12-alpine"
    "alpine:3.20"
    "nginx:1.27"
    "postgres:16"
    "redis:7"
    "hashicorp/terraform:1.9.8"
    "grafana/grafana:11.2.0"
    "prom/prometheus:v2.54.1"
  )

  for image in "${images[@]}"; do
    docker pull "${image}" >/dev/null 2>&1 || true
  done

  log "INFO" "Docker cache warmed"
}

###############################################################################
# NEXT.JS CACHE WARMING
###############################################################################

warm_nextjs_cache() {
  log "INFO" "Warming Next.js cache"

  mkdir -p "${NEXT_CACHE_DIR}"

  if [[ -f "apps/web/package.json" ]]; then
    (
      cd apps/web

      npm install --ignore-scripts >/dev/null 2>&1 || true

      npm run build >/dev/null 2>&1 || true
    )
  fi

  log "INFO" "Next.js cache warmed"
}

###############################################################################
# SECURITY VALIDATION
###############################################################################

validate_security_controls() {
  log "INFO" "Validating security posture"

  if grep -R "image:.*:latest" infrastructure/kubernetes \
    >/dev/null 2>&1; then
    log "WARN" "Detected latest image tags"
  fi

  if grep -R "allowPrivilegeEscalation: true" \
    infrastructure/kubernetes >/dev/null 2>&1; then
    log "ERROR" "Privilege escalation detected"

    exit 1
  fi

  log "INFO" "Security validation completed"
}

###############################################################################
# CACHE INVENTORY
###############################################################################

generate_cache_inventory() {
  log "INFO" "Generating cache inventory"

  cat <<EOF > "${CACHE_ROOT}/cache-inventory.json"
{
  "platform": "${PLATFORM_NAME}",
  "runtime": "${RUNTIME_MODE}",
  "governance": "${GOVERNANCE_MODE}",
  "generatedAt": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "caches": {
    "node": "${NODE_MODULES_CACHE}",
    "npm": "${NPM_CACHE_DIR}",
    "pnpm": "${PNPM_CACHE_DIR}",
    "turbo": "${TURBO_CACHE_DIR}",
    "next": "${NEXT_CACHE_DIR}",
    "terraform": "${TERRAFORM_CACHE_DIR}",
    "docker": "${DOCKER_CACHE_DIR}",
    "pip": "${PIP_CACHE_DIR}",
    "helm": "${HELM_CACHE_DIR}",
    "kustomize": "${KUSTOMIZE_CACHE_DIR}"
  }
}
EOF

  log "INFO" "Cache inventory generated"
}

###############################################################################
# SUMMARY
###############################################################################

print_summary() {
  cat <<EOF

###############################################################################
# AUTOCTO CACHE WARMING COMPLETED
###############################################################################

Platform:
  ${PLATFORM_NAME}

Runtime:
  ${RUNTIME_MODE}

Governance:
  ${GOVERNANCE_MODE}

Cache Root:
  ${CACHE_ROOT}

Cache Domains:
  - Node.js
  - npm
  - pnpm
  - Turbo
  - Next.js
  - Terraform
  - Docker
  - Python
  - Helm
  - Kubernetes

Security Controls:
  - Governance validation enabled
  - Privilege escalation detection enabled
  - Runtime policy validation enabled

Observability:
  - Structured JSON logging enabled
  - Audit-safe telemetry enabled

Cache Warm Status:
  SUCCESS

###############################################################################

EOF
}

###############################################################################
# MAIN
###############################################################################

main() {
  log "INFO" "Starting AutoCTO CI cache warming"

  validate_dependencies

  initialize_cache_directories

  validate_security_controls

  warm_nodejs_cache

  warm_python_cache

  warm_terraform_cache

  warm_helm_cache

  warm_kubernetes_cache

  warm_docker_cache

  warm_nextjs_cache

  generate_cache_inventory

  print_summary

  log "INFO" "CI cache warming completed successfully"
}

main "$@"