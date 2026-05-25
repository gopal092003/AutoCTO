package autocto.compliance.soc2_controls

#####################################################
# DEFAULT POLICY
#####################################################

default allow = false

default deny = []

default warnings = []

#####################################################
# INPUTS
#####################################################

tenant_id := object.get(
    input,
    "tenant_id",
    "",
)

project_id := object.get(
    input,
    "project_id",
    "",
)

execution_id := object.get(
    input,
    "execution_id",
    "",
)

service_name := object.get(
    input,
    "service_name",
    "",
)

environment := object.get(
    input,
    "environment",
    "development",
)

actor_id := object.get(
    input,
    "actor_id",
    "",
)

actor_role := object.get(
    input,
    "actor_role",
    "unknown",
)

request_type := object.get(
    input,
    "request_type",
    "unknown",
)

contains_sensitive_data := object.get(
    input,
    "contains_sensitive_data",
    false,
)

audit_logging_enabled := object.get(
    input,
    "audit_logging_enabled",
    false,
)

encryption_enabled := object.get(
    input,
    "encryption_enabled",
    false,
)

mfa_enabled := object.get(
    input,
    "mfa_enabled",
    false,
)

backup_enabled := object.get(
    input,
    "backup_enabled",
    false,
)

retention_policy_enabled := object.get(
    input,
    "retention_policy_enabled",
    false,
)

sandbox_isolation_enabled := object.get(
    input,
    "sandbox_isolation_enabled",
    false,
)

network_restrictions_enabled := object.get(
    input,
    "network_restrictions_enabled",
    false,
)

third_party_access := object.get(
    input,
    "third_party_access",
    false,
)

deployment_approved := object.get(
    input,
    "deployment_approved",
    false,
)

#####################################################
# TRUSTED ROLES
#####################################################

trusted_roles := {
    "security_admin",
    "platform_admin",
    "compliance_officer",
    "deployment_manager",
}

#####################################################
# ALLOW RULE
#####################################################

allow {
    count(deny) == 0
}

#####################################################
# IDENTITY AND ACCESS MANAGEMENT
#####################################################

deny contains reason {
    actor_id == ""

    reason := (
        "actor identity is required "
        "for SOC2 compliance"
    )
}

deny contains reason {
    mfa_enabled == false

    environment == "production"

    reason := (
        "MFA is required for "
        "production access"
    )
}

deny contains reason {
    actor_role == "unknown"

    reason := (
        "actor role classification "
        "is required"
    )
}

#####################################################
# AUDIT LOGGING CONTROLS
#####################################################

deny contains reason {
    audit_logging_enabled == false

    environment == "production"

    reason := (
        "audit logging must be enabled "
        "in production"
    )
}

deny contains reason {
    contains_sensitive_data == true

    audit_logging_enabled == false

    reason := (
        "sensitive data access requires "
        "audit logging"
    )
}

#####################################################
# ENCRYPTION CONTROLS
#####################################################

deny contains reason {
    encryption_enabled == false

    contains_sensitive_data == true

    reason := (
        "sensitive data must be "
        "encrypted"
    )
}

deny contains reason {
    encryption_enabled == false

    environment == "production"

    reason := (
        "encryption is mandatory "
        "in production"
    )
}

#####################################################
# DATA RETENTION CONTROLS
#####################################################

deny contains reason {
    retention_policy_enabled == false

    contains_sensitive_data == true

    reason := (
        "retention policy is required "
        "for sensitive data"
    )
}

#####################################################
# BACKUP CONTROLS
#####################################################

deny contains reason {
    backup_enabled == false

    environment == "production"

    reason := (
        "backup policies are required "
        "for production systems"
    )
}

#####################################################
# SANDBOX ISOLATION CONTROLS
#####################################################

deny contains reason {
    sandbox_isolation_enabled == false

    request_type == "agent_execution"

    reason := (
        "sandbox isolation required "
        "for autonomous execution"
    )
}

#####################################################
# NETWORK SECURITY CONTROLS
#####################################################

deny contains reason {
    network_restrictions_enabled == false

    environment == "production"

    reason := (
        "network restrictions required "
        "for production workloads"
    )
}

#####################################################
# THIRD PARTY ACCESS CONTROLS
#####################################################

deny contains reason {
    third_party_access == true

    not trusted_roles[
        actor_role
    ]

    reason := (
        "third-party access requires "
        "trusted role"
    )
}

#####################################################
# DEPLOYMENT GOVERNANCE
#####################################################

deny contains reason {
    environment == "production"

    deployment_approved == false

    reason := (
        "production deployment requires "
        "approval workflow"
    )
}

#####################################################
# TENANT ISOLATION CONTROLS
#####################################################

deny contains reason {
    tenant_id == ""

    reason := (
        "tenant isolation metadata "
        "is required"
    )
}

deny contains reason {
    project_id == ""

    reason := (
        "project isolation metadata "
        "is required"
    )
}

#####################################################
# EXECUTION TRACEABILITY
#####################################################

deny contains reason {
    request_type == "agent_execution"

    execution_id == ""

    reason := (
        "execution trace identifier "
        "is required"
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    contains_sensitive_data == true

    warning := (
        "sensitive data processing detected"
    )
}

warnings contains warning {
    third_party_access == true

    warning := (
        "third-party access active"
    )
}

warnings contains warning {
    environment == "production"

    warning := (
        "production environment controls active"
    )
}

warnings contains warning {
    request_type == "agent_execution"

    warning := (
        "autonomous execution event detected"
    )
}

#####################################################
# COMPLIANCE RECOMMENDATIONS
#####################################################

recommendations contains hint {
    audit_logging_enabled == true

    hint := (
        "centralized audit retention "
        "recommended"
    )
}

recommendations contains hint {
    encryption_enabled == true

    hint := (
        "periodic encryption key rotation "
        "recommended"
    )
}

recommendations contains hint {
    sandbox_isolation_enabled == true

    hint := (
        "sandbox telemetry monitoring "
        "recommended"
    )
}

recommendations contains hint {
    environment == "production"

    hint := (
        "continuous compliance validation "
        "recommended"
    )
}

#####################################################
# SOC2 CONTROL MAPPINGS
#####################################################

control_mappings := {
    "CC6.1": "logical_and_physical_access_controls",
    "CC6.6": "logical_access_security_software",
    "CC7.2": "system_monitoring",
    "CC7.3": "change_management",
    "CC8.1": "change_control_processes",
    "A1.2": "availability_monitoring",
}

#####################################################
# AUDIT METADATA
#####################################################

audit_metadata := {
    "service_name": service_name,
    "environment": environment,
    "request_type": request_type,
    "actor_role": actor_role,
    "contains_sensitive_data": contains_sensitive_data,
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "soc2_controls",
    "version": "1.0.0",
    "generated_by": "autocto",
    "framework": "SOC2",
    "category": "compliance_governance",
}