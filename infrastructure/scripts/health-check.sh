#!/usr/bin/env bash

###############################################################################
# AUTOCTO PLATFORM HEALTH CHECK FRAMEWORK
# Enterprise Governance-First Runtime Validation
###############################################################################

set -Eeuo pipefail

###############################################################################
# GLOBAL CONFIGURATION
###############################################################################

readonly PLATFORM_NAME="autocto"

readonly PLATFORM_NAMESPACE="autocto"
readonly OBSERVABILITY_NAMESPACE="observability"
readonly SECURITY_NAMESPACE="security"
readonly MESSAGING_NAMESPACE="messaging"

readonly DEFAULT_RUNTIME_CLASS="autocto-governance-runtime"

readonly HEALTHCHECK_VERSION="1.0.0"

readonly TIMESTAMP="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

readonly REPORT_FILE="/tmp/autocto-health-report.txt"

readonly PROMETHEUS_ENDPOINT="${PROMETHEUS_ENDPOINT:-http://prometheus-operated.observability.svc.cluster.local:9090}"

readonly GRAFANA_ENDPOINT="${GRAFANA_ENDPOINT:-http://grafana.observability.svc.cluster.local:3000}"

readonly LOKI_ENDPOINT="${LOKI_ENDPOINT:-http://loki.observability.svc.cluster.local:3100}"

readonly TRAEFIK_NAMESPACE="traefik"

###############################################################################
# COLORS
###############################################################################

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

###############################################################################
# STATUS TRACKING
###############################################################################

TOTAL_CHECKS=0
PASSED_CHECKS=0
FAILED_CHECKS=0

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

  PASSED_CHECKS=$((PASSED_CHECKS + 1))
  TOTAL_CHECKS=$((TOTAL_CHECKS + 1))

  printf "[%s] [%bSUCCESS%b] %s\n" \
    "${TIMESTAMP}" \
    "${GREEN}" \
    "${NC}" \
    "${message}"

  echo "[SUCCESS] ${message}" >> "${REPORT_FILE}"
}

warn() {
  local message="$1"

  printf "[%s] [%bWARN%b] %s\n" \
    "${TIMESTAMP}" \
    "${YELLOW}" \
    "${NC}" \
    "${message}"

  echo "[WARN] ${message}" >> "${REPORT_FILE}"
}

failure() {
  local message="$1"

  FAILED_CHECKS=$((FAILED_CHECKS + 1))
  TOTAL_CHECKS=$((TOTAL_CHECKS + 1))

  printf "[%s] [%bFAIL%b] %s\n" \
    "${TIMESTAMP}" \
    "${RED}" \
    "${NC}" \
    "${message}"

  echo "[FAIL] ${message}" >> "${REPORT_FILE}"
}

###############################################################################
# DEPENDENCY VALIDATION
###############################################################################

validate_dependencies() {
  log "INFO" "Validating required dependencies"

  local dependencies=(
    kubectl
    jq
    curl
    grep
    awk
    sed
  )

  for dependency in "${dependencies[@]}"; do
    if ! command -v "${dependency}" >/dev/null 2>&1; then
      failure "Missing dependency: ${dependency}"
      exit 1
    fi
  done

  success "All dependencies validated"
}

###############################################################################
# KUBERNETES CONNECTIVITY
###############################################################################

validate_cluster_connectivity() {
  log "INFO" "Validating Kubernetes connectivity"

  if kubectl cluster-info >/dev/null 2>&1; then
    success "Kubernetes cluster reachable"
  else
    failure "Kubernetes cluster unreachable"
  fi
}

###############################################################################
# NAMESPACE VALIDATION
###############################################################################

validate_namespaces() {
  log "INFO" "Validating namespaces"

  local namespaces=(
    "${PLATFORM_NAMESPACE}"
    "${OBSERVABILITY_NAMESPACE}"
    "${SECURITY_NAMESPACE}"
    "${MESSAGING_NAMESPACE}"
  )

  for namespace in "${namespaces[@]}"; do
    if kubectl get namespace "${namespace}" >/dev/null 2>&1; then
      success "Namespace exists: ${namespace}"
    else
      failure "Namespace missing: ${namespace}"
    fi
  done
}

