terraform {
  required_version =
    ">= 1.6.0"

  required_providers {
    aws = {
      source =
        "hashicorp/aws"

      version =
        "~> 5.50"
    }

    kubernetes = {
      source =
        "hashicorp/kubernetes"

      version =
        "~> 2.30"
    }

    helm = {
      source =
        "hashicorp/helm"

      version =
        "~> 2.13"
    }
  }

  backend "s3" {
    bucket =
      "autocto-terraform-state"

    key =
      "production/terraform.tfstate"

    region =
      "ap-south-1"

    encrypt =
      true

    dynamodb_table =
      "autocto-terraform-locks"
  }
}

provider "aws" {
  region =
    var.aws_region

  default_tags {
    tags =
      var.tags
  }
}

provider "aws" {
  alias =
    "us_east_1"

  region =
    "us-east-1"

  default_tags {
    tags =
      var.tags
  }
}

provider "aws" {
  alias =
    "replication"

  region =
    var.replication_region

  default_tags {
    tags =
      var.tags
  }
}

module "vpc" {
  source =
    "../../modules/vpc"

  project_name =
    var.project_name

  environment =
    var.environment

  aws_region =
    var.aws_region

  vpc_cidr =
    var.vpc_cidr

  availability_zones =
    var.availability_zones

  public_subnet_cidrs =
    var.public_subnet_cidrs

  private_app_subnet_cidrs =
    var.private_app_subnet_cidrs

  private_data_subnet_cidrs =
    var.private_data_subnet_cidrs

  enable_nat_gateway =
    var.enable_nat_gateway

  single_nat_gateway =
    var.single_nat_gateway

  enable_flow_logs =
    var.enable_flow_logs

  enable_vpc_endpoints =
    true

  tags =
    var.tags
}

module "eks" {
  source =
    "../../modules/eks"

  project_name =
    var.project_name

  environment =
    var.environment

  aws_region =
    var.aws_region

  cluster_name =
    "runtime"

  cluster_version =
    var.eks_cluster_version

  vpc_id =
    module.vpc.vpc_id

  private_subnet_ids =
    module.vpc.private_app_subnet_ids

  public_subnet_ids =
    module.vpc.public_subnet_ids

  endpoint_private_access =
    true

  endpoint_public_access =
    var.eks_endpoint_public_access

  public_access_cidrs =
    var.eks_public_access_cidrs

  node_instance_types =
    var.eks_node_instance_types

  node_desired_size =
    var.eks_node_desired_size

  node_min_size =
    var.eks_node_min_size

  node_max_size =
    var.eks_node_max_size

  enable_cluster_logging =
    var.enable_cluster_logging

  enable_irsa =
    true

  enable_cluster_autoscaler =
    true

  enable_metrics_server =
    true

  enable_aws_load_balancer_controller =
    true

  enable_external_dns =
    true

  enable_cert_manager =
    true

  enable_ebs_csi_driver =
    true

  enable_guardduty_runtime_monitoring =
    var.enable_guardduty_runtime_monitoring

  enable_network_policy =
    true

  enable_secrets_store_csi =
    true

  additional_security_group_ids =
    [
      module.vpc.application_security_group_id
    ]

  tags =
    var.tags
}

module "rds" {
  source =
    "../../modules/rds"

  project_name =
    var.project_name

  environment =
    var.environment

  aws_region =
    var.aws_region

  vpc_id =
    module.vpc.vpc_id

  private_subnet_ids =
    module.vpc.private_data_subnet_ids

  database_name =
    "autocto"

  database_username =
    "autocto_admin"

  database_password =
    var.database_password

  instance_class =
    var.database_instance_class

  allocated_storage =
    var.database_allocated_storage

  max_allocated_storage =
    var.database_max_allocated_storage

  multi_az =
    var.database_multi_az

  backup_retention_period =
    var.database_backup_retention_period

  deletion_protection =
    var.database_deletion_protection

  performance_insights_enabled =
    var.enable_performance_insights

  allowed_security_group_ids =
    [
      module.vpc.application_security_group_id,
      module.eks.node_security_group_id
    ]

  create_redis_cluster =
    false

  enable_database_proxy =
    true

  create_read_replica =
    true

  tags =
    var.tags
}

module "redis" {
  source =
    "../../modules/redis"

  project_name =
    var.project_name

  environment =
    var.environment

  aws_region =
    var.aws_region

  vpc_id =
    module.vpc.vpc_id

  private_subnet_ids =
    module.vpc.private_data_subnet_ids

  allowed_security_group_ids =
    [
      module.vpc.application_security_group_id,
      module.eks.node_security_group_id
    ]

  redis_cluster_id =
    "runtime-cache"

  redis_node_type =
    var.redis_node_type

  number_cache_clusters =
    var.redis_num_cache_nodes

  automatic_failover_enabled =
    true

  multi_az_enabled =
    true

  enable_auth_token =
    true

  auth_token =
    "CHANGE_ME_PRODUCTION_REDIS_AUTH_TOKEN"

  enable_cloudwatch_logs =
    true

  tags =
    var.tags
}

module "artifacts_bucket" {
  source =
    "../../modules/s3"

  providers = {
    aws =
      aws
  }

  project_name =
    var.project_name

  environment =
    var.environment

  aws_region =
    var.aws_region

  bucket_name =
    var.s3_bucket_name

  enable_versioning =
    true

  enable_object_lock =
    var.enable_object_lock

  enable_access_logging =
    false

  enable_inventory_reports =
    false

  enable_event_notifications =
    false

  enable_replication =
    var.enable_cross_region_replication

  replication_destination_bucket_arn =
    var.enable_cross_region_replication
    ? module.replication_bucket.bucket_arn
    : null

