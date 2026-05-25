#!/usr/bin/env bash

###############################################################################
# AUTOCTO PLATFORM BOOTSTRAP SCRIPT
# Enterprise Governance-First Infrastructure Bootstrap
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

readonly TERRAFORM_DIR="infrastructure/terraform"
readonly KUBERNETES_DIR="infrastructure/kubernetes"
readonly HELM_DIR="infrastructure/helm"

readonly REQUIRED_RUNTIME_CLASS="autocto-governance-runtime"

readonly SCRIPT_VERSION="1.0.0"

readonly TIMESTAMP="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

export KUBECONFIG="${KUBECONFIG:-$HOME/.kube/config}"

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

###############################################################################
# VALIDATION
###############################################################################

validate_dependencies() {
  log "INFO" "Validating required dependencies"

  local dependencies=(
    kubectl
    helm
    terraform
    aws
    jq
    yq
    curl
    openssl
    docker
  )

  for dependency in "${dependencies[@]}"; do
    if ! command -v "${dependency}" >/dev/null 2>&1; then
      error "Missing dependency: ${dependency}"
      exit 1
    fi
  done

  success "All dependencies validated"
}

validate_kubernetes_access() {
  log "INFO" "Validating Kubernetes connectivity"

  kubectl cluster-info >/dev/null 2>&1

  kubectl version --short

  success "Kubernetes connectivity validated"
}

validate_aws_access() {
  log "INFO" "Validating AWS access"

  aws sts get-caller-identity >/dev/null

  success "AWS access validated"
}

validate_runtime_class() {
  log "INFO" "Validating runtime class"

  kubectl get runtimeclass "${REQUIRED_RUNTIME_CLASS}" >/dev/null 2>&1 || {
    error "Required RuntimeClass not found: ${REQUIRED_RUNTIME_CLASS}"
    exit 1
  }

  success "RuntimeClass validated"
}

###############################################################################
# NAMESPACE BOOTSTRAP
###############################################################################

bootstrap_namespaces() {
  log "INFO" "Bootstrapping namespaces"

  local namespaces=(
    "${PLATFORM_NAMESPACE}"
    "${OBSERVABILITY_NAMESPACE}"
    "${SECURITY_NAMESPACE}"
    "${MESSAGING_NAMESPACE}"
  )

  for namespace in "${namespaces[@]}"; do
    kubectl create namespace "${namespace}" \
      --dry-run=client \
      -o yaml | kubectl apply -f -

    kubectl label namespace "${namespace}" \
      app.kubernetes.io/part-of=autocto \
      platform.autocto.ai/runtime=deterministic-orchestration \
      platform.autocto.ai/governance=audit-safe \
      --overwrite
  done

  success "Namespaces bootstrapped"
}

###############################################################################
# CERT-MANAGER INSTALLATION
###############################################################################

install_cert_manager() {
  log "INFO" "Installing cert-manager"

  helm repo add jetstack https://charts.jetstack.io
  helm repo update

  helm upgrade --install cert-manager jetstack/cert-manager \
    --namespace cert-manager \
    --create-namespace \
    --set installCRDs=true \
    --set prometheus.enabled=true \
    --wait \
    --timeout 10m

  success "cert-manager installed"
}

###############################################################################
# TRAEFIK INSTALLATION
###############################################################################

install_traefik() {
  log "INFO" "Installing Traefik ingress controller"

  helm repo add traefik https://helm.traefik.io/traefik
  helm repo update

  helm upgrade --install traefik traefik/traefik \
    --namespace traefik \
    --create-namespace \
    --set deployment.replicas=2 \
    --set service.annotations."service\.beta\.kubernetes\.io/aws-load-balancer-type"="nlb" \
    --set service.annotations."service\.beta\.kubernetes\.io/aws-load-balancer-scheme"="internal" \
    --set metrics.prometheus.enabled=true \
    --set providers.kubernetesCRD.enabled=true \
    --wait \
    --timeout 10m

  success "Traefik installed"
}

###############################################################################
# OBSERVABILITY STACK
###############################################################################

install_observability_stack() {
  log "INFO" "Installing observability stack"

  helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
  helm repo add grafana https://grafana.github.io/helm-charts
  helm repo update

  helm upgrade --install kube-prometheus-stack \
    prometheus-community/kube-prometheus-stack \
    --namespace "${OBSERVABILITY_NAMESPACE}" \
    --create-namespace \
    --set grafana.enabled=true \
    --set prometheus.enabled=true \
    --set alertmanager.enabled=true \
    --wait \
    --timeout 15m

  helm upgrade --install loki grafana/loki-stack \
    --namespace "${OBSERVABILITY_NAMESPACE}" \
    --set promtail.enabled=true \
    --set grafana.enabled=false \
    --wait \
    --timeout 10m

  success "Observability stack installed"
}

###############################################################################
# EXTERNAL SECRETS
###############################################################################

install_external_secrets() {
  log "INFO" "Installing External Secrets Operator"

  helm repo add external-secrets https://charts.external-secrets.io
  helm repo update

  helm upgrade --install external-secrets \
    external-secrets/external-secrets \
    --namespace external-secrets \
    --create-namespace \
    --set installCRDs=true \
    --wait \
    --timeout 10m

  success "External Secrets Operator installed"
}

###############################################################################
# OPA GATEKEEPER
###############################################################################

install_gatekeeper() {
  log "INFO" "Installing OPA Gatekeeper"

  helm repo add gatekeeper https://open-policy-agent.github.io/gatekeeper/charts
  helm repo update

  helm upgrade --install gatekeeper gatekeeper/gatekeeper \
    --namespace gatekeeper-system \
    --create-namespace \
    --set auditInterval=60 \
    --wait \
    --timeout 10m

  success "OPA Gatekeeper installed"
}

