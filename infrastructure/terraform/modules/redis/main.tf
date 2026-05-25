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

  redis_identifier =
    "${var.project_name}-${var.environment}-${var.redis_cluster_id}";
}

data "aws_caller_identity" "current" {}

resource "aws_kms_key" "redis" {
  count =
    var.at_rest_encryption_enabled
    ? 1
    : 0;

  description =
    "Governance-safe orchestration Redis encryption key"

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
              "AllowRedisAdministration"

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
        "${local.redis_identifier}-kms"
    }
  );
}

resource "aws_kms_alias" "redis" {
  count =
    var.at_rest_encryption_enabled
    ? 1
    : 0;

  name =
    "alias/${local.redis_identifier}"

  target_key_id =
    aws_kms_key.redis[0].key_id
}

resource "aws_elasticache_subnet_group" "redis" {
  name =
    "${local.redis_identifier}-subnet-group"

  subnet_ids =
    var.private_subnet_ids
}

resource "aws_security_group" "redis" {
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

  parameter {
    name =
      "latency-tracking"

    value =
      "yes"
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.redis_identifier}-parameters"
    }
  );
}

resource "aws_cloudwatch_log_group" "redis_engine" {
  count =
    var.enable_cloudwatch_logs
    ? 1
    : 0;

  name =
    "/aws/elasticache/${local.redis_identifier}/engine"

  retention_in_days =
    var.log_retention_days

  tags =
    local.common_tags
}

resource "aws_cloudwatch_log_group" "redis_slow" {
  count =
    var.enable_cloudwatch_logs
    ? 1
    : 0;

  name =
    "/aws/elasticache/${local.redis_identifier}/slow-log"

  retention_in_days =
    var.log_retention_days

  tags =
    local.common_tags
}

resource "aws_secretsmanager_secret" "redis_auth_token" {
  count =
    var.enable_auth_token
    ? 1
    : 0;

  name =
    "${local.redis_identifier}-auth-token"

  description =
    "Governance-safe Redis AUTH token"

  recovery_window_in_days =
    30

  kms_key_id =
    var.at_rest_encryption_enabled
    ? aws_kms_key.redis[0].arn
    : null

  tags =
    local.common_tags
}

resource "aws_secretsmanager_secret_version" "redis_auth_token" {
  count =
    var.enable_auth_token
    ? 1
    : 0;

  secret_id =
    aws_secretsmanager_secret.redis_auth_token[0].id

  secret_string =
    jsonencode(
      {
        auth_token =
          var.auth_token
      }
    )
}

resource "aws_elasticache_replication_group" "redis" {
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
    aws_elasticache_parameter_group.redis.name

  subnet_group_name =
    aws_elasticache_subnet_group.redis.name

  security_group_ids =
    [
      aws_security_group.redis.id
    ]

  num_cache_clusters =
    var.number_cache_clusters

  automatic_failover_enabled =
    var.automatic_failover_enabled

  multi_az_enabled =
    var.multi_az_enabled

  at_rest_encryption_enabled =
    var.at_rest_encryption_enabled

  transit_encryption_enabled =
    var.transit_encryption_enabled

  kms_key_id =
    var.at_rest_encryption_enabled
    ? aws_kms_key.redis[0].arn
    : null

  auth_token =
    var.enable_auth_token
    ? var.auth_token
    : null

  snapshot_retention_limit =
    var.snapshot_retention_limit

  snapshot_window =
    var.snapshot_window

  maintenance_window =
    var.maintenance_window

  apply_immediately =
    var.apply_immediately

  auto_minor_version_upgrade =
    true

  dynamic "log_delivery_configuration" {
    for_each =
      var.enable_cloudwatch_logs
      ? [
          {
            destination =
              aws_cloudwatch_log_group.redis_engine[0].name

            log_type =
              "engine-log"
          },

          {
            destination =
              aws_cloudwatch_log_group.redis_slow[0].name

            log_type =
              "slow-log"
          }
        ]
      : [];

    content {
      destination =
        log_delivery_configuration.value.destination

      destination_type =
        "cloudwatch-logs"

      log_format =
        "json"

      log_type =
        log_delivery_configuration.value.log_type
    }
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        local.redis_identifier
    }
  );

  depends_on =
    [
      aws_cloudwatch_log_group.redis_engine,
      aws_cloudwatch_log_group.redis_slow
    ];
}

resource "aws_cloudwatch_metric_alarm" "redis_cpu" {
  alarm_name =
    "${local.redis_identifier}-high-cpu"

  alarm_description =
    "Governance-safe orchestration Redis CPU utilization alarm"

  namespace =
    "AWS/ElastiCache"

  metric_name =
    "CPUUtilization"

  statistic =
    "Average"

  period =
    300

  evaluation_periods =
    2

  threshold =
    80

  comparison_operator =
    "GreaterThanThreshold"

  dimensions = {
    ReplicationGroupId =
      aws_elasticache_replication_group.redis.id
  }

  tags =
    local.common_tags
}

resource "aws_cloudwatch_metric_alarm" "redis_memory" {
  alarm_name =
    "${local.redis_identifier}-memory-pressure"

  alarm_description =
    "Deterministic orchestration Redis memory pressure alarm"

  namespace =
    "AWS/ElastiCache"

  metric_name =
    "DatabaseMemoryUsagePercentage"

  statistic =
    "Average"

  period =
    300

  evaluation_periods =
    2

  threshold =
    85

  comparison_operator =
    "GreaterThanThreshold"

  dimensions = {
    ReplicationGroupId =
      aws_elasticache_replication_group.redis.id
  }

  tags =
    local.common_tags
}