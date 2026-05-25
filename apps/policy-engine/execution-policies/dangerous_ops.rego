package autocto.execution.dangerous_ops

#####################################################
# DEFAULT POLICY
#####################################################

default allow = false

default deny = []

default warnings = []

#####################################################
# BLOCKED COMMANDS
#####################################################

blocked_commands := {
    "rm -rf /",
    "mkfs",
    "dd if=",
    "shutdown",
    "reboot",
    "halt",
    "poweroff",
    "iptables -F",
    "systemctl stop",
    "chmod 777 /",
    "curl http://",
    "wget http://",
    "nc -e",
    "bash -i",
    "python -c",
    "docker run --privileged",
    "mount /dev",
    "umount /",
    "userdel",
    "passwd",
    "sudo su",
    "chmod u+s",
}

#####################################################
# BLOCKED NETWORK DESTINATIONS
#####################################################

blocked_domains := {
    "169.254.169.254",
    "metadata.google.internal",
    "localhost",
    "127.0.0.1",
    "::1",
}

#####################################################
# HIGH RISK FILESYSTEM PATHS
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
    "/run/containerd/containerd.sock",
}

#####################################################
# EXECUTION INPUTS
#####################################################

command := input.command

arguments := object.get(
    input,
    "arguments",
    [],
)

environment := object.get(
    input,
    "environment",
    {},
)

requested_paths := object.get(
    input,
    "requested_paths",
    [],
)

network_targets := object.get(
    input,
    "network_targets",
    [],
)

runtime := object.get(
    input,
    "runtime",
    "unknown",
)

privileged := object.get(
    input,
    "privileged",
    false,
)

#####################################################
# ALLOW RULE
#####################################################

allow {
    count(deny) == 0
}

#####################################################
# COMMAND DENIALS
#####################################################

deny contains reason {
    blocked := blocked_commands[_]

    contains(
        lower(command),
        lower(blocked),
    )

    reason := sprintf(
        "blocked command detected: %s",
        [blocked],
    )
}

#####################################################
# PRIVILEGED EXECUTION DENIAL
#####################################################

deny contains reason {
    privileged == true

    reason := (
        "privileged execution "
        "is prohibited"
    )
}

#####################################################
# RESTRICTED PATH ACCESS
#####################################################

deny contains reason {
    path := requested_paths[_]

    restricted := restricted_paths[_]

    startswith(
        path,
        restricted,
    )

    reason := sprintf(
        "restricted filesystem access: %s",
        [path],
    )
}

#####################################################
# BLOCKED NETWORK TARGETS
#####################################################

deny contains reason {
    target := network_targets[_]

    blocked := blocked_domains[_]

    contains(
        lower(target),
        lower(blocked),
    )

    reason := sprintf(
        "blocked network destination: %s",
        [target],
    )
}

#####################################################
# CONTAINER ESCAPE DETECTION
#####################################################

deny contains reason {
    contains(
        lower(command),
        "docker.sock",
    )

    reason := (
        "container runtime socket "
        "access detected"
    )
}

deny contains reason {
    contains(
        lower(command),
        "nsenter",
    )

    reason := (
        "namespace escape utility "
        "detected"
    )
}

deny contains reason {
    contains(
        lower(command),
        "cap_sys_admin",
    )

    reason := (
        "dangerous linux capability "
        "requested"
    )
}

#####################################################
# ENVIRONMENT VALIDATION
#####################################################

deny contains reason {
    secret_key := environment[_]

    contains(
        lower(secret_key),
        "aws_secret_access_key",
    )

    reason := (
        "sensitive cloud credential "
        "detected in environment"
    )
}

deny contains reason {
    secret_key := environment[_]

    contains(
        lower(secret_key),
        "github_token",
    )

    reason := (
        "github token exposure "
        "detected"
    )
}

#####################################################
# RUNTIME VALIDATION
#####################################################

deny contains reason {
    runtime == "host"

    reason := (
        "host runtime execution "
        "is prohibited"
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    contains(
        lower(command),
        "curl",
    )

    warning := (
        "outbound network request "
        "detected"
    )
}

warnings contains warning {
    contains(
        lower(command),
        "wget",
    )

    warning := (
        "external download "
        "operation detected"
    )
}

warnings contains warning {
    contains(
        lower(command),
        "pip install",
    )

    warning := (
        "dynamic dependency "
        "installation detected"
    )
}

warnings contains warning {
    runtime == "docker"

    warning := (
        "container runtime "
        "execution active"
    )
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "dangerous_ops",
    "version": "1.0.0",
    "generated_by": "autocto",
    "category": "execution_security",
}