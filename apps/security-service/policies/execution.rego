package autocto.security.execution

=====================================================
# AUTOCTO EXECUTION SECURITY POLICY
=====================================================

default allow_execution = false

default terminate_execution = false

default quarantine_runtime = false

default requires_human_approval = false

=====================================================
# METADATA
=====================================================

metadata := {
    "service": "security-service",
    "policy": "execution.rego",
    "version": "1.0.0",
}

=====================================================
# SEVERITY CONSTANTS
=====================================================

critical_severity := "critical"

high_severity := "high"

medium_severity := "medium"

=====================================================
# EXECUTION ALLOW RULE
=====================================================

allow_execution {
    not terminate_execution
    not quarantine_runtime
    not requires_human_approval
}

=====================================================
# TERMINATION RULES
=====================================================

terminate_execution {
    sandbox_escape_attempt_detected
}

terminate_execution {
    privilege_escalation_detected
}

terminate_execution {
    destructive_command_detected
}

terminate_execution {
    runtime_secret_exfiltration_detected
}

terminate_execution {
    malicious_network_activity_detected
}

terminate_execution {
    prohibited_syscall_detected
}

=====================================================
# QUARANTINE RULES
=====================================================

quarantine_runtime {
    malware_behavior_detected
}

quarantine_runtime {
    suspicious_binary_execution
}

quarantine_runtime {
    repeated_policy_violations
}

=====================================================
# HUMAN APPROVAL RULES
=====================================================

requires_human_approval {
    elevated_runtime_capabilities_requested
}

requires_human_approval {
    external_network_access_requested
}

requires_human_approval {
    high_risk_execution_context
}

=====================================================
# SANDBOX ESCAPE DETECTION
=====================================================

sandbox_escape_attempt_detected {
    some finding in input.runtime_findings

    finding.category == "sandbox_escape"
}

sandbox_escape_attempt_detected {
    some syscall in input.syscalls

    prohibited_namespace_syscalls[
        syscall.name
    ]
}

prohibited_namespace_syscalls := {
    "setns",
    "unshare",
    "pivot_root",
    "mount",
}

=====================================================
# PRIVILEGE ESCALATION
=====================================================

privilege_escalation_detected {
    some command in input.executed_commands

    contains(
        lower(command),
        "sudo",
    )
}

privilege_escalation_detected {
    some command in input.executed_commands

    contains(
        lower(command),
        "chmod 777",
    )
}

privilege_escalation_detected {
    some capability in input.requested_capabilities

    capability == "CAP_SYS_ADMIN"
}

=====================================================
# DESTRUCTIVE COMMANDS
=====================================================

destructive_command_detected {
    some command in input.executed_commands

    contains(
        lower(command),
        "rm -rf",
    )
}

destructive_command_detected {
    some command in input.executed_commands

    contains(
        lower(command),
        "mkfs",
    )
}

destructive_command_detected {
    some command in input.executed_commands

    contains(
        lower(command),
        "wipefs",
    )
}

=====================================================
# SECRET EXFILTRATION
=====================================================

runtime_secret_exfiltration_detected {
    some finding in input.runtime_findings

    finding.category == "credential_extraction"
}

runtime_secret_exfiltration_detected {
    some outbound_request in input.network_activity

    outbound_request.contains_sensitive_data == true
}

=====================================================
# MALICIOUS NETWORK ACTIVITY
=====================================================

malicious_network_activity_detected {
    some outbound_request in input.network_activity

    outbound_request.destination_classification == "blocked"
}

malicious_network_activity_detected {
    some outbound_request in input.network_activity

    outbound_request.destination_ip == "169.254.169.254"
}

malicious_network_activity_detected {
    some outbound_request in input.network_activity

    outbound_request.destination_type == "tor_exit_node"
}

=====================================================
# PROHIBITED SYSCALLS
=====================================================

prohibited_syscall_detected {
    some syscall in input.syscalls

    prohibited_syscalls[
        syscall.name
    ]
}

