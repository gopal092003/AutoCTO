variable "aws_region" {
  description =
    "AWS region for deterministic orchestration production infrastructure"

  type =
    string

  default =
    "ap-south-1"
}

variable "project_name" {
  description =
    "Production orchestration platform project identifier"

  type =
    string

  default =
    "autocto"
}

variable "environment" {
  description =
    "Deployment environment for governance-safe orchestration runtime"

  type =
    string

  default =
    "production"
}

variable "domain_name" {
  description =
    "Primary production orchestration platform domain"

  type =
    string

  default =
    "autocto.ai"
}

variable "enable_nat_gateway" {
  description =
    "Enable outbound orchestration connectivity for production runtime"

  type =
    bool

  default =
    true
}

variable "single_nat_gateway" {
  description =
    "Use dedicated NAT gateways per availability zone for production resilience"

  type =
    bool

  default =
    false
}

variable "vpc_cidr" {
  description =
    "Primary VPC CIDR block for production orchestration runtime"

  type =
    string

  default =
    "10.30.0.0/16"
}

variable "availability_zones" {
  description =
    "Availability zones for high-availability production orchestration runtime"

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
    "Public subnet CIDR ranges for production ingress runtime"

  type =
    list(string)

  default =
    [
      "10.30.0.0/20",
      "10.30.16.0/20",
      "10.30.32.0/20"
    ]
}

variable "private_app_subnet_cidrs" {
  description =
    "Private application subnet CIDR ranges for orchestration runtime services"

  type =
    list(string)

  default =
    [
      "10.30.64.0/20",
      "10.30.80.0/20",
      "10.30.96.0/20"
    ]
}

variable "private_data_subnet_cidrs" {
  description =
    "Private persistence subnet CIDR ranges for audit-safe runtime storage"

  type =
    list(string)

  default =
    [
      "10.30.128.0/20",
      "10.30.144.0/20",
      "10.30.160.0/20"
    ]
}

variable "eks_cluster_version" {
  description =
    "Kubernetes version for production orchestration runtime"

  type =
    string

  default =
    "1.30"
}

variable "eks_node_instance_types" {
  description =
    "Worker node instance types for deterministic orchestration runtime"

  type =
    list(string)

  default =
    [
      "m6i.xlarge"
    ]
}

variable "eks_node_desired_size" {
  description =
    "Desired orchestration worker node count"

  type =
    number

  default =
    6
}

variable "eks_node_min_size" {
  description =
    "Minimum orchestration worker node count"

  type =
    number

  default =
    4
}

variable "eks_node_max_size" {
  description =
    "Maximum orchestration worker node count"

  type =
    number

  default =
    12
}

variable "eks_endpoint_public_access" {
  description =
    "Enable public Kubernetes API access for production orchestration runtime"

  type =
    bool

  default =
    false
}

variable "eks_public_access_cidrs" {
  description =
    "CIDR ranges allowed to access production Kubernetes API"

  type =
    list(string)

  default =
    [
      "10.30.0.0/16"
    ]
}

variable "database_instance_class" {
  description =
    "RDS instance class for production orchestration persistence"

  type =
    string

  default =
    "db.r6g.xlarge"
}

variable "database_allocated_storage" {
  description =
    "Allocated PostgreSQL storage size in GiB"

  type =
    number

  default =
    500
}

variable "database_max_allocated_storage" {
  description =
    "Maximum autoscaled PostgreSQL storage size in GiB"

  type =
    number

  default =
    2000
}

variable "database_multi_az" {
  description =
    "Enable multi-AZ governance-safe persistence"

  type =
    bool

  default =
    true
}

variable "database_backup_retention_period" {
  description =
    "Backup retention period for production orchestration persistence"

  type =
    number

  default =
    35
}

variable "database_deletion_protection" {
  description =
    "Enable deletion protection for governance-safe persistence infrastructure"

  type =
    bool

  default =
    true
}

variable "database_password" {
  description =
    "Governance-safe PostgreSQL administrator password"

  type =
    string

  sensitive =
    true
}

variable "redis_node_type" {
  description =
    "Redis node type for deterministic orchestration runtime"

  type =
    string

  default =
    "cache.r7g.large"
}

variable "redis_num_cache_nodes" {
  description =
    "Number of orchestration Redis cache nodes"

  type =
    number

  default =
    3
}

variable "s3_bucket_name" {
  description =
    "Primary governance-safe orchestration artifact bucket name"

  type =
    string

  default =
    "artifacts"
}

variable "enable_object_lock" {
  description =
    "Enable immutable object retention for orchestration artifacts"

  type =
    bool

  default =
    true
}

variable "cloudfront_price_class" {
  description =
    "CloudFront edge distribution price class for production runtime"

  type =
    string

  default =
    "PriceClass_All"
}

variable "enable_waf" {
  description =
    "Enable governance-safe edge firewall protection"

  type =
    bool

  default =
    true
}

variable "waf_rate_limit" {
  description =
    "Request threshold for orchestration edge rate limiting"

  type =
    number

  default =
    5000
}

variable "acm_certificate_arn" {
  description =
    "ACM certificate ARN for governance-safe TLS termination"

  type =
    string
}

variable "enable_access_logging" {
  description =
    "Enable immutable access logging across orchestration infrastructure"

  type =
    bool

  default =
    true
}

variable "enable_flow_logs" {
  description =
    "Enable governance-safe VPC flow telemetry"

  type =
    bool

  default =
    true
}

variable "enable_cluster_logging" {
  description =
    "Enable audit-safe orchestration control plane logging"

  type =
    bool

  default =
    true
}

variable "enable_performance_insights" {
  description =
    "Enable deterministic orchestration persistence telemetry"

  type =
    bool

  default =
    true
}

variable "enable_guardduty_runtime_monitoring" {
  description =
    "Enable runtime threat detection for governance-safe orchestration workloads"

  type =
    bool

  default =
    true
}

variable "enable_cross_region_replication" {
  description =
    "Enable rollback-safe orchestration artifact replication"

  type =
    bool

  default =
    true
}

variable "replication_region" {
  description =
    "Secondary AWS region for orchestration disaster recovery"

  type =
    string

  default =
    "ap-southeast-1"
}

variable "tags" {
  description =
    "Additional governance-aware orchestration infrastructure tags"

  type =
    map(string)

  default =
    {
      Environment =
        "production"

      Platform =
        "AutoCTO"

      Governance =
        "Audit-Safe"

      Runtime =
        "Deterministic-Orchestration"

      ManagedBy =
        "Terraform"

      Compliance =
        "enterprise-governed"
    }
}