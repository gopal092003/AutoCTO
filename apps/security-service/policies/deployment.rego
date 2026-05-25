package autocto.security.deployment

=====================================================
# AUTOCTO DEPLOYMENT SECURITY POLICY
=====================================================

default allow = false

default block_deployment = false

default quarantine_artifact = false

default requires_security_approval = false

=====================================================
# METADATA
=====================================================

metadata := {
    "service": "security-service",
    "policy": "deployment.rego",
    "version": "1.0.0",
}

=====================================================
# SEVERITY CONSTANTS
=====================================================

critical_severity := "critical"

high_severity := "high"

medium_severity := "medium"

=====================================================
# DEPLOYMENT ALLOW RULE
=====================================================

allow {
    not block_deployment
    not quarantine_artifact
    not requires_security_approval
}

=====================================================
# BLOCK DEPLOYMENT RULES
=====================================================

block_deployment {
    critical_vulnerabilities_exist
}

block_deployment {
    unsigned_container_image
}

block_deployment {
    prohibited_base_image
}

block_deployment {
    privileged_container_requested
}

block_deployment {
    deployment_contains_secrets
}

block_deployment {
    failed_security_scan
}

block_deployment {
    malicious_dependency_detected
}

=====================================================
# QUARANTINE RULES
=====================================================

quarantine_artifact {
    malware_signature_detected
}

quarantine_artifact {
    tampered_sbom_detected
}

quarantine_artifact {
    suspicious_binary_detected
}

=====================================================
# SECURITY APPROVAL RULES
=====================================================

requires_security_approval {
    high_vulnerabilities_exist
}

requires_security_approval {
    production_deployment_with_warnings
}

requires_security_approval {
    external_network_exposure
}

requires_security_approval {
    sensitive_permissions_requested
}

=====================================================
# CRITICAL VULNERABILITIES
=====================================================

critical_vulnerabilities_exist {
    some finding in input.security_findings

    finding.severity == critical_severity
}

=====================================================
# HIGH VULNERABILITIES
=====================================================

high_vulnerabilities_exist {
    some finding in input.security_findings

    finding.severity == high_severity
}

=====================================================
# IMAGE SIGNATURE VALIDATION
=====================================================

unsigned_container_image {
    input.container.signature_verified == false
}

=====================================================
# PROHIBITED BASE IMAGES
=====================================================

prohibited_base_image {
    prohibited_images[
        input.container.base_image
    ]
}

prohibited_images := {
    "latest",
    "ubuntu:latest",
    "alpine:latest",
    "python:latest",
}

=====================================================
# PRIVILEGED CONTAINER VALIDATION
=====================================================

privileged_container_requested {
    input.container.privileged == true
}

privileged_container_requested {
    input.container.host_network == true
}

privileged_container_requested {
    input.container.host_pid_namespace == true
}

=====================================================
# SECRET DETECTION
=====================================================

deployment_contains_secrets {
    some secret in input.detected_secrets

    secret.valid == true
}

deployment_contains_secrets {
    some environment_variable in input.environment_variables

    contains(
        lower(environment_variable),
        "private_key",
    )
}

deployment_contains_secrets {
    some environment_variable in input.environment_variables

    contains(
        lower(environment_variable),
        "aws_secret",
    )
}

=====================================================
# SECURITY SCAN VALIDATION
=====================================================

failed_security_scan {
    input.scan_results.bandit.passed == false
}

failed_security_scan {
    input.scan_results.semgrep.passed == false
}

failed_security_scan {
    input.scan_results.safety.passed == false
}

=====================================================
# MALICIOUS DEPENDENCIES
=====================================================

malicious_dependency_detected {
    some dependency in input.dependencies

    dependency.blocked == true
}

malicious_dependency_detected {
    some dependency in input.dependencies

    dependency.typosquatting_detected == true
}

=====================================================
# MALWARE SIGNATURES
=====================================================

malware_signature_detected {
    some signature in input.detected_signatures

    signature.category == "malware"
}

malware_signature_detected {
    some signature in input.detected_signatures

    signature.category == "crypto_mining"
}

=====================================================
# SBOM VALIDATION
=====================================================

tampered_sbom_detected {
    input.sbom.signature_valid == false
}

tampered_sbom_detected {
    input.sbom.integrity_verified == false
}

=====================================================
# SUSPICIOUS BINARIES
=====================================================

suspicious_binary_detected {
    some binary in input.binaries

    binary.packed == true
}

suspicious_binary_detected {
    some binary in input.binaries

    binary.obfuscated == true
}

suspicious_binary_detected {
    some binary in input.binaries

    binary.unknown_origin == true
}

=====================================================
# PRODUCTION DEPLOYMENT WARNINGS
=====================================================

production_deployment_with_warnings {
    input.environment == "production"

    count(
        input.warning_findings,
    ) > 0
}

=====================================================
# EXTERNAL NETWORK EXPOSURE
=====================================================

external_network_exposure {
    some port in input.exposed_ports

    port.public == true

    not approved_public_ports[
        port.number
    ]
}

approved_public_ports := {
    80,
    443,
}

=====================================================
# SENSITIVE CAPABILITIES
=====================================================

sensitive_permissions_requested {
    some capability in input.container.capabilities

    capability == "CAP_SYS_ADMIN"
}

sensitive_permissions_requested {
    some capability in input.container.capabilities

    capability == "CAP_NET_ADMIN"
}

sensitive_permissions_requested {
    some capability in input.container.capabilities

    capability == "CAP_SYS_PTRACE"
}

=====================================================
# RESOURCE LIMIT VALIDATION
=====================================================

resource_limits_missing {
    input.container.resources.cpu_limit == ""

}

resource_limits_missing {
    input.container.resources.memory_limit == ""

}

=====================================================
# SAFE DEPLOYMENT CONDITIONS
=====================================================

safe_deployment {
    input.environment == "development"

    input.repository.trusted == true

    input.container.signature_verified == true
}

=====================================================
# AUDIT EVENT
=====================================================

audit_event := {
    "policy": metadata.policy,
    "service": metadata.service,
    "allow": allow,
    "block_deployment": block_deployment,
    "quarantine_artifact": quarantine_artifact,
    "requires_security_approval": requires_security_approval,
    "timestamp_utc": input.timestamp_utc,
}

=====================================================
# POLICY SNAPSHOT
=====================================================

snapshot := {
    "critical_vulnerabilities_exist": critical_vulnerabilities_exist,
    "high_vulnerabilities_exist": high_vulnerabilities_exist,
    "unsigned_container_image": unsigned_container_image,
    "privileged_container_requested": privileged_container_requested,
    "deployment_contains_secrets": deployment_contains_secrets,
    "failed_security_scan": failed_security_scan,
    "malicious_dependency_detected": malicious_dependency_detected,
    "quarantine_artifact": quarantine_artifact,
    "requires_security_approval": requires_security_approval,
}