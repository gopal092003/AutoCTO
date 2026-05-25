locals {
  common_tags = merge(
    {
      Project =
        var.project_name

      Environment =
        var.environment

      ManagedBy =
        "Terraform"

      Platform =
        "AutoCTO"

      Runtime =
        "Deterministic-Orchestration"

      Governance =
        "Audit-Safe"
    },
    var.tags
  );

  database_identifier =
    "${var.project_name}-${var.environment}-postgres";

  redis_identifier =
    "${var.project_name}-${var.environment}-redis";
}

data "aws_caller_identity" "current" {}

resource "aws_kms_key" "rds" {
  count =
    var.storage_encrypted
    ? 1
    : 0;

  description =
    "Governance-safe orchestration persistence encryption key"

  deletion_window_in_days =
    30

  enable_key_rotation =
    true

  policy =
    jsonencode(
      {
        Version =
          "2012-10-17"

        Statement = [
          {
            Sid =
              "EnableRootAdministration"

            Effect =
              "Allow"

            Principal = {
              AWS =
                "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
            }

            Action =
              "kms:*"

            Resource =
              "*"
          },

          {
            Sid =
              "AllowPersistenceAdministration"

            Effect =
              "Allow"

            Principal = {
              AWS =
                var.kms_key_administrators
            }

            Action = [
              "kms:Decrypt",
              "kms:DescribeKey",
              "kms:Encrypt",
              "kms:GenerateDataKey*",
              "kms:ReEncrypt*",
              "kms:CreateGrant"
            ]

            Resource =
              "*"
          }
        ]
      }
    )

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.database_identifier}-kms"
    }
  );
}

resource "aws_kms_alias" "rds" {
  count =
    var.storage_encrypted
    ? 1
    : 0;

  name =
    "alias/${local.database_identifier}"

  target_key_id =
    aws_kms_key.rds[0].key_id
}

resource "aws_db_subnet_group" "main" {
  name =
    "${local.database_identifier}-subnet-group"

  subnet_ids =
    var.private_subnet_ids

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.database_identifier}-subnet-group"
    }
  );
}

resource "aws_security_group" "rds" {
  name =
    "${local.database_identifier}-sg"

  description =
    "Governance-safe PostgreSQL orchestration persistence security group"

  vpc_id =
    var.vpc_id

  ingress {
    description =
      "PostgreSQL ingress from orchestration runtimes"

    from_port =
      var.database_port

    to_port =
      var.database_port

    protocol =
      "tcp"

    security_groups =
      var.allowed_security_group_ids
  }

  egress {
    from_port =
      0

    to_port =
      0

    protocol =
      "-1"

    cidr_blocks =
      [
        "0.0.0.0/0"
      ]
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.database_identifier}-sg"
    }
  );
}

resource "aws_db_parameter_group" "postgres" {
  name =
    "${local.database_identifier}-parameters"

  family =
    "postgres16"

  parameter {
    name =
      "log_connections"

    value =
      "1"
  }

  parameter {
    name =
      "log_disconnections"

    value =
      "1"
  }

  parameter {
    name =
      "log_min_duration_statement"

    value =
      "1000"
  }

  parameter {
    name =
      "shared_preload_libraries"

    value =
      "pg_stat_statements"
  }

  parameter {
    name =
      "password_encryption"

    value =
      "scram-sha-256"
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.database_identifier}-parameters"
    }
  );
}

resource "aws_cloudwatch_log_group" "postgres" {
  for_each =
    toset(
      var.enabled_cloudwatch_logs_exports
    );

  name =
    "/aws/rds/instance/${local.database_identifier}/${each.value}"

  retention_in_days =
    90

  tags =
    local.common_tags
}

resource "aws_iam_role" "rds_monitoring" {
  name =
    "${local.database_identifier}-monitoring-role"

  assume_role_policy =
    jsonencode(
      {
        Version =
          "2012-10-17"

        Statement = [
          {
            Effect =
              "Allow"

            Principal = {
              Service =
                "monitoring.rds.amazonaws.com"
            }

            Action =
              "sts:AssumeRole"
          }
        ]
      }
    )

  tags =
    local.common_tags
}

resource "aws_iam_role_policy_attachment" "rds_monitoring" {
  role =
    aws_iam_role.rds_monitoring.name

  policy_arn =
    "arn:aws:iam::aws:policy/service-role/AmazonRDSEnhancedMonitoringRole"
}