  force_destroy =
    false

  tags =
    var.tags
}

module "replication_bucket" {
  source =
    "../../modules/s3"

  providers = {
    aws =
      aws.replication
  }

  project_name =
    var.project_name

  environment =
    "${var.environment}-replica"

  aws_region =
    var.replication_region

  bucket_name =
    "${var.s3_bucket_name}-replica"

  enable_versioning =
    true

  enable_object_lock =
    true

  enable_access_logging =
    false

  enable_inventory_reports =
    false

  enable_event_notifications =
    false

  force_destroy =
    false

  tags =
    merge(
      var.tags,
      {
        ReplicationRole =
          "disaster-recovery"
      }
    )
}

module "cdn" {
  source =
    "../../modules/cdn"

  providers = {
    aws.us_east_1 =
      aws.us_east_1
  }

  project_name =
    var.project_name

  environment =
    var.environment

  domain_name =
    var.domain_name

  aliases =
    [
      "www.${var.domain_name}"
    ]

  origin_domain_name =
    module.artifacts_bucket.bucket_regional_domain_name

  origin_id =
    "autocto-artifacts-origin"

  enable_origin_shield =
    true

  enable_waf =
    var.enable_waf

  waf_rate_limit =
    var.waf_rate_limit

  price_class =
    var.cloudfront_price_class

  acm_certificate_arn =
    var.acm_certificate_arn

  enable_access_logging =
    false

  enable_origin_access_control =
    true

  tags =
    var.tags
}

data "aws_eks_cluster" "runtime" {
  name =
    module.eks.cluster_name
}

data "aws_eks_cluster_auth" "runtime" {
  name =
    module.eks.cluster_name
}

provider "kubernetes" {
  host =
    data.aws_eks_cluster.runtime.endpoint

  cluster_ca_certificate =
    base64decode(
      data.aws_eks_cluster.runtime.certificate_authority[0].data
    )

  token =
    data.aws_eks_cluster_auth.runtime.token
}

provider "helm" {
  kubernetes {
    host =
      data.aws_eks_cluster.runtime.endpoint

    cluster_ca_certificate =
      base64decode(
        data.aws_eks_cluster.runtime.certificate_authority[0].data
      )

    token =
      data.aws_eks_cluster_auth.runtime.token
  }
}

resource "kubernetes_namespace" "autocto" {
  metadata {
    name =
      "autocto"

    labels = {
      Runtime =
        "deterministic-orchestration"

      Governance =
        "audit-safe"

      Environment =
        "production"
    }
  }
}

resource "kubernetes_namespace" "observability" {
  metadata {
    name =
      "observability"

    labels = {
      Runtime =
        "deterministic-orchestration"

      Governance =
        "audit-safe"

      Environment =
        "production"
    }
  }
}

resource "kubernetes_namespace" "security" {
  metadata {
    name =
      "security"

    labels = {
      Runtime =
        "deterministic-orchestration"

      Governance =
        "audit-safe"

      Environment =
        "production"
    }
  }
}

resource "kubernetes_namespace" "workflows" {
  metadata {
    name =
      "workflows"

    labels = {
      Runtime =
        "deterministic-orchestration"

      Governance =
        "audit-safe"

      Environment =
        "production"
    }
  }
}

resource "helm_release" "metrics_server" {
  name =
    "metrics-server"

  repository =
    "https://kubernetes-sigs.github.io/metrics-server/"

  chart =
    "metrics-server"

  namespace =
    "kube-system"

  depends_on =
    [
      module.eks
    ]
}

resource "helm_release" "external_dns" {
  name =
    "external-dns"

  repository =
    "https://kubernetes-sigs.github.io/external-dns/"

  chart =
    "external-dns"

  namespace =
    "kube-system"

  set {
    name =
      "provider"

    value =
      "aws"
  }

  depends_on =
    [
      module.eks
    ]
}

resource "helm_release" "cert_manager" {
  name =
    "cert-manager"

  repository =
    "https://charts.jetstack.io"

  chart =
    "cert-manager"

  namespace =
    "cert-manager"

  create_namespace =
    true

  set {
    name =
      "installCRDs"

    value =
      "true"
  }

  depends_on =
    [
      module.eks
    ]
}

resource "helm_release" "cluster_autoscaler" {
  name =
    "cluster-autoscaler"

  repository =
    "https://kubernetes.github.io/autoscaler"

  chart =
    "cluster-autoscaler"

  namespace =
    "kube-system"

  set {
    name =
      "autoDiscovery.clusterName"

    value =
      module.eks.cluster_name
  }

  set {
    name =
      "awsRegion"

    value =
      var.aws_region
  }

  depends_on =
    [
      module.eks
    ]
}

resource "helm_release" "aws_load_balancer_controller" {
  name =
    "aws-load-balancer-controller"

  repository =
    "https://aws.github.io/eks-charts"

  chart =
    "aws-load-balancer-controller"

  namespace =
    "kube-system"

  set {
    name =
      "clusterName"

    value =
      module.eks.cluster_name
  }

  set {
    name =
      "region"

    value =
      var.aws_region
  }

  set {
    name =
      "vpcId"

    value =
      module.vpc.vpc_id
  }

  depends_on =
    [
      module.eks
    ]
}

resource "helm_release" "prometheus_stack" {
  name =
    "kube-prometheus-stack"

  repository =
    "https://prometheus-community.github.io/helm-charts"

  chart =
    "kube-prometheus-stack"

  namespace =
    kubernetes_namespace.observability.metadata[0].name

  depends_on =
    [
      kubernetes_namespace.observability,
      module.eks
    ]
}