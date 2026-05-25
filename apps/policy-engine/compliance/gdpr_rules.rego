package autocto.compliance.gdpr_rules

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

data_subject_id := object.get(
    input,
    "data_subject_id",
    "",
)

personal_data_detected := object.get(
    input,
    "personal_data_detected",
    false,
)

special_category_data := object.get(
    input,
    "special_category_data",
    false,
)

cross_border_transfer := object.get(
    input,
    "cross_border_transfer",
    false,
)

consent_obtained := object.get(
    input,
    "consent_obtained",
    false,
)

lawful_basis := object.get(
    input,
    "lawful_basis",
    "",
)

retention_policy_enabled := object.get(
    input,
    "retention_policy_enabled",
    false,
)

encryption_enabled := object.get(
    input,
    "encryption_enabled",
    false,
)

audit_logging_enabled := object.get(
    input,
    "audit_logging_enabled",
    false,
)

right_to_erasure_supported := object.get(
    input,
    "right_to_erasure_supported",
    false,
)

data_export_supported := object.get(
    input,
    "data_export_supported",
    false,
)

automated_decision_making := object.get(
    input,
    "automated_decision_making",
    false,
)

third_party_processing := object.get(
    input,
    "third_party_processing",
    false,
)

#####################################################
# VALID LAWFUL BASES
#####################################################

valid_lawful_bases := {
    "consent",
    "contract",
    "legal_obligation",
    "vital_interests",
    "public_task",
    "legitimate_interests",
}

#####################################################
# TRUSTED PRIVACY ROLES
#####################################################

trusted_privacy_roles := {
    "privacy_officer",
    "security_admin",
    "compliance_officer",
    "platform_admin",
}

#####################################################
# ALLOW RULE
#####################################################

allow {
    count(deny) == 0
}

#####################################################
# TENANT ISOLATION VALIDATION
#####################################################

deny contains reason {
    tenant_id == ""

    reason := (
        "tenant_id is required "
        "for GDPR compliance"
    )
}

deny contains reason {
    project_id == ""

    reason := (
        "project_id is required "
        "for GDPR compliance"
    )
}

#####################################################
# DATA SUBJECT VALIDATION
#####################################################

deny contains reason {
    personal_data_detected == true

    data_subject_id == ""

    reason := (
        "data_subject_id is required "
        "for personal data processing"
    )
}

#####################################################
# LAWFUL BASIS VALIDATION
#####################################################

deny contains reason {
    personal_data_detected == true

    lawful_basis == ""

    reason := (
        "lawful basis required "
        "for personal data processing"
    )
}

deny contains reason {
    personal_data_detected == true

    not valid_lawful_bases[
        lawful_basis
    ]

    reason := sprintf(
        "invalid lawful basis: %s",
        [lawful_basis],
    )
}

#####################################################
# CONSENT VALIDATION
#####################################################

deny contains reason {
    lawful_basis == "consent"

    consent_obtained == false

    reason := (
        "consent-based processing "
        "requires explicit consent"
    )
}

#####################################################
# SPECIAL CATEGORY DATA VALIDATION
#####################################################

deny contains reason {
    special_category_data == true

    encryption_enabled == false

    reason := (
        "special category data "
        "must be encrypted"
    )
}

deny contains reason {
    special_category_data == true

    audit_logging_enabled == false

    reason := (
        "special category data "
        "requires audit logging"
    )
}

#####################################################
# DATA RETENTION VALIDATION
#####################################################

deny contains reason {
    personal_data_detected == true

    retention_policy_enabled == false

    reason := (
        "retention policy required "
        "for personal data"
    )
}

#####################################################
# DATA SUBJECT RIGHTS VALIDATION
#####################################################

deny contains reason {
    personal_data_detected == true

    right_to_erasure_supported == false

    reason := (
        "right to erasure support "
        "is required"
    )
}

deny contains reason {
    personal_data_detected == true

    data_export_supported == false

    reason := (
        "data portability export "
        "support is required"
    )
}

#####################################################
# CROSS BORDER TRANSFER VALIDATION
#####################################################

deny contains reason {
    cross_border_transfer == true

    encryption_enabled == false

    reason := (
        "cross-border transfer requires "
        "encryption protection"
    )
}

deny contains reason {
    cross_border_transfer == true

    lawful_basis == ""

    reason := (
        "cross-border transfer requires "
        "validated lawful basis"
    )
}

#####################################################
# THIRD PARTY PROCESSING VALIDATION
#####################################################

deny contains reason {
    third_party_processing == true

    not trusted_privacy_roles[
        actor_role
    ]

    reason := (
        "third-party processing requires "
        "trusted privacy role"
    )
}

#####################################################
# AUTOMATED DECISION MAKING
#####################################################

deny contains reason {
    automated_decision_making == true

    audit_logging_enabled == false

    reason := (
        "automated decision making "
        "requires audit logging"
    )
}

deny contains reason {
    automated_decision_making == true

    lawful_basis == "consent"

    consent_obtained == false

    reason := (
        "automated decision making "
        "requires valid consent"
    )
}

#####################################################
# ACCESS CONTROL VALIDATION
#####################################################

deny contains reason {
    actor_id == ""

    reason := (
        "actor identity required "
        "for personal data access"
    )
}

deny contains reason {
    actor_role == "unknown"

    reason := (
        "actor role classification "
        "required for GDPR governance"
    )
}

#####################################################
# EXECUTION TRACEABILITY
#####################################################

deny contains reason {
    execution_id == ""

    request_type == "agent_execution"

    reason := (
        "execution trace identifier "
        "required for AI processing"
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    personal_data_detected == true

    warning := (
        "personal data processing detected"
    )
}

warnings contains warning {
    special_category_data == true

    warning := (
        "special category data processing active"
    )
}

warnings contains warning {
    cross_border_transfer == true

    warning := (
        "cross-border data transfer detected"
    )
}

warnings contains warning {
    automated_decision_making == true

    warning := (
        "automated decision making active"
    )
}

warnings contains warning {
    third_party_processing == true

    warning := (
        "third-party data processing active"
    )
}

#####################################################
# GDPR RECOMMENDATIONS
#####################################################

recommendations contains hint {
    personal_data_detected == true

    hint := (
        "data minimization review "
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
    audit_logging_enabled == true

    hint := (
        "long-term audit retention "
        "recommended"
    )
}

recommendations contains hint {
    automated_decision_making == true

    hint := (
        "human oversight review "
        "recommended"
    )
}

#####################################################
# GDPR ARTICLE REFERENCES
#####################################################

gdpr_articles := {
    "Article 5": "principles_of_processing",
    "Article 6": "lawfulness_of_processing",
    "Article 9": "special_category_data",
    "Article 15": "right_of_access",
    "Article 17": "right_to_erasure",
    "Article 20": "data_portability",
    "Article 22": "automated_decision_making",
    "Article 32": "security_of_processing",
    "Article 44": "cross_border_transfer",
}

#####################################################
# AUDIT METADATA
#####################################################

audit_metadata := {
    "request_type": request_type,
    "actor_role": actor_role,
    "lawful_basis": lawful_basis,
    "personal_data_detected": personal_data_detected,
    "special_category_data": special_category_data,
    "cross_border_transfer": cross_border_transfer,
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "gdpr_rules",
    "version": "1.0.0",
    "generated_by": "autocto",
    "framework": "GDPR",
    "category": "privacy_compliance",
}