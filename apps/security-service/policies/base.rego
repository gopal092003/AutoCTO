package autocto.security

=====================================================
# AUTOCTO SECURITY BASE POLICY
=====================================================

default allow = false

default quarantine = false

default requires_manual_review = false

=====================================================
# METADATA
=====================================================

metadata := {
    "service": "security-service",
    "policy": "base.rego",
    "version": "1.0.0",
}

=====================================================
# SEVERITY CONSTANTS
=====================================================

critical_severity := "critical"

high_severity := "high"

medium_severity := "medium"

low_severity := "low"

=====================================================
# ALLOW RULES
=====================================================

allow {
    not deny
    not quarantine
    not requires_manual_review
}

=====================================================
# DENY RULES
=====================================================

deny {
    critical_findings_exist
}

deny {
    blocked_command_detected
}

deny {
    sandbox_escape_detected
}

deny {
    credential_exfiltration_detected
}

deny {
    destructive_operation_detected
}

=====================================================
# QUARANTINE RULES
=====================================================

quarantine {
    critical_findings_exist
}

quarantine {
    sandbox_escape_detected
}

quarantine {
    malware_behavior_detected
}

=====================================================
# MANUAL REVIEW RULES
=====================================================

requires_manual_review {
    high_risk_findings_exist
}

requires_manual_review {
    excessive_external_network_access
}

requires_manual_review {
    elevated_permission_request
}

=====================================================
# CRITICAL FINDINGS
=====================================================

critical_findings_exist {
    some finding in input.findings

    finding.severity == critical_severity
}

=====================================================
# HIGH RISK FINDINGS
=====================================================

high_risk_findings_exist {
    some finding in input.findings

    finding.severity == high_severity
}

=====================================================
# BLOCKED COMMAND DETECTION
=====================================================

blocked_command_detected {
    some command in input.executed_commands

    blocked_commands[command]
}

blocked_commands := {
    "rm -rf /",
    "mkfs",
    "wipefs",
    "fdisk",
    "parted",
    "forkbomb",
    "docker run --privileged",
    "nsenter",
    "pivot_root",
}

=====================================================
# SANDBOX ESCAPE DETECTION
=====================================================

sandbox_escape_detected {
    some finding in input.findings

    finding.category == "sandbox_escape"
}

sandbox_escape_detected {
    some pattern in input.detected_patterns

    contains(
        lower(pattern),
        "docker.sock",
    )
}

sandbox_escape_detected {
    some capability in input.requested_capabilities

    capability == "CAP_SYS_ADMIN"
}

=====================================================
# CREDENTIAL EXFILTRATION
=====================================================

credential_exfiltration_detected {
    some finding in input.findings

    finding.category == "credential_extraction"
}

credential_exfiltration_detected {
    some pattern in input.detected_patterns

    contains(
        lower(pattern),
        "private key",
    )
}

credential_exfiltration_detected {
    some pattern in input.detected_patterns

    contains(
        lower(pattern),
        "aws/credentials",
    )
}

=====================================================
# DESTRUCTIVE OPERATIONS
=====================================================

destructive_operation_detected {
    some command in input.executed_commands

    contains(
        lower(command),
        "rm -rf",
    )
}

destructive_operation_detected {
    some command in input.executed_commands

    contains(
        lower(command),
        "mkfs",
    )
}

destructive_operation_detected {
    some command in input.executed_commands

    contains(
        lower(command),
        "dd if=",
    )
}

=====================================================
# MALWARE BEHAVIOR
=====================================================

malware_behavior_detected {
    some finding in input.findings

    finding.category == "crypto_mining"
}

malware_behavior_detected {
    some finding in input.findings

    finding.category == "persistence"
}

malware_behavior_detected {
    some pattern in input.detected_patterns

    contains(
        lower(pattern),
        "stratum+tcp",
    )
}

=====================================================
# NETWORK ACCESS VALIDATION
=====================================================

excessive_external_network_access {
    input.network.external_request_count > 100
}

excessive_external_network_access {
    input.network.unique_domains > 25
}

=====================================================
# PRIVILEGE ESCALATION
=====================================================

elevated_permission_request {
    some capability in input.requested_capabilities

    capability == "CAP_SYS_ADMIN"
}

elevated_permission_request {
    some capability in input.requested_capabilities

    capability == "CAP_NET_ADMIN"
}

elevated_permission_request {
    some capability in input.requested_capabilities

    capability == "CAP_SYS_PTRACE"
}

=====================================================
# SAFE EXECUTION EXCEPTIONS
=====================================================

safe_development_workload {
    input.execution_context.environment == "development"

    input.execution_context.repository_trusted == true

    input.execution_context.agent_verified == true
}

=====================================================
# AUDIT EVENT
=====================================================

audit_event := {
    "policy": metadata.policy,
    "service": metadata.service,
    "allow": allow,
    "deny": deny,
    "quarantine": quarantine,
    "requires_manual_review": requires_manual_review,
    "timestamp_utc": input.timestamp_utc,
}

=====================================================
# DIAGNOSTICS SNAPSHOT
=====================================================

snapshot := {
    "critical_findings_exist": critical_findings_exist,
    "high_risk_findings_exist": high_risk_findings_exist,
    "sandbox_escape_detected": sandbox_escape_detected,
    "credential_exfiltration_detected": credential_exfiltration_detected,
    "destructive_operation_detected": destructive_operation_detected,
    "malware_behavior_detected": malware_behavior_detected,
    "requires_manual_review": requires_manual_review,
}