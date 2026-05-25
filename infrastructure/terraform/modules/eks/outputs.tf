output "cluster_id" {
  description =
    "Deterministic orchestration EKS cluster identifier"

  value =
    aws_eks_cluster.main.id
}

output "cluster_name" {
  description =
    "Governance-safe orchestration cluster name"

  value =
    aws_eks_cluster.main.name
}

output "cluster_arn" {
  description =
    "Amazon Resource Name for orchestration runtime cluster"

  value =
    aws_eks_cluster.main.arn
}

output "cluster_version" {
  description =
    "Kubernetes version running in orchestration runtime"

  value =
    aws_eks_cluster.main.version
}

output "cluster_endpoint" {
  description =
    "Kubernetes API server endpoint"

  value =
    aws_eks_cluster.main.endpoint
}

output "cluster_certificate_authority_data" {
  description =
    "Base64 encoded certificate authority data for orchestration cluster access"

  value =
    aws_eks_cluster.main.certificate_authority[0].data

  sensitive =
    true
}

output "cluster_security_group_id" {
  description =
    "Primary orchestration cluster security group identifier"

  value =
    aws_eks_cluster.main.vpc_config[0].cluster_security_group_id
}

output "cluster_primary_security_group_id" {
  description =
    "Primary security group associated with deterministic orchestration cluster"

  value =
    aws_eks_cluster.main.vpc_config[0].cluster_security_group_id
}

output "node_security_group_id" {
  description =
    "Security group identifier for orchestration runtime worker nodes"

  value =
    aws_security_group.node_group.id
}

output "cluster_iam_role_arn" {
  description =
    "IAM role ARN assigned to orchestration control plane"

  value =
    aws_iam_role.cluster.arn
}

output "node_group_iam_role_arn" {
  description =
    "IAM role ARN assigned to orchestration runtime worker nodes"

  value =
    aws_iam_role.node_group.arn
}

output "node_group_id" {
  description =
    "Managed orchestration worker node group identifier"

  value =
    aws_eks_node_group.main.id
}

output "node_group_status" {
  description =
    "Current orchestration worker node group status"

  value =
    aws_eks_node_group.main.status
}

output "node_group_capacity_type" {
  description =
    "Capacity strategy for orchestration runtime worker nodes"

  value =
    aws_eks_node_group.main.capacity_type
}

output "node_group_scaling_configuration" {
  description =
    "Scaling configuration for orchestration runtime worker nodes"

  value = {
    desired_size =
      aws_eks_node_group.main.scaling_config[0].desired_size

    min_size =
      aws_eks_node_group.main.scaling_config[0].min_size

    max_size =
      aws_eks_node_group.main.scaling_config[0].max_size
  }
}

output "kms_key_arn" {
  description =
    "KMS encryption key ARN for governance-safe orchestration secret encryption"

  value =
    var.enable_cluster_encryption
    ? aws_kms_key.eks[0].arn
    : null
}

output "kms_key_id" {
  description =
    "KMS encryption key identifier"

  value =
    var.enable_cluster_encryption
    ? aws_kms_key.eks[0].key_id
    : null
}

output "cloudwatch_log_group_name" {
  description =
    "CloudWatch log group for immutable orchestration audit telemetry"

  value =
    var.enable_cluster_logging
    ? aws_cloudwatch_log_group.eks[0].name
    : null
}

output "cloudwatch_log_group_arn" {
  description =
    "CloudWatch log group ARN for governance-safe cluster observability"

  value =
    var.enable_cluster_logging
    ? aws_cloudwatch_log_group.eks[0].arn
    : null
}

output "oidc_provider_arn" {
  description =
    "OIDC provider ARN for IAM Roles for Service Accounts integration"

  value =
    var.enable_irsa
    ? aws_iam_openid_connect_provider.eks[0].arn
    : null
}

output "oidc_provider_url" {
  description =
    "OIDC issuer URL for orchestration runtime identity federation"

  value =
    aws_eks_cluster.main.identity[0].oidc[0].issuer
}

output "cluster_autoscaler_role_arn" {
  description =
    "IAM role ARN for deterministic orchestration cluster autoscaler"

  value =
    var.enable_cluster_autoscaler
    ? aws_iam_role.cluster_autoscaler[0].arn
    : null
}

output "aws_load_balancer_controller_role_arn" {
  description =
    "IAM role ARN for AWS Load Balancer Controller"

  value =
    var.enable_aws_load_balancer_controller
    ? aws_iam_role.aws_load_balancer_controller[0].arn
    : null
}

output "external_dns_role_arn" {
  description =
    "IAM role ARN for ExternalDNS orchestration runtime synchronization"

  value =
    var.enable_external_dns
    ? aws_iam_role.external_dns[0].arn
    : null
}

output "ebs_csi_driver_role_arn" {
  description =
    "IAM role ARN for Amazon EBS CSI driver"

  value =
    var.enable_ebs_csi_driver
    ? aws_iam_role.ebs_csi_driver[0].arn
    : null
}

output "efs_csi_driver_role_arn" {
  description =
    "IAM role ARN for Amazon EFS CSI driver"

  value =
    var.enable_efs_csi_driver
    ? aws_iam_role.efs_csi_driver[0].arn
    : null
}

output "fargate_profile_ids" {
  description =
    "Governance-safe Fargate profile identifiers"

  value =
    var.create_fargate_profiles
    ? aws_eks_fargate_profile.main[*].id
    : []
}

output "fargate_profile_statuses" {
  description =
    "Operational statuses for orchestration Fargate profiles"

  value =
    var.create_fargate_profiles
    ? aws_eks_fargate_profile.main[*].status
    : []
}

output "kubectl_configuration" {
  description =
    "Kubectl configuration values for deterministic orchestration runtime access"

  value = {
    cluster_name =
      aws_eks_cluster.main.name

    endpoint =
      aws_eks_cluster.main.endpoint

    region =
      var.aws_region

    certificate_authority_data =
      aws_eks_cluster.main.certificate_authority[0].data
  }

  sensitive =
    true
}

output "orchestration_runtime_summary" {
  description =
    "Governance-safe orchestration runtime deployment summary"

  value = {
    project_name =
      var.project_name

    environment =
      var.environment

    cluster_name =
      aws_eks_cluster.main.name

    kubernetes_version =
      aws_eks_cluster.main.version

    runtime_mode =
      "deterministic-sequential"

    governance_state =
      "audit-safe"

    endpoint_private_access =
      var.endpoint_private_access

    endpoint_public_access =
      var.endpoint_public_access

    irsa_enabled =
      var.enable_irsa

    encryption_enabled =
      var.enable_cluster_encryption

    cluster_logging_enabled =
      var.enable_cluster_logging

    autoscaler_enabled =
      var.enable_cluster_autoscaler

    metrics_server_enabled =
      var.enable_metrics_server

    guardduty_runtime_monitoring =
      var.enable_guardduty_runtime_monitoring
  }
}