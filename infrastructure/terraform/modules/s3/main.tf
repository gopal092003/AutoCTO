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

  bucket_identifier =
    "${var.project_name}-${var.environment}-${var.bucket_name}";
}

data "aws_caller_identity" "current" {}

resource "aws_kms_key" "s3" {
  count =
    var.enable_server_side_encryption
    ? 1
    : 0;

  description =
    "Governance-safe orchestration object storage encryption key"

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
              "AllowObjectStorageAdministration"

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
        "${local.bucket_identifier}-kms"
    }
  );
}

resource "aws_kms_alias" "s3" {
  count =
    var.enable_server_side_encryption
    ? 1
    : 0;

  name =
    "alias/${local.bucket_identifier}"

  target_key_id =
    aws_kms_key.s3[0].key_id
}

resource "aws_s3_bucket" "main" {
  bucket =
    local.bucket_identifier

  force_destroy =
    var.force_destroy

  object_lock_enabled =
    var.enable_object_lock

  tags = merge(
    local.common_tags,
    {
      Name =
        local.bucket_identifier
    }
  );
}

resource "aws_s3_bucket_versioning" "main" {
  bucket =
    aws_s3_bucket.main.id

  versioning_configuration {
    status =
      var.enable_versioning
      ? "Enabled"
      : "Suspended"

    mfa_delete =
      var.enable_mfa_delete
      ? "Enabled"
      : "Disabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "main" {
  count =
    var.enable_server_side_encryption
    ? 1
    : 0;

  bucket =
    aws_s3_bucket.main.id

  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id =
        aws_kms_key.s3[0].arn

      sse_algorithm =
        "aws:kms"
    }

    bucket_key_enabled =
      true
  }
}

resource "aws_s3_bucket_public_access_block" "main" {
  count =
    var.enable_public_access_block
    ? 1
    : 0;

  bucket =
    aws_s3_bucket.main.id

  block_public_acls =
    true

  block_public_policy =
    true

  ignore_public_acls =
    true

  restrict_public_buckets =
    true
}

resource "aws_s3_bucket_logging" "main" {
  count =
    var.enable_access_logging &&
    var.logging_bucket_name != null
    ? 1
    : 0;

  bucket =
    aws_s3_bucket.main.id

  target_bucket =
    var.logging_bucket_name

  target_prefix =
    "${local.bucket_identifier}/"
}

resource "aws_s3_bucket_cors_configuration" "main" {
  bucket =
    aws_s3_bucket.main.id

  cors_rule {
    allowed_headers =
      [
        "*"
      ]

    allowed_methods =
      var.cors_allowed_methods

    allowed_origins =
      var.cors_allowed_origins

    expose_headers =
      [
        "ETag"
      ]

    max_age_seconds =
      3000
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "main" {
  count =
    var.enable_lifecycle_rules
    ? 1
    : 0;

  bucket =
    aws_s3_bucket.main.id

  rule {
    id =
      "deterministic-orchestration-artifact-lifecycle"

    status =
      "Enabled"

    transition {
      days =
        var.transition_to_infrequent_access_days

      storage_class =
        "STANDARD_IA"
    }

    transition {
      days =
        var.transition_to_glacier_days

      storage_class =
        "GLACIER"
    }

    expiration {
      days =
        var.expire_objects_days
    }

    noncurrent_version_transition {
      noncurrent_days =
        30

      storage_class =
        "STANDARD_IA"
    }

    noncurrent_version_expiration {
      noncurrent_days =
        180
    }
  }
}

resource "aws_s3_bucket_object_lock_configuration" "main" {
  count =
    var.enable_object_lock
    ? 1
    : 0;

  bucket =
    aws_s3_bucket.main.id

  rule {
    default_retention {
      mode =
        var.object_lock_mode

      days =
        var.object_lock_retention_days
    }
  }

  depends_on =
    [
      aws_s3_bucket_versioning.main
    ];
}

resource "aws_iam_role" "replication" {
  count =
    var.enable_replication
    ? 1
    : 0;

  name =
    "${local.bucket_identifier}-replication-role"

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
                "s3.amazonaws.com"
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

resource "aws_iam_role_policy" "replication" {
  count =
    var.enable_replication
    ? 1
    : 0;

  name =
    "${local.bucket_identifier}-replication-policy"

  role =
    aws_iam_role.replication[0].id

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
              "s3:GetReplicationConfiguration",
              "s3:ListBucket"
            ]

            Resource =
              aws_s3_bucket.main.arn
          },

          {
            Effect =
              "Allow"

            Action = [
              "s3:GetObjectVersion",
              "s3:GetObjectVersionAcl",
              "s3:GetObjectVersionTagging"
            ]

            Resource =
              "${aws_s3_bucket.main.arn}/*"
          },

          {
            Effect =
              "Allow"

            Action = [
              "s3:ReplicateObject",
              "s3:ReplicateDelete",
              "s3:ReplicateTags"
            ]

            Resource =
              "${var.replication_destination_bucket_arn}/*"
          }
        ]
      }
    )
}