prohibited_syscalls := {
    "ptrace",
    "kexec_load",
    "init_module",
    "delete_module",
    "reboot",
}

=====================================================
# MALWARE BEHAVIOR
=====================================================

malware_behavior_detected {
    some finding in input.runtime_findings

    finding.category == "crypto_mining"
}

malware_behavior_detected {
    some process in input.process_tree

    contains(
        lower(process.command),
        "xmrig",
    )
}

malware_behavior_detected {
    some process in input.process_tree

    contains(
        lower(process.command),
        "stratum",
    )
}

=====================================================
# SUSPICIOUS BINARIES
=====================================================

suspicious_binary_execution {
    some binary in input.executed_binaries

    binary.unknown_origin == true
}

suspicious_binary_execution {
    some binary in input.executed_binaries

    binary.signature_verified == false
}

=====================================================
# POLICY VIOLATION THRESHOLD
=====================================================

repeated_policy_violations {
    input.execution_metrics.policy_violations > 5
}

=====================================================
# ELEVATED CAPABILITIES
=====================================================

elevated_runtime_capabilities_requested {
    some capability in input.requested_capabilities

    capability == "CAP_SYS_ADMIN"
}

elevated_runtime_capabilities_requested {
    some capability in input.requested_capabilities

    capability == "CAP_NET_ADMIN"
}

elevated_runtime_capabilities_requested {
    some capability in input.requested_capabilities

    capability == "CAP_SYS_PTRACE"
}

=====================================================
# NETWORK ACCESS REQUESTS
=====================================================

external_network_access_requested {
    input.network_policy.allow_external_egress == true
}

external_network_access_requested {
    count(
        input.network_activity,
    ) > 50
}

=====================================================
# HIGH RISK EXECUTION CONTEXT
=====================================================

high_risk_execution_context {
    input.execution_context.environment == "production"
}

high_risk_execution_context {
    input.execution_context.multi_tenant == true
}

high_risk_execution_context {
    input.execution_context.repository_untrusted == true
}

=====================================================
# RESOURCE ABUSE
=====================================================

resource_abuse_detected {
    input.resource_usage.cpu_percent > 95
}

resource_abuse_detected {
    input.resource_usage.memory_percent > 95
}

resource_abuse_detected {
    input.resource_usage.process_count > 250
}

=====================================================
# EXECUTION TIME LIMITS
=====================================================

execution_timeout_detected {
    input.execution_metrics.runtime_seconds >
    input.execution_policy.max_runtime_seconds
}

=====================================================
# SAFE EXECUTION CONDITIONS
=====================================================

safe_execution {
    input.execution_context.environment == "development"

    input.execution_context.agent_verified == true

    input.execution_context.repository_trusted == true
}

=====================================================
# AUDIT EVENT
=====================================================

audit_event := {
    "policy": metadata.policy,
    "service": metadata.service,
    "allow_execution": allow_execution,
    "terminate_execution": terminate_execution,
    "quarantine_runtime": quarantine_runtime,
    "requires_human_approval": requires_human_approval,
    "timestamp_utc": input.timestamp_utc,
}

=====================================================
# POLICY SNAPSHOT
=====================================================

snapshot := {
    "sandbox_escape_attempt_detected": sandbox_escape_attempt_detected,
    "privilege_escalation_detected": privilege_escalation_detected,
    "destructive_command_detected": destructive_command_detected,
    "runtime_secret_exfiltration_detected": runtime_secret_exfiltration_detected,
    "malicious_network_activity_detected": malicious_network_activity_detected,
    "prohibited_syscall_detected": prohibited_syscall_detected,
    "malware_behavior_detected": malware_behavior_detected,
    "resource_abuse_detected": resource_abuse_detected,
    "execution_timeout_detected": execution_timeout_detected,
    "terminate_execution": terminate_execution,
    "quarantine_runtime": quarantine_runtime,
    "requires_human_approval": requires_human_approval,
}