terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.50"
    }

    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }

    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.0"
    }

    cloudinit = {
      source  = "hashicorp/cloudinit"
      version = "~> 2.3"
    }
  }
}

provider "aws" {
  region =
    var.aws_region

  default_tags {
    tags = {
      Project =
        "AutoCTO"

      Environment =
        var.environment

      ManagedBy =
        "Terraform"

      Platform =
        "Deterministic-Orchestration"

      Governance =
        "Audit-Safe"

      Runtime =
        "Multi-Agent-Orchestration"
    }
  }
}

provider "aws" {
  alias =
    "audit"

  region =
    var.audit_region

  default_tags {
    tags = {
      Project =
        "AutoCTO-Audit"

      Environment =
        var.environment

      ManagedBy =
        "Terraform"

      Retention =
        "Immutable-Evidence"

      Governance =
        "Compliance-Preserved"
    }
  }
}

provider "aws" {
  alias =
    "backup"

  region =
    var.backup_region

  default_tags {
    tags = {
      Project =
        "AutoCTO-Backup"

      Environment =
        var.environment

      ManagedBy =
        "Terraform"

      Recovery =
        "Rollback-Safe"

      Replication =
        "Cross-Region"
    }
  }
}