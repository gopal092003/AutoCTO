package autocto.compliance.iso27001_controls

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

information_classification := object.get(
    input,
    "information_classification",
    "internal",
)

access_review_enabled := object.get(
    input,
    "access_review_enabled",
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

backup_enabled := object.get(
    input,
    "backup_enabled",
    false,
)

incident_response_enabled := object.get(
    input,
    "incident_response_enabled",
    false,
)

business_continuity_enabled := object.get(
    input,
    "business_continuity_enabled",
    false,
)

sandbox_isolation_enabled := object.get(
    input,
    "sandbox_isolation_enabled",
    false,
)

network_segmentation_enabled := object.get(
    input,
    "network_segmentation_enabled",
    false,
)

vulnerability_scanning_enabled := object.get(
    input,
    "vulnerability_scanning_enabled",
    false,
)

change_management_enabled := object.get(
    input,
    "change_management_enabled",
    false,
)

deployment_approved := object.get(
    input,
    "deployment_approved",
    false,
)

third_party_access := object.get(
    input,
    "third_party_access",
    false,
)

mfa_enabled := object.get(
    input,
    "mfa_enabled",
    false,
)

#####################################################
# TRUSTED SECURITY ROLES
#####################################################

trusted_security_roles := {
    "security_admin",
    "platform_admin",
    "compliance_officer",
    "deployment_manager",
    "incident_responder",
}

#####################################################
# VALID INFORMATION CLASSIFICATIONS
#####################################################

valid_classifications := {
    "public",
    "internal",
    "confidential",
    "restricted",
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
        "for ISO27001 compliance"
    )
}

deny contains reason {
    actor_role == "unknown"

    reason := (
        "actor role classification "
        "is required"
    )
}

deny contains reason {
    mfa_enabled == false

    environment == "production"

    reason := (
        "MFA is required "
        "for production access"
    )
}

deny contains reason {
    access_review_enabled == false

    environment == "production"

    reason := (
        "periodic access reviews "
        "must be enabled"
    )
}

#####################################################
# INFORMATION CLASSIFICATION
#####################################################

deny contains reason {
    not valid_classifications[
        information_classification
    ]

    reason := sprintf(
        "invalid information classification: %s",
        [information_classification],
    )
}

deny contains reason {
    information_classification == "restricted"

    encryption_enabled == false

    reason := (
        "restricted information "
        "must be encrypted"
    )
}

#####################################################
# AUDIT LOGGING CONTROLS
#####################################################

deny contains reason {
    audit_logging_enabled == false

    environment == "production"

    reason := (
        "audit logging required "
        "for production workloads"
    )
}

deny contains reason {
    contains_sensitive_data == true

    audit_logging_enabled == false

    reason := (
        "sensitive data processing "
        "requires audit logging"
    )
}

#####################################################
# ENCRYPTION CONTROLS
#####################################################

deny contains reason {
    contains_sensitive_data == true

    encryption_enabled == false

    reason := (
        "sensitive information "
        "must be encrypted"
    )
}

#####################################################
# BACKUP AND RECOVERY CONTROLS
#####################################################

deny contains reason {
    backup_enabled == false

    environment == "production"

    reason := (
        "backup policies required "
        "for production systems"
    )
}

deny contains reason {
    business_continuity_enabled == false

    environment == "production"

    reason := (
        "business continuity controls "
        "must be enabled"
    )
}

#####################################################
# INCIDENT RESPONSE CONTROLS
#####################################################

deny contains reason {
    incident_response_enabled == false

    environment == "production"

    reason := (
        "incident response capability "
        "is required"
    )
}

#####################################################
# SANDBOX SECURITY CONTROLS
#####################################################

deny contains reason {
    request_type == "agent_execution"

    sandbox_isolation_enabled == false

    reason := (
        "sandbox isolation required "
        "for autonomous execution"
    )
}

#####################################################
# NETWORK SECURITY CONTROLS
#####################################################

deny contains reason {
    network_segmentation_enabled == false

    environment == "production"

    reason := (
        "network segmentation required "
        "for production workloads"
    )
}

#####################################################
# VULNERABILITY MANAGEMENT
#####################################################

deny contains reason {
    vulnerability_scanning_enabled == false

    environment == "production"

    reason := (
        "vulnerability scanning "
        "must be enabled"
    )
}

#####################################################
# CHANGE MANAGEMENT CONTROLS
#####################################################

deny contains reason {
    change_management_enabled == false

    environment == "production"

    reason := (
        "change management process "
        "is required"
    )
}

deny contains reason {
    deployment_approved == false

    environment == "production"

    reason := (
        "production deployment requires "
        "approval workflow"
    )
}

#####################################################
# THIRD PARTY ACCESS CONTROLS
#####################################################

deny contains reason {
    third_party_access == true

    not trusted_security_roles[
        actor_role
    ]

    reason := (
        "third-party access requires "
        "trusted security role"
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
        "execution traceability "
        "is required"
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    contains_sensitive_data == true

    warning := (
        "sensitive information processing active"
    )
}

warnings contains warning {
    third_party_access == true

    warning := (
        "third-party access session active"
    )
}

warnings contains warning {
    request_type == "agent_execution"

    warning := (
        "autonomous execution workflow active"
    )
}

warnings contains warning {
    environment == "production"

    warning := (
        "production security controls active"
    )
}

#####################################################
# SECURITY RECOMMENDATIONS
#####################################################

recommendations contains hint {
    encryption_enabled == true

    hint := (
        "periodic encryption key rotation "
        "recommended"
    )
}

recommendations contains hint {
    audit_logging_enabled == true

    hint := (
        "centralized SIEM integration "
        "recommended"
    )
}

recommendations contains hint {
    sandbox_isolation_enabled == true

    hint := (
        "runtime behavioral monitoring "
        "recommended"
    )
}

recommendations contains hint {
    vulnerability_scanning_enabled == true

    hint := (
        "continuous vulnerability scanning "
        "recommended"
    )
}

#####################################################
# ISO27001 CONTROL REFERENCES
#####################################################

iso27001_controls := {
    "A.5.1": "information_security_policies",
    "A.5.15": "access_control",
    "A.5.23": "information_security_for_cloud_services",
    "A.8.12": "data_leakage_prevention",
    "A.8.15": "logging",
    "A.8.16": "monitoring_activities",
    "A.8.23": "web_filtering",
    "A.8.28": "secure_coding",
    "A.8.7": "protection_against_malware",
    "A.5.30": "ict_readiness_for_business_continuity",
}

#####################################################
# AUDIT METADATA
#####################################################

audit_metadata := {
    "service_name": service_name,
    "environment": environment,
    "request_type": request_type,
    "actor_role": actor_role,
    "information_classification": information_classification,
    "contains_sensitive_data": contains_sensitive_data,
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "iso27001_controls",
    "version": "1.0.0",
    "generated_by": "autocto",
    "framework": "ISO27001",
    "category": "information_security_management",
}