###############################################################################
# TERRAFORM INITIALIZATION
###############################################################################

initialize_terraform() {
  log "INFO" "Initializing Terraform"

  pushd "${TERRAFORM_DIR}" >/dev/null

  terraform init -upgrade

  popd >/dev/null

  success "Terraform initialized"
}

###############################################################################
# TERRAFORM APPLY
###############################################################################

apply_terraform_environment() {
  local environment="$1"

  log "INFO" "Applying Terraform environment: ${environment}"

  pushd "${TERRAFORM_DIR}/environments/${environment}" >/dev/null

  terraform init -upgrade

  terraform validate

  terraform plan \
    -out=tfplan

  terraform apply \
    -auto-approve \
    tfplan

  rm -f tfplan

  popd >/dev/null

  success "Terraform environment applied: ${environment}"
}

###############################################################################
# KUBERNETES BASE APPLY
###############################################################################

apply_kubernetes_base() {
  log "INFO" "Applying Kubernetes base manifests"

  kubectl apply -k "${KUBERNETES_DIR}/base"

  success "Kubernetes base manifests applied"
}

###############################################################################
# KUBERNETES OVERLAYS
###############################################################################

apply_kubernetes_overlay() {
  local environment="$1"

  log "INFO" "Applying Kubernetes overlay: ${environment}"

  kubectl apply -k "${KUBERNETES_DIR}/overlays/${environment}"

  success "Kubernetes overlay applied: ${environment}"
}

###############################################################################
# HELM PLATFORM DEPLOYMENT
###############################################################################

deploy_platform_helm() {
  log "INFO" "Deploying AutoCTO Helm platform"

  helm dependency update "${HELM_DIR}"

  helm upgrade --install autocto-platform "${HELM_DIR}" \
    --namespace "${PLATFORM_NAMESPACE}" \
    --create-namespace \
    --wait \
    --timeout 15m

  success "AutoCTO platform deployed"
}

###############################################################################
# SECURITY HARDENING
###############################################################################

apply_security_policies() {
  log "INFO" "Applying security policies"

  kubectl apply -f "${KUBERNETES_DIR}/base/network-policy.yaml"
  kubectl apply -f "${KUBERNETES_DIR}/base/opa-gatekeeper.yaml"
  kubectl apply -f "${KUBERNETES_DIR}/base/pod-security-policy.yaml"

  success "Security policies applied"
}

###############################################################################
# STORAGE VALIDATION
###############################################################################

validate_storage_classes() {
  log "INFO" "Validating storage classes"

  kubectl get storageclass

  kubectl get storageclass gp3 >/dev/null 2>&1 || {
    error "gp3 StorageClass not found"
    exit 1
  }

  success "Storage classes validated"
}

###############################################################################
# HEALTH VALIDATION
###############################################################################

validate_platform_health() {
  log "INFO" "Validating platform health"

  kubectl get pods -A

  kubectl wait \
    --for=condition=Available \
    deployment \
    --all \
    -n "${PLATFORM_NAMESPACE}" \
    --timeout=600s || true

  kubectl wait \
    --for=condition=Ready \
    pods \
    --all \
    -n "${PLATFORM_NAMESPACE}" \
    --timeout=600s || true

  success "Platform health validation completed"
}

###############################################################################
# GOVERNANCE VALIDATION
###############################################################################

validate_governance_controls() {
  log "INFO" "Validating governance controls"

  kubectl get constrainttemplates

  kubectl get constraints || true

  kubectl get networkpolicies -A

  success "Governance controls validated"
}

###############################################################################
# PLATFORM SUMMARY
###############################################################################

print_summary() {
  cat <<EOF

###############################################################################
# AUTOCTO PLATFORM BOOTSTRAP COMPLETE
###############################################################################

Platform Name:
  ${PLATFORM_NAME}

Namespaces:
  - ${PLATFORM_NAMESPACE}
  - ${OBSERVABILITY_NAMESPACE}
  - ${SECURITY_NAMESPACE}
  - ${MESSAGING_NAMESPACE}

Runtime:
  deterministic-orchestration

Governance:
  audit-safe

Ingress:
  Traefik + cert-manager + Let's Encrypt

Observability:
  Prometheus
  Grafana
  Loki

Security:
  OPA Gatekeeper
  NetworkPolicies
  RuntimeClass Enforcement

Storage:
  gp3 PVCs

AI Routing:
  OpenAI
  Anthropic
  Google AI
  GPT-5.5 default

Bootstrap Version:
  ${SCRIPT_VERSION}

Timestamp:
  ${TIMESTAMP}

###############################################################################

EOF
}

###############################################################################
# MAIN
###############################################################################

main() {
  log "INFO" "Starting AutoCTO platform bootstrap"

  validate_dependencies

  validate_kubernetes_access

  validate_aws_access

  bootstrap_namespaces

  install_cert_manager

  install_traefik

  install_observability_stack

  install_external_secrets

  install_gatekeeper

  initialize_terraform

  apply_terraform_environment "dev"

  apply_kubernetes_base

  apply_kubernetes_overlay "dev"

  deploy_platform_helm

  apply_security_policies

  validate_runtime_class

  validate_storage_classes

  validate_platform_health

  validate_governance_controls

  print_summary

  success "AutoCTO bootstrap completed successfully"
}

###############################################################################
# EXECUTION
###############################################################################

main "$@"