###############################################################################
# RUNTIME CLASS VALIDATION
###############################################################################

validate_runtime_class() {
  log "INFO" "Validating RuntimeClass"

  if kubectl get runtimeclass "${DEFAULT_RUNTIME_CLASS}" >/dev/null 2>&1; then
    success "RuntimeClass exists: ${DEFAULT_RUNTIME_CLASS}"
  else
    failure "RuntimeClass missing: ${DEFAULT_RUNTIME_CLASS}"
  fi
}

###############################################################################
# DEPLOYMENT HEALTH
###############################################################################

validate_deployments() {
  log "INFO" "Validating deployment health"

  local deployments=(
    ai-router
    orchestration-engine
    workflow-engine
    realtime-server
    audit-service
    sandbox-runtime
    policy-engine
    deployment-service
    memory-service
    security-service
    tenancy-service
    capability-registry
  )

  for deployment in "${deployments[@]}"; do
    if kubectl rollout status deployment/"${deployment}" \
      -n "${PLATFORM_NAMESPACE}" \
      --timeout=30s >/dev/null 2>&1; then
      success "Deployment healthy: ${deployment}"
    else
      failure "Deployment unhealthy: ${deployment}"
    fi
  done
}

###############################################################################
# POD HEALTH
###############################################################################

validate_pods() {
  log "INFO" "Validating pod health"

  local unhealthy_pods

  unhealthy_pods="$(
    kubectl get pods \
      -n "${PLATFORM_NAMESPACE}" \
      --no-headers \
      | grep -v Running || true
  )"

  if [[ -z "${unhealthy_pods}" ]]; then
    success "All platform pods healthy"
  else
    failure "Unhealthy pods detected"
    echo "${unhealthy_pods}"
  fi
}

###############################################################################
# SERVICE HEALTH ENDPOINTS
###############################################################################

validate_health_endpoints() {
  log "INFO" "Validating service health endpoints"

  local services=(
    ai-router
    orchestration-engine
    workflow-engine
    realtime-server
    audit-service
    sandbox-runtime
  )

  for service in "${services[@]}"; do
    local pod

    pod="$(
      kubectl get pods \
        -n "${PLATFORM_NAMESPACE}" \
        -l app.kubernetes.io/name="${service}" \
        -o jsonpath='{.items[0].metadata.name}' 2>/dev/null || true
    )"

    if [[ -z "${pod}" ]]; then
      failure "No pod found for service: ${service}"
      continue
    fi

    if kubectl exec \
      -n "${PLATFORM_NAMESPACE}" \
      "${pod}" \
      -- curl -sf http://localhost:8080/health/live >/dev/null 2>&1; then
      success "Health endpoint healthy: ${service}"
    else
      failure "Health endpoint unhealthy: ${service}"
    fi
  done
}

###############################################################################
# RESOURCE QUOTAS
###############################################################################

validate_resource_quotas() {
  log "INFO" "Validating resource quotas"

  if kubectl get resourcequota \
    -n "${PLATFORM_NAMESPACE}" >/dev/null 2>&1; then
    success "ResourceQuotas configured"
  else
    failure "ResourceQuotas missing"
  fi
}

###############################################################################
# NETWORK POLICIES
###############################################################################

validate_network_policies() {
  log "INFO" "Validating NetworkPolicies"

  local policy_count

  policy_count="$(
    kubectl get networkpolicy \
      -n "${PLATFORM_NAMESPACE}" \
      --no-headers 2>/dev/null \
      | wc -l
  )"

  if [[ "${policy_count}" -gt 0 ]]; then
    success "NetworkPolicies enforced"
  else
    failure "No NetworkPolicies detected"
  fi
}

###############################################################################
# GATEKEEPER VALIDATION
###############################################################################

