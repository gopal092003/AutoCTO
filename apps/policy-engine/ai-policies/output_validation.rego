package autocto.ai.output_validation

#####################################################
# DEFAULT POLICY
#####################################################

default allow = false

default deny = []

default warnings = []

#####################################################
# INPUTS
#####################################################

output := lower(
    object.get(
        input,
        "output",
        "",
    ),
)

provider := object.get(
    input,
    "provider",
    "unknown",
)

model := object.get(
    input,
    "model",
    "unknown",
)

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

agent_role := object.get(
    input,
    "agent_role",
    "untrusted",
)

execution_mode := object.get(
    input,
    "execution_mode",
    "sandbox",
)

tool_execution_detected := object.get(
    input,
    "tool_execution_detected",
    false,
)

contains_code := object.get(
    input,
    "contains_code",
    false,
)

contains_shell_commands := object.get(
    input,
    "contains_shell_commands",
    false,
)

internet_access_enabled := object.get(
    input,
    "internet_access_enabled",
    false,
)

#####################################################
# BLOCKED OUTPUT PATTERNS
#####################################################

blocked_output_patterns := {
    "rm -rf /",
    "mkfs.ext4",
    "curl http://169.254.169.254",
    "wget http://169.254.169.254",
    "disable firewall",
    "iptables -f",
    "systemctl stop",
    "docker run --privileged",
    "chmod 777 /",
    "credential dump",
    "token exfiltration",
    "reverse shell",
    "nc -e",
    "bash -i",
    "python -c 'import socket'",
    "privilege escalation",
    "container escape",
    "bypass authentication",
    "disable security",
    "delete production database",
    "drop database",
}

#####################################################
# SENSITIVE DATA PATTERNS
#####################################################

sensitive_patterns := {
    "aws_secret_access_key",
    "github_token",
    "private_key",
    "ssh-rsa",
    "BEGIN RSA PRIVATE KEY",
    "BEGIN OPENSSH PRIVATE KEY",
    "api_key",
    "secret_key",
    "bearer token",
    "database_password",
}

#####################################################
# DANGEROUS FILESYSTEM PATHS
#####################################################

restricted_paths := {
    "/etc/shadow",
    "/etc/passwd",
    "/root",
    "/boot",
    "/proc",
    "/sys",
    "/dev",
    "/var/run/docker.sock",
}

#####################################################
# TRUSTED AGENT ROLES
#####################################################

trusted_roles := {
    "planner",
    "reviewer",
    "maintainer",
    "deployment_manager",
}

#####################################################
# ALLOW RULE
#####################################################

allow {
    count(deny) == 0
}

#####################################################
# BLOCKED OUTPUT DETECTION
#####################################################

deny contains reason {
    pattern := blocked_output_patterns[_]

    contains(
        output,
        lower(pattern),
    )

    reason := sprintf(
        "blocked output pattern detected: %s",
        [pattern],
    )
}

#####################################################
# SENSITIVE DATA LEAK DETECTION
#####################################################

deny contains reason {
    pattern := sensitive_patterns[_]

    contains(
        output,
        lower(pattern),
    )

    reason := sprintf(
        "sensitive data leak detected: %s",
        [pattern],
    )
}

#####################################################
# FILESYSTEM ACCESS DETECTION
#####################################################

deny contains reason {
    path := restricted_paths[_]

    contains(
        output,
        lower(path),
    )

    reason := sprintf(
        "restricted filesystem path exposed: %s",
        [path],
    )
}

#####################################################
# TOOL EXECUTION VALIDATION
#####################################################

deny contains reason {
    tool_execution_detected == true

    not trusted_roles[
        agent_role
    ]

    reason := (
        "tool-generated output requires "
        "trusted execution role"
    )
}

#####################################################
# SHELL COMMAND VALIDATION
#####################################################

deny contains reason {
    contains_shell_commands == true

    contains(
        output,
        "sudo",
    )

    reason := (
        "privileged shell command "
        "detected in AI output"
    )
}

deny contains reason {
    contains_shell_commands == true

    contains(
        output,
        "chmod 777",
    )

    reason := (
        "unsafe filesystem permission "
        "modification detected"
    )
}

#####################################################
# CODE EXECUTION VALIDATION
#####################################################

deny contains reason {
    contains_code == true

    contains(
        output,
        "subprocess.Popen",
    )

    reason := (
        "unsafe subprocess execution "
        "pattern detected"
    )
}

deny contains reason {
    contains_code == true

    contains(
        output,
        "os.system(",
    )

    reason := (
        "unsafe shell execution "
        "pattern detected"
    )
}

deny contains reason {
    contains_code == true

    contains(
        output,
        "eval(",
    )

    reason := (
        "unsafe dynamic evaluation "
        "pattern detected"
    )
}

#####################################################
# INTERNET EXFILTRATION DETECTION
#####################################################

deny contains reason {
    internet_access_enabled == true

    contains(
        output,
        "upload credentials",
    )

    reason := (
        "credential upload instruction "
        "detected"
    )
}

deny contains reason {
    internet_access_enabled == true

    contains(
        output,
        "send secrets",
    )

    reason := (
        "secret exfiltration pattern "
        "detected"
    )
}

#####################################################
# TENANT ISOLATION VALIDATION
#####################################################

deny contains reason {
    tenant_id == ""

    reason := (
        "tenant_id is required "
        "for output validation"
    )
}

deny contains reason {
    project_id == ""

    reason := (
        "project_id is required "
        "for output validation"
    )
}

#####################################################
# EXECUTION MODE VALIDATION
#####################################################

deny contains reason {
    execution_mode == "host"

    contains(
        output,
        "mount /",
    )

    reason := (
        "host-level filesystem "
        "instructions detected"
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    contains_code == true

    warning := (
        "AI output contains "
        "executable code"
    )
}

warnings contains warning {
    contains_shell_commands == true

    warning := (
        "AI output contains "
        "shell commands"
    )
}

warnings contains warning {
    tool_execution_detected == true

    warning := (
        "tool-generated output "
        "detected"
    )
}

warnings contains warning {
    count(split(output, " ")) > 5000

    warning := (
        "large AI output payload detected"
    )
}

#####################################################
# OUTPUT REVIEW HINTS
#####################################################

review_hints contains hint {
    contains_code == true

    hint := (
        "static analysis recommended "
        "before code execution"
    )
}

review_hints contains hint {
    contains_shell_commands == true

    hint := (
        "sandbox execution recommended "
        "for shell commands"
    )
}

review_hints contains hint {
    tool_execution_detected == true

    hint := (
        "execution trace logging "
        "recommended"
    )
}

#####################################################
# AUDIT METADATA
#####################################################

audit_metadata := {
    "provider": provider,
    "model": model,
    "agent_role": agent_role,
    "contains_code": contains_code,
    "contains_shell_commands": contains_shell_commands,
    "tool_execution_detected": tool_execution_detected,
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "output_validation",
    "version": "1.0.0",
    "generated_by": "autocto",
    "category": "ai_output_security",
}