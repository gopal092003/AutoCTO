variable "project_name" {
  description =
    "Deterministic orchestration platform project identifier"

  type =
    string
}

variable "environment" {
  description =
    "Deployment environment for governance-safe object persistence"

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
    "AWS region for orchestration object storage infrastructure"

  type =
    string

  default =
    "ap-south-1"
}

variable "bucket_name" {
  description =
    "Primary governance-safe orchestration object storage bucket name"

  type =
    string
}

variable "enable_versioning" {
  description =
    "Enable immutable object versioning for orchestration persistence"

  type =
    bool

  default =
    true
}

variable "enable_mfa_delete" {
  description =
    "Enable MFA delete protection for governance-safe object retention"

  type =
    bool

  default =
    false
}

variable "enable_server_side_encryption" {
  description =
    "Enable immutable encryption for orchestration object storage"

  type =
    bool

  default =
    true
}

variable "kms_key_administrators" {
  description =
    "IAM principals allowed to administer orchestration object encryption keys"

  type =
    list(string)

  default =
    []
}

variable "enable_access_logging" {
  description =
    "Enable governance-safe S3 access logging"

  type =
    bool

  default =
    true
}

variable "logging_bucket_name" {
  description =
    "Target bucket for immutable orchestration access logs"

  type =
    string

  default =
    null
}

variable "enable_lifecycle_rules" {
  description =
    "Enable lifecycle management for deterministic orchestration artifacts"

  type =
    bool

  default =
    true
}

variable "transition_to_infrequent_access_days" {
  description =
    "Days before orchestration artifacts transition to infrequent access storage"

  type =
    number

  default =
    30
}

variable "transition_to_glacier_days" {
  description =
    "Days before governance-safe orchestration artifacts transition to Glacier"

  type =
    number

  default =
    90
}

variable "expire_objects_days" {
  description =
    "Days before non-governance orchestration artifacts expire"

  type =
    number

  default =
    365
}

variable "enable_object_lock" {
  description =
    "Enable immutable governance-safe S3 Object Lock protection"

  type =
    bool

  default =
    false
}

variable "object_lock_mode" {
  description =
    "Object Lock governance mode for orchestration retention"

  type =
    string

  default =
    "GOVERNANCE"

  validation {
    condition =
      contains(
        [
          "GOVERNANCE",
          "COMPLIANCE"
        ],
        var.object_lock_mode
      )

    error_message =
      "Object lock mode must be GOVERNANCE or COMPLIANCE."
  }
}

variable "object_lock_retention_days" {
  description =
    "Immutable orchestration retention period in days"

  type =
    number

  default =
    30
}

variable "cors_allowed_origins" {
  description =
    "Allowed origins for orchestration runtime object access"

  type =
    list(string)

  default =
    [
      "*"
    ]
}

variable "cors_allowed_methods" {
  description =
    "Allowed HTTP methods for governance-safe object access"

  type =
    list(string)

  default =
    [
      "GET",
      "PUT",
      "POST",
      "DELETE",
      "HEAD"
    ]
}

variable "enable_replication" {
  description =
    "Enable cross-region replication for rollback-safe orchestration persistence"

  type =
    bool

  default =
    false
}

variable "replication_destination_bucket_arn" {
  description =
    "Destination bucket ARN for governance-safe orchestration replication"

  type =
    string

  default =
    null
}

variable "replication_kms_key_arn" {
  description =
    "KMS key ARN for replicated orchestration object encryption"

  type =
    string

  default =
    null
}

variable "enable_public_access_block" {
  description =
    "Enable enterprise-safe public access blocking"

  type =
    bool

  default =
    true
}

variable "force_destroy" {
  description =
    "Allow orchestration bucket destruction with objects present"

  type =
    bool

  default =
    false
}

variable "enable_inventory_reports" {
  description =
    "Enable governance-safe orchestration inventory reporting"

  type =
    bool

  default =
    true
}

variable "inventory_destination_bucket_arn" {
  description =
    "Destination bucket ARN for orchestration inventory reports"

  type =
    string

  default =
    null
}

variable "enable_event_notifications" {
  description =
    "Enable orchestration runtime S3 event notifications"

  type =
    bool

  default =
   false
}

variable "event_notification_sns_topic_arn" {
  description =
    "SNS topic ARN for orchestration object storage event notifications"

  type =
    string

  default =
    null
}

variable "tags" {
  description =
    "Additional governance-aware orchestration object storage tags"

  type =
    map(string)

  default =
    {}
}