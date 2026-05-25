package autocto.execution.agent_permissions

#####################################################
# DEFAULT POLICY
#####################################################

default allow = false

default deny = []

default warnings = []

#####################################################
# INPUTS
#####################################################

agent_id := object.get(
    input,
    "agent_id",
    "unknown",
)

agent_role := object.get(
    input,
    "agent_role",
    "untrusted",
)

requested_action := object.get(
    input,
    "requested_action",
    "",
)

resource_type := object.get(
    input,
    "resource_type",
    "",
)

resource_name := object.get(
    input,
    "resource_name",
    "",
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

execution_mode := object.get(
    input,
    "execution_mode",
    "sandbox",
)

requested_capabilities := object.get(
    input,
    "requested_capabilities",
    [],
)

requested_scopes := object.get(
    input,
    "requested_scopes",
    [],
)

network_access := object.get(
    input,
    "network_access",
    false,
)

filesystem_write := object.get(
    input,
    "filesystem_write",
    false,
)

privileged := object.get(
    input,
    "privileged",
    false,
)

#####################################################
# ROLE DEFINITIONS
#####################################################

trusted_roles := {
    "planner",
    "reviewer",
    "maintainer",
    "deployment_manager",
}

restricted_roles := {
    "external_agent",
    "anonymous",
    "untrusted",
}

#####################################################
# CAPABILITY DEFINITIONS
#####################################################

restricted_capabilities := {
    "container.escape",
    "host.mount",
    "privileged.execution",
    "kernel.module.load",
    "network.sniffing",
    "raw.socket",
    "credential.exfiltration",
    "filesystem.root.write",
}

approval_required_actions := {
    "deployment.production",
    "repository.force_push",
    "repository.delete",
    "secrets.export",
    "billing.modify",
}

#####################################################
# ALLOW RULE
#####################################################

allow {
    count(deny) == 0
}

#####################################################
# ROLE VALIDATION
#####################################################

deny contains reason {
    restricted_roles[agent_role]

    reason := sprintf(
        "restricted agent role denied: %s",
        [agent_role],
    )
}

#####################################################
# PRIVILEGED EXECUTION VALIDATION
#####################################################

deny contains reason {
    privileged == true

    not trusted_roles[agent_role]

    reason := (
        "privileged execution requires "
        "trusted agent role"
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
# CAPABILITY VALIDATION
#####################################################

deny contains reason {
    capability := requested_capabilities[_]

    restricted_capabilities[
        capability
    ]

    reason := sprintf(
        "restricted capability requested: %s",
        [capability],
    )
}

#####################################################
# ACTION VALIDATION
#####################################################

deny contains reason {
    approval_required_actions[
        requested_action
    ]

    not trusted_roles[agent_role]

    reason := sprintf(
        "action requires elevated approval: %s",
        [requested_action],
    )
}

#####################################################
# FILESYSTEM ACCESS VALIDATION
#####################################################

deny contains reason {
    filesystem_write == true

    resource_type == "system"

    reason := (
        "filesystem write access "
        "to system resources denied"
    )
}

deny contains reason {
    startswith(
        lower(resource_name),
        "/etc",
    )

    reason := (
        "write access to /etc "
        "is prohibited"
    )
}

deny contains reason {
    startswith(
        lower(resource_name),
        "/root",
    )

    reason := (
        "write access to /root "
        "is prohibited"
    )
}

#####################################################
# NETWORK ACCESS VALIDATION
#####################################################

deny contains reason {
    network_access == true

    agent_role == "external_agent"

    reason := (
        "external agents cannot "
        "use outbound networking"
    )
}

#####################################################
# TENANT ISOLATION
#####################################################

deny contains reason {
    tenant_id == ""

    reason := (
        "tenant_id is required "
        "for agent execution"
    )
}

deny contains reason {
    project_id == ""

    reason := (
        "project_id is required "
        "for agent execution"
    )
}

#####################################################
# SCOPE VALIDATION
#####################################################

deny contains reason {
    scope := requested_scopes[_]

    scope == "*"

    reason := (
        "wildcard permission scopes "
        "are prohibited"
    )
}

deny contains reason {
    scope := requested_scopes[_]

    contains(
        lower(scope),
        "admin",
    )

    not trusted_roles[agent_role]

    reason := sprintf(
        "administrative scope denied: %s",
        [scope],
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    network_access == true

    warning := (
        "network access requested "
        "by execution agent"
    )
}

warnings contains warning {
    filesystem_write == true

    warning := (
        "filesystem write operation "
        "requested"
    )
}

warnings contains warning {
    count(
        requested_capabilities,
    ) > 5

    warning := (
        "high capability count "
        "requested"
    )
}

warnings contains warning {
    trusted_roles[agent_role]

    warning := (
        "trusted role execution "
        "active"
    )
}

#####################################################
# APPROVAL HINTS
#####################################################

approval_hints contains hint {
    approval_required_actions[
        requested_action
    ]

    hint := sprintf(
        "manual approval required for action: %s",
        [requested_action],
    )
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "agent_permissions",
    "version": "1.0.0",
    "generated_by": "autocto",
    "category": "agent_authorization",
}