resource "aws_secretsmanager_secret" "database_credentials" {
  name =
    "${local.database_identifier}-credentials"

  description =
    "Governance-safe orchestration persistence credentials"

  recovery_window_in_days =
    30

  kms_key_id =
    var.storage_encrypted
    ? aws_kms_key.rds[0].arn
    : null

  tags =
    local.common_tags
}

resource "aws_secretsmanager_secret_version" "database_credentials" {
  secret_id =
    aws_secretsmanager_secret.database_credentials.id

  secret_string =
    jsonencode(
      {
        username =
          var.database_username

        password =
          var.database_password

        engine =
          "postgres"

        host =
          aws_db_instance.postgres.address

        port =
          var.database_port

        dbname =
          var.database_name
      }
    )
}

resource "aws_db_instance" "postgres" {
  identifier =
    local.database_identifier

  engine =
    "postgres"

  engine_version =
    var.engine_version

  instance_class =
    var.instance_class

  allocated_storage =
    var.allocated_storage

  max_allocated_storage =
    var.max_allocated_storage

  storage_type =
    var.storage_type

  storage_encrypted =
    var.storage_encrypted

  kms_key_id =
    var.storage_encrypted
    ? aws_kms_key.rds[0].arn
    : null

  db_name =
    var.database_name

  username =
    var.database_username

  password =
    var.database_password

  port =
    var.database_port

  db_subnet_group_name =
    aws_db_subnet_group.main.name

  vpc_security_group_ids =
    [
      aws_security_group.rds.id
    ]

  parameter_group_name =
    aws_db_parameter_group.postgres.name

  multi_az =
    var.multi_az

  backup_retention_period =
    var.backup_retention_period

  backup_window =
    var.backup_window

  maintenance_window =
    var.maintenance_window

  deletion_protection =
    var.deletion_protection

  skip_final_snapshot =
    var.skip_final_snapshot

  final_snapshot_identifier =
    var.skip_final_snapshot
    ? null
    : "${local.database_identifier}-final-snapshot"

  performance_insights_enabled =
    var.performance_insights_enabled

  performance_insights_retention_period =
    var.performance_insights_enabled
    ? var.performance_insights_retention_period
    : null

  performance_insights_kms_key_id =
    var.performance_insights_enabled &&
    var.storage_encrypted
    ? aws_kms_key.rds[0].arn
    : null

  monitoring_interval =
    var.monitoring_interval

  monitoring_role_arn =
    aws_iam_role.rds_monitoring.arn

  enabled_cloudwatch_logs_exports =
    var.enabled_cloudwatch_logs_exports

  auto_minor_version_upgrade =
    true

  apply_immediately =
    false

  copy_tags_to_snapshot =
    true

  publicly_accessible =
    false

  deletion_protection =
    var.deletion_protection

  tags = merge(
    local.common_tags,
    {
      Name =
        local.database_identifier
    }
  );

  depends_on =
    [
      aws_cloudwatch_log_group.postgres
    ];
}

resource "aws_db_instance" "read_replica" {
  count =
    var.create_read_replica
    ? 1
    : 0;

  identifier =
    "${local.database_identifier}-read-replica"

  replicate_source_db =
    aws_db_instance.postgres.identifier

  instance_class =
    var.read_replica_instance_class

  publicly_accessible =
    false

  auto_minor_version_upgrade =
    true

  performance_insights_enabled =
    var.performance_insights_enabled

  monitoring_interval =
    var.monitoring_interval

  monitoring_role_arn =
    aws_iam_role.rds_monitoring.arn

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.database_identifier}-read-replica"
    }
  );
}

resource "aws_elasticache_subnet_group" "redis" {
  count =
    var.create_redis_cluster
    ? 1
    : 0;

  name =
    "${local.redis_identifier}-subnet-group"

  subnet_ids =
    var.private_subnet_ids
}

resource "aws_security_group" "redis" {
  count =
    var.create_redis_cluster
    ? 1
    : 0;

  name =
    "${local.redis_identifier}-sg"

  description =
    "Deterministic orchestration Redis runtime security group"

  vpc_id =
    var.vpc_id

  ingress {
    description =
      "Redis ingress from orchestration runtimes"

    from_port =
      var.redis_port

    to_port =
      var.redis_port

    protocol =
      "tcp"

    security_groups =
      var.allowed_security_group_ids
  }

  egress {
    from_port =
      0

    to_port =
      0

    protocol =
      "-1"

    cidr_blocks =
      [
        "0.0.0.0/0"
      ]
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.redis_identifier}-sg"
    }
  );
}

