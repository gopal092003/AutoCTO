# AutoCTO Bug Report

## Overview

Provide a concise summary of the issue.

---

# Environment

## Environment Type

- [ ] Development
- [ ] Staging
- [ ] Production
- [ ] Sandbox
- [ ] Local Kubernetes
- [ ] CI/CD Pipeline

---

## Platform Version

```text
Example:
v1.4.0
commit-sha
release-tag
```

---

## Runtime Information

### Runtime Class

```text
autocto-governance-runtime
```

### Kubernetes Version

```bash
kubectl version
```

### Cluster Provider

- [ ] AWS EKS
- [ ] Local Kind
- [ ] Minikube
- [ ] K3s
- [ ] Other

### Region

```text
Example:
us-east-1
```

---

# Affected Components

Select all affected components.

## Core Platform

- [ ] api-gateway
- [ ] orchestration-engine
- [ ] workflow-engine
- [ ] realtime-server
- [ ] deployment-service
- [ ] memory-service
- [ ] repo-service
- [ ] ai-router
- [ ] capability-registry
- [ ] tenancy-service

## Security & Governance

- [ ] policy-engine
- [ ] security-service
- [ ] OPA Gatekeeper
- [ ] Kyverno
- [ ] Vault
- [ ] External Secrets
- [ ] NetworkPolicies

## Observability

- [ ] Prometheus
- [ ] Grafana
- [ ] Loki
- [ ] OpenTelemetry
- [ ] Tempo
- [ ] Alertmanager

## Infrastructure

- [ ] Terraform
- [ ] Kubernetes
- [ ] Helm
- [ ] ArgoCD
- [ ] Traefik
- [ ] cert-manager

## Messaging & Storage

- [ ] Kafka
- [ ] NATS
- [ ] Redis Streams
- [ ] PostgreSQL
- [ ] S3
- [ ] Vector Index Service

---

# Severity

## Impact Level

- [ ] Critical
- [ ] High
- [ ] Medium
- [ ] Low

---

# Business Impact

Describe operational or customer impact.

### Example

- Production workflows blocked
- Governance policies bypassed
- Secret rotation failure
- AI routing degraded
- Deployment rollout failure

---

# Expected Behavior

Describe the expected platform behavior.

### Example

Workflow orchestration should complete successfully with deterministic replay enabled.

---

# Actual Behavior

Describe what actually happened.

### Example

Workflow execution entered crash loop after policy validation stage.

---

# Reproduction Steps

Provide deterministic reproduction steps.

1.
2.
3.

---

# Logs

## Application Logs

```text
Paste logs here
```

## Kubernetes Events

```bash
kubectl get events -A --sort-by=.metadata.creationTimestamp
```

```text
Paste output here
```

## Pod Status

```bash
kubectl get pods -A
```

```text
Paste output here
```

---

# Observability Evidence

## Prometheus Metrics

```text
Paste relevant metrics
```

## Grafana Dashboard References

```text
Example:
service-health.json
agent-metrics.json
slo.json
```

## Loki Queries

```text
Paste Loki query results
```

## Trace IDs

```text
Paste OpenTelemetry trace IDs
```

---

# Security & Governance Validation

## Governance Impact

- [ ] OPA policy violation
- [ ] RuntimeClass enforcement issue
- [ ] Secret management issue
- [ ] RBAC issue
- [ ] NetworkPolicy issue
- [ ] Audit logging issue
- [ ] Compliance concern
- [ ] No governance impact

---

## Security Context Validation

```yaml
runAsNonRoot: true
readOnlyRootFilesystem: true
allowPrivilegeEscalation: false
seccompProfile:
  type: RuntimeDefault
```

### Was the above security posture maintained?

- [ ] Yes
- [ ] No
- [ ] Unknown

---

# Deployment Metadata

## Deployment Strategy

- [ ] Rolling
- [ ] Canary
- [ ] Blue-Green
- [ ] Recreate

## Image Information

```text
ghcr.io/autocto/*
```

## Image Tag

```text
Example:
v1.2.3
```

### Was latest used?

- [ ] Yes
- [ ] No

---

# AI Runtime Context

## AI Provider

- [ ] OpenAI
- [ ] Anthropic
- [ ] Google AI
- [ ] Multi-provider fallback

## Model

```text
Example:
gpt-5.5
```

### AI Routing Failure?

- [ ] Yes
- [ ] No

---

# Infrastructure Context

## Terraform Module Impacted

- [ ] vpc
- [ ] eks
- [ ] rds
- [ ] redis
- [ ] s3
- [ ] cdn

## Kubernetes Overlay

- [ ] dev
- [ ] staging
- [ ] prod

---

# Screenshots / Artifacts

Attach screenshots, traces, logs, manifests, or governance reports if applicable.

---

# Possible Root Cause

Optional analysis.

Describe suspected root cause.

---

# Proposed Fix

Optional remediation proposal.

Describe possible remediation.

---

# Additional Context

Add any additional platform context, audit references, compliance references, or operational details.

```text
Additional information here.
```

---

# Governance Checklist

- [ ] RuntimeClass validated
- [ ] Audit evidence attached
- [ ] Security review completed
- [ ] Observability evidence included
- [ ] No latest tags involved
- [ ] Deterministic reproduction steps provided
- [ ] Rollback strategy identified
- [ ] Compliance impact reviewed

---

# Reporter Information

## Team

```text
Example:
Platform Engineering
Security Operations
AI Infrastructure
```

## Contact

```text
GitHub username / Slack handle / Email
```