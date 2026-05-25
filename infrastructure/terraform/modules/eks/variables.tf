variable "project_name" {
  description =
    "Deterministic orchestration platform project identifier"

  type =
    string
}

variable "environment" {
  description =
    "Deployment environment for governance-safe Kubernetes runtime"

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
    "AWS region for orchestration cluster deployment"

  type =
    string

  default =
    "ap-south-1"
}

variable "cluster_name" {
  description =
    "Kubernetes orchestration cluster name"

  type =
    string
}

variable "cluster_version" {
  description =
    "Amazon EKS Kubernetes version"

  type =
    string

  default =
    "1.30"
}

variable "vpc_id" {
  description =
    "Primary orchestration VPC identifier"

  type =
    string
}

variable "private_subnet_ids" {
  description =
    "Private application subnet identifiers for orchestration runtime nodes"

  type =
    list(string)
}

variable "public_subnet_ids" {
  description =
    "Public subnet identifiers for ingress and edge runtime services"

  type =
    list(string)

  default =
    []
}

variable "endpoint_private_access" {
  description =
    "Enable private Kubernetes API endpoint access"

  type =
    bool

  default =
    true
}

variable "endpoint_public_access" {
  description =
    "Enable public Kubernetes API endpoint access"

  type =
    bool

  default =
    false
}

variable "public_access_cidrs" {
  description =
    "CIDR ranges allowed to access Kubernetes API endpoint"

  type =
    list(string)

  default =
    [
      "0.0.0.0/0"
    ]
}

variable "enable_cluster_encryption" {
  description =
    "Enable immutable secret encryption for governance-safe orchestration runtime"

  type =
    bool

  default =
    true
}

variable "kms_key_administrators" {
  description =
    "IAM principals allowed to administer orchestration encryption keys"

  type =
    list(string)

  default =
    []
}

variable "node_instance_types" {
  description =
    "EC2 instance types for deterministic orchestration worker runtime"

  type =
    list(string)

  default =
    [
      "t3.large"
    ]
}

variable "node_capacity_type" {
  description =
    "Capacity type for orchestration runtime nodes"

  type =
    string

  default =
    "ON_DEMAND"

  validation {
    condition =
      contains(
        [
          "ON_DEMAND",
          "SPOT"
        ],
        var.node_capacity_type
      )

    error_message =
      "Node capacity type must be ON_DEMAND or SPOT."
  }
}

variable "node_desired_size" {
  description =
    "Desired orchestration worker node count"

  type =
    number

  default =
    3
}

variable "node_min_size" {
  description =
    "Minimum orchestration worker node count"

  type =
    number

  default =
    2
}

variable "node_max_size" {
  description =
    "Maximum orchestration worker node count"

  type =
    number

  default =
    6
}

variable "enable_cluster_logging" {
  description =
    "Enable audit-safe Kubernetes control plane logging"

  type =
    bool

  default =
    true
}

variable "cluster_log_types" {
  description =
    "EKS control plane log categories"

  type =
    list(string)

  default =
    [
      "api",
      "audit",
      "authenticator",
      "controllerManager",
      "scheduler"
    ]
}

variable "log_retention_days" {
  description =
    "Retention period for orchestration cluster audit logs"

  type =
    number

  default =
    90
}

variable "enable_irsa" {
  description =
    "Enable IAM Roles for Service Accounts integration"

  type =
    bool

  default =
    true
}

variable "enable_metrics_server" {
  description =
    "Deploy Kubernetes metrics server for runtime observability"

  type =
    bool

  default =
    true
}

variable "enable_cluster_autoscaler" {
  description =
    "Enable deterministic orchestration node autoscaling"

  type =
    bool

  default =
    true
}

variable "enable_aws_load_balancer_controller" {
  description =
    "Enable AWS Load Balancer Controller for ingress orchestration"

  type =
    bool

  default =
    true
}

variable "enable_external_dns" {
  description =
    "Enable ExternalDNS synchronization for orchestration ingress routing"

  type =
    bool

  default =
    true
}

variable "enable_cert_manager" {
  description =
    "Enable cert-manager for governance-safe TLS lifecycle management"

  type =
    bool

  default =
    true
}

variable "enable_ebs_csi_driver" {
  description =
    "Enable Amazon EBS CSI driver for persistent orchestration workloads"

  type =
    bool

  default =
    true
}

variable "enable_efs_csi_driver" {
  description =
    "Enable Amazon EFS CSI driver for shared runtime persistence"

  type =
    bool

  default =
    false
}

variable "create_fargate_profiles" {
  description =
    "Enable EKS Fargate profiles for isolated orchestration workloads"

  type =
    bool

  default =
    false
}

variable "fargate_namespaces" {
  description =
    "Namespaces assigned to governance-safe Fargate execution"

  type =
    list(string)

  default =
    [
      "kube-system"
    ]
}

variable "additional_security_group_ids" {
  description =
    "Additional security groups attached to orchestration runtime nodes"

  type =
    list(string)

  default =
    []
}

variable "enable_guardduty_runtime_monitoring" {
  description =
    "Enable GuardDuty runtime monitoring for orchestration workloads"

  type =
    bool

  default =
    true
}

variable "enable_network_policy" {
  description =
    "Enable Kubernetes network policy enforcement"

  type =
    bool

  default =
    true
}

variable "enable_secrets_store_csi" {
  description =
    "Enable Secrets Store CSI integration for governance-safe secret delivery"

  type =
    bool

  default =
    true
}

variable "tags" {
  description =
    "Additional governance-aware orchestration infrastructure tags"

  type =
    map(string)

  default =
    {}
}