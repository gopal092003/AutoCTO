output "db_instance_id" {
  description =
    "Primary governance-safe PostgreSQL instance identifier"

  value =
    aws_db_instance.postgres.id
}

output "db_instance_arn" {
  description =
    "Primary orchestration persistence PostgreSQL ARN"

  value =
    aws_db_instance.postgres.arn
}

output "db_instance_endpoint" {
  description =
    "Primary PostgreSQL orchestration runtime endpoint"

  value =
    aws_db_instance.postgres.endpoint
}

output "db_instance_address" {
  description =
    "Primary governance-safe PostgreSQL hostname"

  value =
    aws_db_instance.postgres.address
}

output "db_instance_port" {
  description =
    "Primary PostgreSQL orchestration runtime port"

  value =
    aws_db_instance.postgres.port
}

output "db_instance_name" {
  description =
    "Primary orchestration runtime database name"

  value =
    aws_db_instance.postgres.db_name
}

output "db_instance_username" {
  description =
    "Primary governance-safe PostgreSQL administrator username"

  value =
    aws_db_instance.postgres.username

  sensitive =
    true
}

output "db_instance_engine" {
  description =
    "Database engine for orchestration persistence runtime"

  value =
    aws_db_instance.postgres.engine
}

output "db_instance_engine_version" {
  description =
    "PostgreSQL engine version"

  value =
    aws_db_instance.postgres.engine_version
}

output "db_instance_status" {
  description =
    "Operational status for governance-safe PostgreSQL runtime"

  value =
    aws_db_instance.postgres.status
}

output "db_instance_resource_id" {
  description =
    "Immutable orchestration persistence resource identifier"

  value =
    aws_db_instance.postgres.resource_id
}

output "db_instance_availability_zone" {
  description =
    "Availability zone for orchestration persistence runtime"

  value =
    aws_db_instance.postgres.availability_zone
}

output "db_instance_multi_az" {
  description =
    "High-availability multi-AZ orchestration persistence status"

  value =
    aws_db_instance.postgres.multi_az
}

output "db_subnet_group_name" {
  description =
    "Audit-safe database subnet group name"

  value =
    aws_db_subnet_group.main.name
}

output "db_parameter_group_name" {
  description =
    "Governance-safe PostgreSQL parameter group name"

  value =
    aws_db_parameter_group.postgres.name
}

output "db_security_group_id" {
  description =
    "Security group identifier for orchestration persistence runtime"

  value =
    aws_security_group.rds.id
}

output "kms_key_arn" {
  description =
    "KMS encryption key ARN for immutable orchestration persistence"

  value =
    var.storage_encrypted
    ? aws_kms_key.rds[0].arn
    : null
}

output "kms_key_id" {
  description =
    "KMS encryption key identifier"

  value =
    var.storage_encrypted
    ? aws_kms_key.rds[0].key_id
    : null
}

output "cloudwatch_log_group_names" {
  description =
    "CloudWatch log groups for governance-safe database observability"

  value =
    [
      for log_group in aws_cloudwatch_log_group.postgres :
      log_group.name
    ]
}

output "enhanced_monitoring_role_arn" {
  description =
    "IAM role ARN for deterministic orchestration enhanced monitoring"

  value =
    aws_iam_role.rds_monitoring.arn
}

output "read_replica_id" {
  description =
    "Governance-safe PostgreSQL read replica identifier"

  value =
    var.create_read_replica
    ? aws_db_instance.read_replica[0].id
    : null
}

output "read_replica_endpoint" {
  description =
    "Read replica orchestration runtime endpoint"

  value =
    var.create_read_replica
    ? aws_db_instance.read_replica[0].endpoint
    : null
}

output "redis_replication_group_id" {
  description =
    "Deterministic orchestration Redis replication group identifier"

  value =
    var.create_redis_cluster
    ? aws_elasticache_replication_group.redis[0].id
    : null
}

output "redis_primary_endpoint" {
  description =
    "Primary Redis orchestration cache endpoint"

  value =
    var.create_redis_cluster
    ? aws_elasticache_replication_group.redis[0].primary_endpoint_address
    : null
}

output "redis_reader_endpoint" {
  description =
    "Read-only Redis orchestration cache endpoint"

  value =
    var.create_redis_cluster
    ? aws_elasticache_replication_group.redis[0].reader_endpoint_address
    : null
}

output "redis_port" {
  description =
    "Redis orchestration runtime cache port"

  value =
    var.create_redis_cluster
    ? aws_elasticache_replication_group.redis[0].port
    : null
}

output "redis_security_group_id" {
  description =
    "Security group identifier for orchestration Redis runtime"

  value =
    var.create_redis_cluster
    ? aws_security_group.redis[0].id
    : null
}

output "redis_subnet_group_name" {
  description =
    "Governance-safe Redis subnet group name"

  value =
    var.create_redis_cluster
    ? aws_elasticache_subnet_group.redis[0].name
    : null
}

output "database_proxy_name" {
  description =
    "Deterministic orchestration RDS Proxy name"

  value =
    var.enable_database_proxy
    ? aws_db_proxy.main[0].name
    : null
}

output "database_proxy_endpoint" {
  description =
    "Governance-safe RDS Proxy endpoint"

  value =
    var.enable_database_proxy
    ? aws_db_proxy.main[0].endpoint
    : null
}

output "database_proxy_arn" {
  description =
    "RDS Proxy ARN for orchestration connection pooling"

  value =
    var.enable_database_proxy
    ? aws_db_proxy.main[0].arn
    : null
}

output "database_proxy_target_group" {
  description =
    "Database proxy target group for deterministic orchestration runtime"

  value =
    var.enable_database_proxy
    ? aws_db_proxy_default_target_group.main[0].name
    : null
}

output "secrets_manager_secret_arn" {
  description =
    "Secrets Manager ARN containing orchestration persistence credentials"

  value =
    aws_secretsmanager_secret.database_credentials.arn
}

output "secrets_manager_secret_name" {
  description =
    "Governance-safe Secrets Manager secret name"

  value =
    aws_secretsmanager_secret.database_credentials.name
}

output "backup_configuration" {
  description =
    "Immutable orchestration persistence backup configuration summary"

  value = {
    retention_days =
      var.backup_retention_period

    backup_window =
      var.backup_window

    deletion_protection =
      var.deletion_protection

    skip_final_snapshot =
      var.skip_final_snapshot

    multi_az_enabled =
      var.multi_az
  }
}

output "orchestration_persistence_summary" {
  description =
    "Governance-safe orchestration persistence runtime summary"

  value = {
    project_name =
      var.project_name

    environment =
      var.environment

    database_engine =
      aws_db_instance.postgres.engine

    database_engine_version =
      aws_db_instance.postgres.engine_version

    runtime_mode =
      "deterministic-sequential"

    governance_state =
      "audit-safe"

    storage_encrypted =
      var.storage_encrypted

    multi_az_enabled =
      var.multi_az

    performance_insights_enabled =
      var.performance_insights_enabled

    redis_enabled =
      var.create_redis_cluster

    database_proxy_enabled =
      var.enable_database_proxy

    read_replica_enabled =
      var.create_read_replica
  }
}