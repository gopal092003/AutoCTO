variable "project_name" {
  description =
    "Deterministic orchestration platform project identifier"

  type =
    string
}

variable "environment" {
  description =
    "Deployment environment for orchestration cache runtime"

  type =
    string

  validation {
    condition =
      contains(
        [
          "development",
          "staging",
          "production"
        ],
        var.environment
      )

    error_message =
      "Environment must be development, staging, or production."
  }
}

variable "aws_region" {
  description =
    "AWS region for governance-safe Redis infrastructure"

  type =
    string

  default =
    "ap-south-1"
}

variable "vpc_id" {
  description =
    "Primary orchestration VPC identifier"

  type =
    string
}

variable "private_subnet_ids" {
  description =
    "Private subnet identifiers for deterministic cache runtime"

  type =
    list(string)
}

variable "allowed_security_group_ids" {
  description =
    "Security groups allowed to access orchestration cache runtime"

  type =
    list(string)

  default =
    []
}

variable "redis_cluster_id" {
  description =
    "Governance-safe Redis replication group identifier"

  type =
    string

  default =
    "autocto-redis"
}

variable "redis_node_type" {
  description =
    "Redis runtime node type"

  type =
    string

  default =
    "cache.t4g.medium"
}

variable "redis_engine_version" {
  description =
    "Redis engine version for orchestration cache runtime"

  type =
    string

  default =
    "7.1"
}

variable "redis_port" {
  description =
    "Redis orchestration runtime cache port"

  type =
    number

  default =
    6379
}

variable "number_cache_clusters" {
  description =
    "Number of deterministic orchestration cache nodes"

  type =
    number

  default =
    2
}

variable "automatic_failover_enabled" {
  description =
    "Enable Redis automatic failover for governance-safe orchestration runtime"

  type =
    bool

  default =
    true
}

variable "multi_az_enabled" {
  description =
    "Enable multi-AZ Redis replication"

  type =
    bool

  default =
    true
}

variable "at_rest_encryption_enabled" {
  description =
    "Enable immutable encryption at rest for orchestration cache persistence"

  type =
    bool

  default =
    true
}

variable "transit_encryption_enabled" {
  description =
    "Enable TLS encryption for orchestration cache communication"

  type =
    bool

  default =
    true
}

variable "snapshot_retention_limit" {
  description =
    "Redis snapshot retention period in days"

  type =
    number

  default =
    7
}

variable "snapshot_window" {
  description =
    "Preferred Redis snapshot execution window"

  type =
    string

  default =
    "19:00-20:00"
}

variable "maintenance_window" {
  description =
    "Preferred Redis maintenance execution window"

  type =
    string

  default =
    "sun:21:00-sun:22:00"
}

variable "apply_immediately" {
  description =
    "Apply governance-safe Redis runtime changes immediately"

  type =
    bool

  default =
    false
}

variable "enable_auth_token" {
  description =
    "Enable Redis AUTH token enforcement"

  type =
    bool

  default =
    true
}

variable "auth_token" {
  description =
    "Governance-safe Redis AUTH token"

  type =
    string

  default =
    null

  sensitive =
    true
}

variable "kms_key_administrators" {
  description =
    "IAM principals allowed to administer orchestration cache encryption keys"

  type =
    list(string)

  default =
    []
}

variable "enable_cloudwatch_logs" {
  description =
    "Enable CloudWatch logging for deterministic orchestration observability"

  type =
    bool

  default =
    true
}

variable "log_retention_days" {
  description =
    "CloudWatch retention period for Redis runtime telemetry"

  type =
    number

  default =
    30
}

variable "tags" {
  description =
    "Additional governance-aware orchestration cache infrastructure tags"

  type =
    map(string)

  default =
    {}
}