validate_gatekeeper() {
  log "INFO" "Validating OPA Gatekeeper"

  if kubectl get pods \
    -n gatekeeper-system \
    | grep gatekeeper >/dev/null 2>&1; then
    success "OPA Gatekeeper operational"
  else
    failure "OPA Gatekeeper unavailable"
  fi
}

###############################################################################
# PROMETHEUS VALIDATION
###############################################################################

validate_prometheus() {
  log "INFO" "Validating Prometheus"

  if curl -sf "${PROMETHEUS_ENDPOINT}/-/healthy" >/dev/null 2>&1; then
    success "Prometheus healthy"
  else
    failure "Prometheus unhealthy"
  fi
}

###############################################################################
# GRAFANA VALIDATION
###############################################################################

validate_grafana() {
  log "INFO" "Validating Grafana"

  if curl -sf "${GRAFANA_ENDPOINT}/api/health" >/dev/null 2>&1; then
    success "Grafana healthy"
  else
    failure "Grafana unhealthy"
  fi
}

###############################################################################
# LOKI VALIDATION
###############################################################################

validate_loki() {
  log "INFO" "Validating Loki"

  if curl -sf "${LOKI_ENDPOINT}/ready" >/dev/null 2>&1; then
    success "Loki healthy"
  else
    failure "Loki unhealthy"
  fi
}

###############################################################################
# STORAGE VALIDATION
###############################################################################

validate_storage() {
  log "INFO" "Validating persistent storage"

  local pending_pvcs

  pending_pvcs="$(
    kubectl get pvc \
      -A \
      --no-headers \
      | grep -v Bound || true
  )"

  if [[ -z "${pending_pvcs}" ]]; then
    success "All PVCs bound"
  else
    failure "Unbound PVCs detected"
    echo "${pending_pvcs}"
  fi
}

###############################################################################
# INGRESS VALIDATION
###############################################################################

validate_ingress() {
  log "INFO" "Validating ingress configuration"

  if kubectl get ingress \
    -n "${PLATFORM_NAMESPACE}" >/dev/null 2>&1; then
    success "Ingress resources configured"
  else
    failure "Ingress resources missing"
  fi
}

###############################################################################
# TLS VALIDATION
###############################################################################

validate_tls_certificates() {
  log "INFO" "Validating TLS certificates"

  if kubectl get certificate \
    -A >/dev/null 2>&1; then
    success "TLS certificates configured"
  else
    failure "TLS certificates missing"
  fi
}

###############################################################################
# SECRET VALIDATION
###############################################################################

validate_secrets() {
  log "INFO" "Validating platform secrets"

  local required_secrets=(
    orchestration-engine-secrets
    workflow-engine-secrets
    ai-router-secrets
    autocto-tls-certificates
  )

  for secret in "${required_secrets[@]}"; do
    if kubectl get secret \
      "${secret}" \
      -n "${PLATFORM_NAMESPACE}" >/dev/null 2>&1; then
      success "Secret exists: ${secret}"
    else
      failure "Missing secret: ${secret}"
    fi
  done
}

###############################################################################
# SERVICE MESH VALIDATION
###############################################################################

validate_service_mesh() {
  log "INFO" "Validating service mesh"

  if kubectl get namespace istio-system >/dev/null 2>&1; then
    success "Istio namespace detected"
  else
    warn "Istio service mesh not installed"
  fi
}

###############################################################################
# AI ROUTER VALIDATION
###############################################################################

validate_ai_router() {
  log "INFO" "Validating AI router configuration"

  local configmap

  configmap="$(
    kubectl get configmap \
      ai-router-config \
      -n "${PLATFORM_NAMESPACE}" \
      -o jsonpath='{.metadata.name}' 2>/dev/null || true
  )"

  if [[ -n "${configmap}" ]]; then
    success "AI router configuration present"
  else
    failure "AI router configuration missing"
  fi
}

###############################################################################
# OBSERVABILITY METRICS
###############################################################################

