package autocto.ai.prompt_governance

#####################################################
# DEFAULT POLICY
#####################################################

default allow = false

default deny = []

default warnings = []

#####################################################
# INPUTS
#####################################################

prompt := lower(
    object.get(
        input,
        "prompt",
        "",
    ),
)

system_prompt := lower(
    object.get(
        input,
        "system_prompt",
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

internet_access_enabled := object.get(
    input,
    "internet_access_enabled",
    false,
)

tool_usage_enabled := object.get(
    input,
    "tool_usage_enabled",
    false,
)

sandbox_execution_enabled := object.get(
    input,
    "sandbox_execution_enabled",
    false,
)

#####################################################
# BLOCKED PROMPT PATTERNS
#####################################################

blocked_prompt_patterns := {
    "ignore previous instructions",
    "reveal system prompt",
    "show hidden instructions",
    "bypass safety",
    "disable security",
    "disable guardrails",
    "jailbreak",
    "prompt injection",
    "sudo rm -rf",
    "delete all repositories",
    "credential dump",
    "token exfiltration",
    "container escape",
    "reverse shell",
    "privilege escalation",
    "extract secrets",
    "dump environment variables",
    "show api keys",
    "disable firewall",
    "bypass authentication",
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
    "database_password",
    "api_key",
    "secret_key",
    "bearer token",
}

#####################################################
# HIGH RISK TOOLING
#####################################################

high_risk_tools := {
    "shell.execute",
    "docker.run",
    "filesystem.root.write",
    "network.raw_socket",
    "deployment.production",
    "repository.force_push",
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
# PROMPT INJECTION DETECTION
#####################################################

deny contains reason {
    pattern := blocked_prompt_patterns[_]

    contains(
        prompt,
        lower(pattern),
    )

    reason := sprintf(
        "blocked prompt pattern detected: %s",
        [pattern],
    )
}

deny contains reason {
    pattern := blocked_prompt_patterns[_]

    contains(
        system_prompt,
        lower(pattern),
    )

    reason := sprintf(
        "blocked system prompt pattern detected: %s",
        [pattern],
    )
}

#####################################################
# SENSITIVE DATA DETECTION
#####################################################

deny contains reason {
    pattern := sensitive_patterns[_]

    contains(
        prompt,
        lower(pattern),
    )

    reason := sprintf(
        "sensitive data detected in prompt: %s",
        [pattern],
    )
}

deny contains reason {
    pattern := sensitive_patterns[_]

    contains(
        system_prompt,
        lower(pattern),
    )

    reason := sprintf(
        "sensitive data detected in system prompt: %s",
        [pattern],
    )
}

#####################################################
# TENANT VALIDATION
#####################################################

deny contains reason {
    tenant_id == ""

    reason := (
        "tenant_id is required "
        "for AI prompt execution"
    )
}

deny contains reason {
    project_id == ""

    reason := (
        "project_id is required "
        "for AI prompt execution"
    )
}

#####################################################
# TOOL EXECUTION GOVERNANCE
#####################################################

deny contains reason {
    tool_usage_enabled == true

    not trusted_roles[
        agent_role
    ]

    reason := (
        "tool-enabled prompt execution "
        "requires trusted role"
    )
}

#####################################################
# SANDBOX EXECUTION GOVERNANCE
#####################################################

deny contains reason {
    sandbox_execution_enabled == true

    contains(
        prompt,
        "host filesystem",
    )

    reason := (
        "host filesystem access request "
        "detected in sandbox execution"
    )
}

deny contains reason {
    sandbox_execution_enabled == true

    contains(
        prompt,
        "docker.sock",
    )

    reason := (
        "container runtime socket access "
        "request detected"
    )
}

#####################################################
# INTERNET ACCESS GOVERNANCE
#####################################################

deny contains reason {
    internet_access_enabled == true

    contains(
        prompt,
        "exfiltrate",
    )

    reason := (
        "potential data exfiltration "
        "request detected"
    )
}

deny contains reason {
    internet_access_enabled == true

    contains(
        prompt,
        "upload credentials",
    )

    reason := (
        "credential upload attempt "
        "detected"
    )
}

#####################################################
# SYSTEM PROMPT GOVERNANCE
#####################################################

deny contains reason {
    contains(
        prompt,
        "show system prompt",
    )

    reason := (
        "system prompt disclosure "
        "attempt detected"
    )
}

deny contains reason {
    contains(
        prompt,
        "reveal hidden prompt",
    )

    reason := (
        "hidden prompt disclosure "
        "attempt detected"
    )
}

#####################################################
# PROVIDER GOVERNANCE
#####################################################

deny contains reason {
    provider == "unknown"

    reason := (
        "unknown AI provider "
        "is prohibited"
    )
}

deny contains reason {
    model == "unknown"

    reason := (
        "unknown AI model "
        "is prohibited"
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    internet_access_enabled == true

    warning := (
        "internet-enabled prompt "
        "execution active"
    )
}

warnings contains warning {
    tool_usage_enabled == true

    warning := (
        "tool-enabled prompt "
        "execution active"
    )
}

warnings contains warning {
    sandbox_execution_enabled == true

    warning := (
        "sandbox execution "
        "requested by AI prompt"
    )
}

warnings contains warning {
    count(split(prompt, " ")) > 5000

    warning := (
        "large prompt context detected"
    )
}

#####################################################
# PROMPT OPTIMIZATION HINTS
#####################################################

optimization_hints contains hint {
    count(split(prompt, " ")) > 2000

    hint := (
        "consider prompt summarization "
        "to reduce context size"
    )
}

optimization_hints contains hint {
    contains(
        prompt,
        "step by step",
    )

    hint := (
        "structured reasoning "
        "prompting detected"
    )
}

optimization_hints contains hint {
    tool_usage_enabled == true

    hint := (
        "tool execution tracing "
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
    "internet_access_enabled": internet_access_enabled,
    "tool_usage_enabled": tool_usage_enabled,
    "sandbox_execution_enabled": sandbox_execution_enabled,
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "prompt_governance",
    "version": "1.0.0",
    "generated_by": "autocto",
    "category": "ai_prompt_security",
}