package autocto.execution.resource_limits

#####################################################
# DEFAULT POLICY
#####################################################

default allow = false

default deny = []

default warnings = []

#####################################################
# RESOURCE LIMITS
#####################################################

max_cpu_cores := 8

max_memory_mb := 16384

max_disk_mb := 51200

max_process_count := 256

max_execution_timeout_seconds := 7200

max_network_bandwidth_mbps := 250

#####################################################
# TRUSTED EXECUTION CLASSES
#####################################################

trusted_execution_classes := {
    "isolated_build",
    "high_performance",
    "deployment_pipeline",
}

#####################################################
# INPUTS
#####################################################

execution_class := object.get(
    input,
    "execution_class",
    "standard",
)

requested_cpu_cores := object.get(
    input,
    "cpu_cores",
    1,
)

requested_memory_mb := object.get(
    input,
    "memory_mb",
    512,
)

requested_disk_mb := object.get(
    input,
    "disk_mb",
    1024,
)

requested_process_count := object.get(
    input,
    "process_count",
    16,
)

requested_timeout_seconds := object.get(
    input,
    "timeout_seconds",
    300,
)

requested_bandwidth_mbps := object.get(
    input,
    "bandwidth_mbps",
    5,
)

privileged := object.get(
    input,
    "privileged",
    false,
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

sandbox_runtime := object.get(
    input,
    "sandbox_runtime",
    "docker",
)

gpu_requested := object.get(
    input,
    "gpu_requested",
    false,
)

ephemeral_storage := object.get(
    input,
    "ephemeral_storage",
    true,
)

#####################################################
# ALLOW RULE
#####################################################

allow {
    count(deny) == 0
}

#####################################################
# CPU VALIDATION
#####################################################

deny contains reason {
    requested_cpu_cores >
    max_cpu_cores

    reason := sprintf(
        "cpu core limit exceeded: %v > %v",
        [
            requested_cpu_cores,
            max_cpu_cores,
        ],
    )
}

#####################################################
# MEMORY VALIDATION
#####################################################

deny contains reason {
    requested_memory_mb >
    max_memory_mb

    reason := sprintf(
        "memory limit exceeded: %vMB > %vMB",
        [
            requested_memory_mb,
            max_memory_mb,
        ],
    )
}

#####################################################
# DISK VALIDATION
#####################################################

deny contains reason {
    requested_disk_mb >
    max_disk_mb

    reason := sprintf(
        "disk limit exceeded: %vMB > %vMB",
        [
            requested_disk_mb,
            max_disk_mb,
        ],
    )
}

#####################################################
# PROCESS COUNT VALIDATION
#####################################################

deny contains reason {
    requested_process_count >
    max_process_count

    reason := sprintf(
        "process count exceeded: %v > %v",
        [
            requested_process_count,
            max_process_count,
        ],
    )
}

#####################################################
# TIMEOUT VALIDATION
#####################################################

deny contains reason {
    requested_timeout_seconds >
    max_execution_timeout_seconds

    reason := sprintf(
        "execution timeout exceeded: %v > %v",
        [
            requested_timeout_seconds,
            max_execution_timeout_seconds,
        ],
    )
}

#####################################################
# NETWORK BANDWIDTH VALIDATION
#####################################################

deny contains reason {
    requested_bandwidth_mbps >
    max_network_bandwidth_mbps

    reason := sprintf(
        "network bandwidth exceeded: %vMbps > %vMbps",
        [
            requested_bandwidth_mbps,
            max_network_bandwidth_mbps,
        ],
    )
}

#####################################################
# PRIVILEGED EXECUTION VALIDATION
#####################################################

deny contains reason {
    privileged == true

    not trusted_execution_classes[
        execution_class
    ]

    reason := (
        "privileged execution requires "
        "trusted execution class"
    )
}

#####################################################
# GPU VALIDATION
#####################################################

deny contains reason {
    gpu_requested == true

    execution_class != "high_performance"

    reason := (
        "gpu execution restricted "
        "to high_performance profile"
    )
}

#####################################################
# TENANT ISOLATION VALIDATION
#####################################################

deny contains reason {
    tenant_id == ""

    reason := (
        "tenant_id is required "
        "for resource allocation"
    )
}

deny contains reason {
    project_id == ""

    reason := (
        "project_id is required "
        "for resource allocation"
    )
}

#####################################################
# RUNTIME VALIDATION
#####################################################

deny contains reason {
    sandbox_runtime == "host"

    reason := (
        "host runtime is prohibited "
        "for resource-isolated execution"
    )
}

#####################################################
# STORAGE VALIDATION
#####################################################

deny contains reason {
    ephemeral_storage == false

    execution_class == "minimal"

    reason := (
        "persistent storage not allowed "
        "for minimal execution profile"
    )
}

#####################################################
# EXECUTION PROFILE VALIDATION
#####################################################

deny contains reason {
    execution_class == "minimal"

    requested_cpu_cores > 1

    reason := (
        "minimal profile limited "
        "to single CPU core"
    )
}

deny contains reason {
    execution_class == "minimal"

    requested_memory_mb > 1024

    reason := (
        "minimal profile limited "
        "to 1024MB memory"
    )
}

deny contains reason {
    execution_class == "standard"

    requested_cpu_cores > 4

    reason := (
        "standard profile limited "
        "to 4 CPU cores"
    )
}

deny contains reason {
    execution_class == "standard"

    requested_memory_mb > 4096

    reason := (
        "standard profile limited "
        "to 4096MB memory"
    )
}

#####################################################
# WARNING RULES
#####################################################

warnings contains warning {
    requested_cpu_cores >= 6

    warning := (
        "high CPU allocation requested"
    )
}

warnings contains warning {
    requested_memory_mb >= 8192

    warning := (
        "high memory allocation requested"
    )
}

warnings contains warning {
    requested_timeout_seconds >= 3600

    warning := (
        "long running execution requested"
    )
}

warnings contains warning {
    requested_process_count >= 128

    warning := (
        "large process pool requested"
    )
}

warnings contains warning {
    gpu_requested == true

    warning := (
        "gpu resource allocation requested"
    )
}

#####################################################
# RESOURCE UTILIZATION HINTS
#####################################################

resource_hints contains hint {
    requested_cpu_cores >= 4

    hint := (
        "consider using isolated_build "
        "execution profile"
    )
}

resource_hints contains hint {
    requested_memory_mb >= 4096

    hint := (
        "memory-intensive execution detected"
    )
}

resource_hints contains hint {
    requested_timeout_seconds >= 1800

    hint := (
        "checkpointing recommended "
        "for long-running execution"
    )
}

#####################################################
# METADATA EXPORT
#####################################################

policy_metadata := {
    "policy": "resource_limits",
    "version": "1.0.0",
    "generated_by": "autocto",
    "category": "resource_governance",
}