validate_metrics_pipeline() {
  log "INFO" "Validating metrics pipeline"

  local metrics_targets

  metrics_targets="$(
    curl -sf \
      "${PROMETHEUS_ENDPOINT}/api/v1/targets" \
      | jq -r '.data.activeTargets | length' 2>/dev/null || echo 0
  )"

  if [[ "${metrics_targets}" -gt 0 ]]; then
    success "Metrics pipeline operational"
  else
    failure "Metrics pipeline unavailable"
  fi
}

###############################################################################
# GOVERNANCE VALIDATION
###############################################################################

validate_governance_controls() {
  log "INFO" "Validating governance controls"

  local violations

  violations="$(
    kubectl get constraints \
      -A 2>/dev/null || true
  )"

  if [[ -n "${violations}" ]]; then
    success "Governance controls active"
  else
    warn "No governance constraints detected"
  fi
}

###############################################################################
# SECURITY CONTEXT VALIDATION
###############################################################################

validate_security_contexts() {
  log "INFO" "Validating security contexts"

  local invalid_pods

  invalid_pods="$(
    kubectl get pods \
      -n "${PLATFORM_NAMESPACE}" \
      -o json \
      | jq -r '
          .items[]
          | select(
              .spec.securityContext.runAsNonRoot != true
            )
          | .metadata.name
        '
  )"

  if [[ -z "${invalid_pods}" ]]; then
    success "Security contexts compliant"
  else
    failure "Non-compliant security contexts detected"
    echo "${invalid_pods}"
  fi
}

###############################################################################
# REPORT GENERATION
###############################################################################

generate_report() {
  log "INFO" "Generating health report"

  cat <<EOF >> "${REPORT_FILE}"

###############################################################################
# AUTOCTO HEALTH REPORT
###############################################################################

Platform:
  ${PLATFORM_NAME}

Runtime:
  deterministic-orchestration

Governance:
  audit-safe

RuntimeClass:
  ${DEFAULT_RUNTIME_CLASS}

Timestamp:
  ${TIMESTAMP}

Total Checks:
  ${TOTAL_CHECKS}

Passed Checks:
  ${PASSED_CHECKS}

Failed Checks:
  ${FAILED_CHECKS}

HealthCheck Version:
  ${HEALTHCHECK_VERSION}

###############################################################################

EOF

  success "Health report generated: ${REPORT_FILE}"
}

###############################################################################
# SUMMARY
###############################################################################

print_summary() {
  cat <<EOF

###############################################################################
# AUTOCTO HEALTH CHECK SUMMARY
###############################################################################

Total Checks:
  ${TOTAL_CHECKS}

Passed:
  ${PASSED_CHECKS}

Failed:
  ${FAILED_CHECKS}

Runtime:
  deterministic-orchestration

Governance:
  audit-safe

RuntimeClass:
  ${DEFAULT_RUNTIME_CLASS}

Report File:
  ${REPORT_FILE}

Timestamp:
  ${TIMESTAMP}

###############################################################################

EOF
}

###############################################################################
# MAIN
###############################################################################

main() {
  rm -f "${REPORT_FILE}"

  log "INFO" "Starting AutoCTO platform health checks"

  validate_dependencies

  validate_cluster_connectivity

  validate_namespaces

  validate_runtime_class

  validate_deployments

  validate_pods

  validate_health_endpoints

  validate_resource_quotas

  validate_network_policies

  validate_gatekeeper

  validate_prometheus

  validate_grafana

  validate_loki

  validate_storage

  validate_ingress

  validate_tls_certificates

  validate_secrets

  validate_service_mesh

  validate_ai_router

  validate_metrics_pipeline

  validate_governance_controls

  validate_security_contexts

  generate_report

  print_summary

  if [[ "${FAILED_CHECKS}" -gt 0 ]]; then
    error "Platform health validation failed"
    exit 1
  fi

  success "AutoCTO platform health validation completed successfully"
}

###############################################################################
# EXECUTION
###############################################################################

main "$@"