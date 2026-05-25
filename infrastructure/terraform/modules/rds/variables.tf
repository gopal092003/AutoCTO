variable "project_name" {
  description =
    "Deterministic orchestration platform project identifier"

  type =
    string
}

variable "environment" {
  description =
    "Deployment environment for audit-safe persistence runtime"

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
    "AWS region for governance-safe database infrastructure"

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
    "Private subnet identifiers for audit-safe persistence runtime"

  type =
    list(string)
}

variable "database_name" {
  description =
    "Primary orchestration runtime PostgreSQL database name"

  type =
    string

  default =
    "autocto"
}

variable "database_username" {
  description =
    "Primary governance-safe PostgreSQL administrator username"

  type =
    string

  default =
    "autocto_admin"
}

variable "database_password" {
  description =
    "Primary governance-safe PostgreSQL administrator password"

  type =
    string

  sensitive =
    true
}

variable "database_port" {
  description =
    "PostgreSQL runtime port"

  type =
    number

  default =
    5432
}

variable "engine_version" {
  description =
    "Amazon RDS PostgreSQL engine version"

  type =
    string

  default =
    "16.3"
}

variable "instance_class" {
  description =
    "RDS instance class for orchestration persistence runtime"

  type =
    string

  default =
    "db.t4g.medium"
}

variable "allocated_storage" {
  description =
    "Allocated storage size in GiB for orchestration persistence"

  type =
    number

  default =
    100
}

variable "max_allocated_storage" {
  description =
    "Maximum autoscaled storage size in GiB"

  type =
    number

  default =
    500
}

variable "storage_type" {
  description =
    "Storage type for governance-safe persistence runtime"

  type =
    string

  default =
    "gp3"
}

variable "storage_encrypted" {
  description =
    "Enable immutable encryption for orchestration persistence"

  type =
    bool

  default =
    true
}

variable "multi_az" {
  description =
    "Enable high-availability multi-AZ orchestration persistence"

  type =
    bool

  default =
    true
}

variable "backup_retention_period" {
  description =
    "Automated backup retention period in days"

  type =
    number

  default =
    14
}

variable "backup_window" {
  description =
    "Preferred governance-safe backup execution window"

  type =
    string

  default =
    "18:00-19:00"
}

variable "maintenance_window" {
  description =
    "Preferred maintenance execution window"

  type =
    string

  default =
    "sun:20:00-sun:21:00"
}

variable "deletion_protection" {
  description =
    "Enable deletion protection for governance-safe persistence infrastructure"

  type =
    bool

  default =
    true
}

variable "skip_final_snapshot" {
  description =
    "Skip final snapshot during orchestration persistence teardown"

  type =
    bool

  default =
    false
}

variable "performance_insights_enabled" {
  description =
    "Enable Performance Insights for deterministic orchestration telemetry"

  type =
    bool

  default =
    true
}

variable "performance_insights_retention_period" {
  description =
    "Performance Insights retention period in days"

  type =
    number

  default =
    7
}

variable "monitoring_interval" {
  description =
    "Enhanced monitoring interval in seconds"

  type =
    number

  default =
    60
}

variable "enabled_cloudwatch_logs_exports" {
  description =
    "Database logs exported to CloudWatch for audit-safe observability"

  type =
    list(string)

  default =
    [
      "postgresql",
      "upgrade"
    ]
}

variable "create_read_replica" {
  description =
    "Create governance-safe PostgreSQL read replica"

  type =
    bool

  default =
    false
}

variable "read_replica_instance_class" {
  description =
    "RDS instance class for orchestration read replica"

  type =
    string

  default =
    "db.t4g.medium"
}

variable "kms_key_administrators" {
  description =
    "IAM principals allowed to administer orchestration persistence encryption keys"

  type =
    list(string)

  default =
    []
}

variable "allowed_security_group_ids" {
  description =
    "Security groups allowed to access governance-safe persistence runtime"

  type =
    list(string)

  default =
    []
}

variable "create_redis_cluster" {
  description =
    "Enable Redis runtime cache cluster for orchestration coordination"

  type =
    bool

  default =
    true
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

variable "redis_num_cache_nodes" {
  description =
    "Number of Redis runtime cache nodes"

  type =
    number

  default =
    2
}

variable "redis_port" {
  description =
    "Redis runtime cache port"

  type =
    number

  default =
    6379
}

variable "redis_automatic_failover_enabled" {
  description =
    "Enable Redis automatic failover for high-availability orchestration runtime"

  type =
    bool

  default =
    true
}

variable "redis_multi_az_enabled" {
  description =
    "Enable Redis multi-AZ replication"

  type =
    bool

  default =
    true
}

variable "redis_snapshot_retention_limit" {
  description =
    "Redis snapshot retention period in days"

  type =
    number

  default =
    7
}

variable "redis_snapshot_window" {
  description =
    "Preferred Redis snapshot execution window"

  type =
    string

  default =
    "19:00-20:00"
}

variable "enable_database_proxy" {
  description =
    "Enable RDS Proxy for deterministic orchestration connection pooling"

  type =
    bool

  default =
    true
}

variable "tags" {
  description =
    "Additional governance-aware persistence infrastructure tags"

  type =
    map(string)

  default =
    {}
}