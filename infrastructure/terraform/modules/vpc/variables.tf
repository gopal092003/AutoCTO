variable "project_name" {
  description =
    "Enterprise-safe orchestration platform project identifier"

  type =
    string
}

variable "environment" {
  description =
    "Deployment environment for deterministic orchestration runtime"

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
    "Primary AWS region for orchestration infrastructure"

  type =
    string

  default =
    "ap-south-1"
}

variable "vpc_cidr" {
  description =
    "Primary VPC CIDR block"

  type =
    string

  default =
    "10.40.0.0/16"
}

variable "availability_zones" {
  description =
    "Availability zones for high-availability orchestration runtime"

  type =
    list(string)

  default =
    [
      "ap-south-1a",
      "ap-south-1b",
      "ap-south-1c"
    ]
}

variable "public_subnet_cidrs" {
  description =
    "CIDR ranges for public ingress and edge runtime subnets"

  type =
    list(string)

  default =
    [
      "10.40.0.0/20",
      "10.40.16.0/20",
      "10.40.32.0/20"
    ]
}

variable "private_app_subnet_cidrs" {
  description =
    "CIDR ranges for private application orchestration workloads"

  type =
    list(string)

  default =
    [
      "10.40.64.0/20",
      "10.40.80.0/20",
      "10.40.96.0/20"
    ]
}

variable "private_data_subnet_cidrs" {
  description =
    "CIDR ranges for data persistence and audit-safe infrastructure"

  type =
    list(string)

  default =
    [
      "10.40.128.0/20",
      "10.40.144.0/20",
      "10.40.160.0/20"
    ]
}

variable "enable_nat_gateway" {
  description =
    "Enable rollback-safe outbound runtime connectivity through NAT gateways"

  type =
    bool

  default =
    true
}

variable "single_nat_gateway" {
  description =
    "Use a single NAT gateway for cost-optimized environments"

  type =
    bool

  default =
    false
}

variable "enable_flow_logs" {
  description =
    "Enable immutable VPC flow logging for governance-safe observability"

  type =
    bool

  default =
    true
}

variable "flow_log_retention_days" {
  description =
    "Retention period for VPC flow logs"

  type =
    number

  default =
    90
}

variable "enable_vpc_endpoints" {
  description =
    "Enable private service endpoints for deterministic orchestration runtime"

  type =
    bool

  default =
    true
}

variable "allowed_ingress_cidrs" {
  description =
    "Ingress CIDR ranges allowed to access orchestration edge services"

  type =
    list(string)

  default =
    [
      "0.0.0.0/0"
    ]
}

variable "enable_dns_hostnames" {
  description =
    "Enable DNS hostnames for orchestration runtime discovery"

  type =
    bool

  default =
    true
}

variable "enable_dns_support" {
  description =
    "Enable DNS resolution for service-to-service orchestration communication"

  type =
    bool

  default =
    true
}

variable "create_bastion_security_group" {
  description =
    "Create governance-safe bastion security group"

  type =
    bool

  default =
    true
}

variable "bastion_allowed_cidrs" {
  description =
    "CIDR ranges allowed to access bastion runtime infrastructure"

  type =
    list(string)

  default =
    [
      "0.0.0.0/0"
    ]
}

variable "tags" {
  description =
    "Additional governance-aware infrastructure tags"

  type =
    map(string)

  default =
    {}
}