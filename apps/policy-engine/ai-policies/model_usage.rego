package autocto.ai.model_usage

#####################################################
# DEFAULT POLICY
#####################################################

default allow = false

default deny = []

default warnings = []

#####################################################
# INPUTS
#####################################################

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

estimated_prompt_tokens := object.get(
    input,
    "estimated_prompt_tokens",
    0,
)

estimated_completion_tokens := object.get(
    input,
    "estimated_completion_tokens",
    0,
)

estimated_cost_usd := object.get(
    input,
    "estimated_cost_usd",
    0.0,
)

streaming_enabled := object.get(
    input,
    "streaming_enabled",
    false,
)

tool_usage_enabled := object.get(
    input,
    "tool_usage_enabled",
    false,
)

internet_access_enabled := object.get(
    input,
    "internet_access_enabled",
    false,
)

sensitive_data_detected := object.get(
    input,
    "sensitive_data_detected",
    false,
)

request_priority := object.get(
    input,
    "request_priority",
    "standard",
)

#####################################################
# PROVIDER DEFINITIONS
#####################################################

approved_providers := {
    "openai",
    "anthropic",
    "google",
}

restricted_models := {
    "gpt-4-admin",
    "claude-root",
    "gemini-internal",
}

high_cost_models := {
    "gpt-4.1",
    "gpt-4o",
    "claude-3-opus",
    "gemini-1.5-pro",
}

#####################################################
# COST LIMITS
#####################################################

max_estimated_cost_usd := 25.0

max_prompt_tokens := 250000

max_completion_tokens := 50000

#####################################################
# TRUSTED AGENT ROLES
#####################################################

trusted_roles := {
    "planner",
    "maintainer",
    "reviewer",
    "deployment_manager",
}

#####################################################
# ALLOW RULE
#####################################################

allow {
    count(deny) == 0
}

#####################################################
# PROVIDER VALIDATION
#####################################################

deny contains reason {
    not approved_providers[
        provider
    ]

    reason := sprintf(
        "unapproved AI provider: %s",
        [provider],
    )
}

#####################################################
# MODEL VALIDATION
#####################################################

deny contains reason {
    restricted_models[
        lower(model)
    ]

    reason := sprintf(
        "restricted model usage denied: %s",
        [model],
    )
}

#####################################################
# TOKEN LIMIT VALIDATION
#####################################################

deny contains reason {
    estimated_prompt_tokens >
    max_prompt_tokens

    reason := sprintf(
        "prompt token limit exceeded: %v > %v",
        [
            estimated_prompt_tokens,
            max_prompt_tokens,
        ],
    )
}

deny contains reason {
    estimated_completion_tokens >
    max_completion_tokens

    reason := sprintf(
        "completion token limit exceeded: %v > %v",
        [
            estimated_completion_tokens,
            max_completion_tokens,
        ],
    )
}

#####################################################
# COST VALIDATION
#####################################################

deny contains reason {
    estimated_cost_usd >
    max_estimated_cost_usd

    reason := sprintf(
        "estimated model cost exceeded: %v > %v",
        [
            estimated_cost_usd,
            max_estimated_cost_usd,
        ],
    )
}

#####################################################
# TENANT ISOLATION VALIDATION
#####################################################

deny contains reason {
    tenant_id == ""

    reason := (
        "tenant_id is required "
        "for AI model usage"
    )
}

deny contains reason {
    project_id == ""

    reason := (
        "project_id is required "
        "for AI model usage"
    )
}

#####################################################
# EXECUTION MODE VALIDATION
#####################################################

deny contains reason {
    execution_mode == "host"

    reason := (
        "host execution mode "
        "is prohibited"
    )
}

#####################################################
# TOOL USAGE VALIDATION
#####################################################

deny contains reason {
    tool_usage_enabled == true

    not trusted_roles[
        agent_role
    ]

    reason := (
        "tool-enabled AI execution "
        "requires trusted agent role"
    )
}

#####################################################
# INTERNET ACCESS VALIDATION
#####################################################

deny contains reason {
    internet_access_enabled == true

    agent_role == "untrusted"

    reason := (
        "internet-enabled model access "
        "denied for untrusted agents"
    )
}

#####################################################
# SENSITIVE DATA VALIDATION
#####################################################

deny contains reason {
    sensitive_data_detected == true

    internet_access_enabled == true

    reason := (
        "sensitive data cannot be used "
        "with internet-enabled requests"
    )
}

#####################################################
# HIGH COST MODEL GOVERNANCE
#####################################################

deny contains reason {
    high_cost_models[
        lower(model)
    ]

    request_priority == "background"

    reason := (
        "high-cost models prohibited "
        "for background execution"
    )
}

deny contains reason {
    high_cost_models[
        lower(model)
    ]

    not trusted_roles[
        agent_role
    ]

    reason := (
        "high-cost models require "
        "trusted agent role"
    )
}

#####################################################
# STREAMING VALIDATION
#####################################################

deny contains reason {
    streaming_enabled == true

    execution_mode == "batch"

    reason := (
        "streaming responses are not "
        "allowed in batch execution mode"
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    high_cost_models[
        lower(model)
    ]

    warning := (
        "high-cost AI model requested"
    )
}

warnings contains warning {
    estimated_prompt_tokens >= 100000

    warning := (
        "large prompt context detected"
    )
}

warnings contains warning {
    estimated_cost_usd >= 10.0

    warning := (
        "elevated AI request cost detected"
    )
}

warnings contains warning {
    internet_access_enabled == true

    warning := (
        "internet-enabled AI request active"
    )
}

warnings contains warning {
    tool_usage_enabled == true

    warning := (
        "tool-enabled AI execution active"
    )
}

#####################################################
# OPTIMIZATION HINTS
#####################################################

optimization_hints contains hint {
    estimated_prompt_tokens >= 50000

    hint := (
        "consider prompt summarization "
        "to reduce token utilization"
    )
}

optimization_hints contains hint {
    estimated_cost_usd >= 15.0

    hint := (
        "consider fallback model routing "
        "for cost optimization"
    )
}

optimization_hints contains hint {
    streaming_enabled == true

    hint := (
        "streaming responses improve "
        "interactive latency"
    )
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "model_usage",
    "version": "1.0.0",
    "generated_by": "autocto",
    "category": "ai_governance",
}