resource "aws_s3_bucket_replication_configuration" "main" {
  count =
    var.enable_replication
    ? 1
    : 0;

  role =
    aws_iam_role.replication[0].arn

  bucket =
    aws_s3_bucket.main.id

  rule {
    id =
      "governance-safe-cross-region-replication"

    status =
      "Enabled"

    destination {
      bucket =
        var.replication_destination_bucket_arn

      storage_class =
        "STANDARD_IA"

      encryption_configuration {
        replica_kms_key_id =
          var.replication_kms_key_arn
      }
    }

    delete_marker_replication {
      status =
        "Enabled"
    }
  }

  depends_on =
    [
      aws_s3_bucket_versioning.main
    ];
}

resource "aws_s3_bucket_inventory" "main" {
  count =
    var.enable_inventory_reports &&
    var.inventory_destination_bucket_arn != null
    ? 1
    : 0;

  bucket =
    aws_s3_bucket.main.id

  name =
    "${local.bucket_identifier}-inventory"

  included_object_versions =
    "All"

  schedule {
    frequency =
      "Daily"
  }

  destination {
    bucket {
      bucket_arn =
        var.inventory_destination_bucket_arn

      format =
        "CSV"

      prefix =
        "${local.bucket_identifier}/inventory"
    }
  }

  optional_fields =
    [
      "Size",
      "LastModifiedDate",
      "StorageClass",
      "ETag",
      "ReplicationStatus",
      "EncryptionStatus"
    ]
}

resource "aws_s3_bucket_notification" "main" {
  count =
    var.enable_event_notifications &&
    var.event_notification_sns_topic_arn != null
    ? 1
    : 0;

  bucket =
    aws_s3_bucket.main.id

  topic {
    topic_arn =
      var.event_notification_sns_topic_arn

    events =
      [
        "s3:ObjectCreated:*",
        "s3:ObjectRemoved:*"
      ]
  }
}

resource "aws_cloudwatch_metric_alarm" "bucket_size" {
  alarm_name =
    "${local.bucket_identifier}-bucket-size-growth"

  alarm_description =
    "Governance-safe orchestration object storage growth alarm"

  namespace =
    "AWS/S3"

  metric_name =
    "BucketSizeBytes"

  statistic =
    "Average"

  period =
    86400

  evaluation_periods =
    1

  threshold =
    536870912000

  comparison_operator =
    "GreaterThanThreshold"

  dimensions = {
    BucketName =
      aws_s3_bucket.main.bucket

    StorageType =
      "StandardStorage"
  }

  tags =
    local.common_tags
}

resource "aws_cloudwatch_metric_alarm" "number_of_objects" {
  alarm_name =
    "${local.bucket_identifier}-object-count-growth"

  alarm_description =
    "Deterministic orchestration object growth monitoring"

  namespace =
    "AWS/S3"

  metric_name =
    "NumberOfObjects"

  statistic =
    "Average"

  period =
    86400

  evaluation_periods =
    1

  threshold =
    1000000

  comparison_operator =
    "GreaterThanThreshold"

  dimensions = {
    BucketName =
      aws_s3_bucket.main.bucket

    StorageType =
      "AllStorageTypes"
  }

  tags =
    local.common_tags
}

resource "aws_s3_bucket_policy" "main" {
  bucket =
    aws_s3_bucket.main.id

  policy =
    jsonencode(
      {
        Version =
          "2012-10-17"

        Statement = [
          {
            Sid =
              "DenyInsecureTransport"

            Effect =
              "Deny"

            Principal =
              "*"

            Action =
              "s3:*"

            Resource = [
              aws_s3_bucket.main.arn,
              "${aws_s3_bucket.main.arn}/*"
            ]

            Condition = {
              Bool = {
                "aws:SecureTransport" =
                  "false"
              }
            }
          }
        ]
      }
    )

  depends_on =
    [
      aws_s3_bucket_public_access_block.main
    ];
}