resource "aws_elasticache_parameter_group" "redis" {
  count =
    var.create_redis_cluster
    ? 1
    : 0;

  name =
    "${local.redis_identifier}-parameters"

  family =
    "redis7"

  parameter {
    name =
      "activedefrag"

    value =
      "yes"
  }

  parameter {
    name =
      "maxmemory-policy"

    value =
      "allkeys-lru"
  }
}

resource "aws_elasticache_replication_group" "redis" {
  count =
    var.create_redis_cluster
    ? 1
    : 0;

  replication_group_id =
    local.redis_identifier

  description =
    "Deterministic orchestration runtime Redis cluster"

  engine =
    "redis"

  engine_version =
    var.redis_engine_version

  node_type =
    var.redis_node_type

  port =
    var.redis_port

  parameter_group_name =
    aws_elasticache_parameter_group.redis[0].name

  subnet_group_name =
    aws_elasticache_subnet_group.redis[0].name

  security_group_ids =
    [
      aws_security_group.redis[0].id
    ]

  automatic_failover_enabled =
    var.redis_automatic_failover_enabled

  multi_az_enabled =
    var.redis_multi_az_enabled

  num_cache_clusters =
    var.redis_num_cache_nodes

  snapshot_retention_limit =
    var.redis_snapshot_retention_limit

  snapshot_window =
    var.redis_snapshot_window

  at_rest_encryption_enabled =
    true

  transit_encryption_enabled =
    true

  apply_immediately =
    false

  tags = merge(
    local.common_tags,
    {
      Name =
        local.redis_identifier
    }
  );
}

resource "aws_iam_role" "rds_proxy" {
  count =
    var.enable_database_proxy
    ? 1
    : 0;

  name =
    "${local.database_identifier}-proxy-role"

  assume_role_policy =
    jsonencode(
      {
        Version =
          "2012-10-17"

        Statement = [
          {
            Effect =
              "Allow"

            Principal = {
              Service =
                "rds.amazonaws.com"
            }

            Action =
              "sts:AssumeRole"
          }
        ]
      }
    )

  tags =
    local.common_tags
}

resource "aws_iam_role_policy" "rds_proxy" {
  count =
    var.enable_database_proxy
    ? 1
    : 0;

  name =
    "${local.database_identifier}-proxy-policy"

  role =
    aws_iam_role.rds_proxy[0].id

  policy =
    jsonencode(
      {
        Version =
          "2012-10-17"

        Statement = [
          {
            Effect =
              "Allow"

            Action = [
              "secretsmanager:GetSecretValue"
            ]

            Resource =
              aws_secretsmanager_secret.database_credentials.arn
          }
        ]
      }
    )
}

resource "aws_db_proxy" "main" {
  count =
    var.enable_database_proxy
    ? 1
    : 0;

  name =
    "${local.database_identifier}-proxy"

  engine_family =
    "POSTGRESQL"

  role_arn =
    aws_iam_role.rds_proxy[0].arn

  vpc_subnet_ids =
    var.private_subnet_ids

  vpc_security_group_ids =
    [
      aws_security_group.rds.id
    ]

  require_tls =
    true

  idle_client_timeout =
    1800

  debug_logging =
    false

  auth {
    auth_scheme =
      "SECRETS"

    secret_arn =
      aws_secretsmanager_secret.database_credentials.arn

    iam_auth =
      "DISABLED"
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.database_identifier}-proxy"
    }
  );
}

resource "aws_db_proxy_default_target_group" "main" {
  count =
    var.enable_database_proxy
    ? 1
    : 0;

  db_proxy_name =
    aws_db_proxy.main[0].name

  connection_pool_config {
    connection_borrow_timeout =
      120

    max_connections_percent =
      80

    max_idle_connections_percent =
      50
  }
}

resource "aws_db_proxy_target" "postgres" {
  count =
    var.enable_database_proxy
    ? 1
    : 0;

  db_proxy_name =
    aws_db_proxy.main[0].name

  target_group_name =
    aws_db_proxy_default_target_group.main[0].name

  db_instance_identifier =
    aws_db_instance.postgres.identifier
}