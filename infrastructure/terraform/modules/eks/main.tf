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

  cluster_name =
    "${var.project_name}-${var.environment}-${var.cluster_name}";

  oidc_issuer =
    replace(
      aws_eks_cluster.main.identity[0].oidc[0].issuer,
      "https://",
      ""
    );
}

resource "aws_cloudwatch_log_group" "eks" {
  count =
    var.enable_cluster_logging
    ? 1
    : 0;

  name =
    "/aws/eks/${local.cluster_name}/control-plane"

  retention_in_days =
    var.log_retention_days

  tags =
    local.common_tags
}

resource "aws_kms_key" "eks" {
  count =
    var.enable_cluster_encryption
    ? 1
    : 0;

  description =
    "Governance-safe orchestration cluster secret encryption key"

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
              "EnableRootPermissions"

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
              "AllowClusterAdministration"

            Effect =
              "Allow"

            Principal = {
              AWS =
                var.kms_key_administrators
            }

            Action = [
              "kms:DescribeKey",
              "kms:CreateGrant",
              "kms:Decrypt",
              "kms:Encrypt",
              "kms:GenerateDataKey*",
              "kms:ReEncrypt*"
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
        "${local.cluster_name}-kms"
    }
  );
}

resource "aws_kms_alias" "eks" {
  count =
    var.enable_cluster_encryption
    ? 1
    : 0;

  name =
    "alias/${local.cluster_name}"

  target_key_id =
    aws_kms_key.eks[0].key_id
}

data "aws_caller_identity" "current" {}

resource "aws_iam_role" "cluster" {
  name =
    "${local.cluster_name}-cluster-role"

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
                "eks.amazonaws.com"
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

resource "aws_iam_role_policy_attachment" "cluster_policy" {
  role =
    aws_iam_role.cluster.name

  policy_arn =
    "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
}

resource "aws_iam_role_policy_attachment" "cluster_vpc_policy" {
  role =
    aws_iam_role.cluster.name

  policy_arn =
    "arn:aws:iam::aws:policy/AmazonEKSVPCResourceController"
}

resource "aws_security_group" "cluster" {
  name =
    "${local.cluster_name}-cluster-sg"

  description =
    "Governance-safe orchestration EKS control plane security group"

  vpc_id =
    var.vpc_id

  ingress {
    description =
      "Kubernetes API ingress"

    from_port =
      443

    to_port =
      443

    protocol =
      "tcp"

    cidr_blocks =
      var.public_access_cidrs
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
        "${local.cluster_name}-cluster-sg"
    }
  );
}

resource "aws_security_group" "node_group" {
  name =
    "${local.cluster_name}-node-group-sg"

  description =
    "Deterministic orchestration worker node security group"

  vpc_id =
    var.vpc_id

  ingress {
    description =
      "Worker node communication"

    from_port =
      0

    to_port =
      65535

    protocol =
      "tcp"

    self =
      true
  }

  ingress {
    description =
      "Control plane to worker nodes"

    from_port =
      1025

    to_port =
      65535

    protocol =
      "tcp"

    security_groups =
      [
        aws_security_group.cluster.id
      ]
  }

  ingress {
    description =
      "Kubelet communication"

    from_port =
      443

    to_port =
      443

    protocol =
      "tcp"

    security_groups =
      [
        aws_security_group.cluster.id
      ]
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
        "${local.cluster_name}-node-group-sg"
    }
  );
}

resource "aws_eks_cluster" "main" {
  name =
    local.cluster_name

  version =
    var.cluster_version

  role_arn =
    aws_iam_role.cluster.arn

  enabled_cluster_log_types =
    var.enable_cluster_logging
    ? var.cluster_log_types
    : []

  vpc_config {
    subnet_ids =
      concat(
        var.private_subnet_ids,
        var.public_subnet_ids
      )

    endpoint_private_access =
      var.endpoint_private_access

    endpoint_public_access =
      var.endpoint_public_access

    public_access_cidrs =
      var.public_access_cidrs

    security_group_ids =
      concat(
        [
          aws_security_group.cluster.id
        ],
        var.additional_security_group_ids
      )
  }

  dynamic "encryption_config" {
    for_each =
      var.enable_cluster_encryption
      ? [1]
      : [];

    content {
      provider {
        key_arn =
          aws_kms_key.eks[0].arn
      }

      resources =
        [
          "secrets"
        ]
    }
  }

  access_config {
    authentication_mode =
      "API_AND_CONFIG_MAP"

    bootstrap_cluster_creator_admin_permissions =
      true
  }

  depends_on =
    [
      aws_iam_role_policy_attachment.cluster_policy,
      aws_iam_role_policy_attachment.cluster_vpc_policy,
      aws_cloudwatch_log_group.eks
    ]

  tags = merge(
    local.common_tags,
    {
      Name =
        local.cluster_name
    }
  );
}

resource "aws_iam_role" "node_group" {
  name =
    "${local.cluster_name}-node-group-role"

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
                "ec2.amazonaws.com"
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

resource "aws_iam_role_policy_attachment" "worker_node_policy" {
  role =
    aws_iam_role.node_group.name

  policy_arn =
    "arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy"
}

resource "aws_iam_role_policy_attachment" "cni_policy" {
  role =
    aws_iam_role.node_group.name

  policy_arn =
    "arn:aws:iam::aws:policy/AmazonEKS_CNI_Policy"
}

resource "aws_iam_role_policy_attachment" "ecr_read_only" {
  role =
    aws_iam_role.node_group.name

  policy_arn =
    "arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly"
}

resource "aws_iam_role_policy_attachment" "ssm_managed_instance" {
  role =
    aws_iam_role.node_group.name

  policy_arn =
    "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_eks_node_group" "main" {
  cluster_name =
    aws_eks_cluster.main.name

  node_group_name =
    "${local.cluster_name}-runtime"

  node_role_arn =
    aws_iam_role.node_group.arn

  subnet_ids =
    var.private_subnet_ids

  instance_types =
    var.node_instance_types

  capacity_type =
    var.node_capacity_type

  ami_type =
    "AL2_x86_64"

  disk_size =
    100

  scaling_config {
    desired_size =
      var.node_desired_size

    min_size =
      var.node_min_size

    max_size =
      var.node_max_size
  }

  update_config {
    max_unavailable_percentage =
      25
  }

  labels = {
    Runtime =
      "deterministic-orchestration"

    Governance =
      "audit-safe"

    Environment =
      var.environment
  }

  depends_on =
    [
      aws_iam_role_policy_attachment.worker_node_policy,
      aws_iam_role_policy_attachment.cni_policy,
      aws_iam_role_policy_attachment.ecr_read_only,
      aws_iam_role_policy_attachment.ssm_managed_instance
    ]

  tags = merge(
    local.common_tags,
    {
      Name =
        "${local.cluster_name}-runtime-node-group"
    }
  );
}

resource "aws_iam_openid_connect_provider" "eks" {
  count =
    var.enable_irsa
    ? 1
    : 0;

  client_id_list =
    [
      "sts.amazonaws.com"
    ]

  thumbprint_list =
    [
      data.tls_certificate.eks.certificates[0].sha1_fingerprint
    ]

  url =
    aws_eks_cluster.main.identity[0].oidc[0].issuer

  tags =
    local.common_tags
}

data "tls_certificate" "eks" {
  url =
    aws_eks_cluster.main.identity[0].oidc[0].issuer
}

resource "aws_eks_addon" "vpc_cni" {
  cluster_name =
    aws_eks_cluster.main.name

  addon_name =
    "vpc-cni"

  resolve_conflicts_on_create =
    "OVERWRITE"

  resolve_conflicts_on_update =
    "OVERWRITE"

  tags =
    local.common_tags
}

resource "aws_eks_addon" "coredns" {
  cluster_name =
    aws_eks_cluster.main.name

  addon_name =
    "coredns"

  resolve_conflicts_on_create =
    "OVERWRITE"

  resolve_conflicts_on_update =
    "OVERWRITE"

  depends_on =
    [
      aws_eks_node_group.main
    ]

  tags =
    local.common_tags
}

resource "aws_eks_addon" "kube_proxy" {
  cluster_name =
    aws_eks_cluster.main.name

  addon_name =
    "kube-proxy"

  resolve_conflicts_on_create =
    "OVERWRITE"

  resolve_conflicts_on_update =
    "OVERWRITE"

  tags =
    local.common_tags
}

resource "aws_iam_role" "ebs_csi_driver" {
  count =
    var.enable_ebs_csi_driver &&
    var.enable_irsa
    ? 1
    : 0;

  name =
    "${local.cluster_name}-ebs-csi-role"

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
              Federated =
                aws_iam_openid_connect_provider.eks[0].arn
            }

            Action =
              "sts:AssumeRoleWithWebIdentity"

            Condition = {
              StringEquals = {
                "${local.oidc_issuer}:sub" =
                  "system:serviceaccount:kube-system:ebs-csi-controller-sa"
              }
            }
          }
        ]
      }
    )

  tags =
    local.common_tags
}

resource "aws_iam_role_policy_attachment" "ebs_csi_driver" {
  count =
    var.enable_ebs_csi_driver &&
    var.enable_irsa
    ? 1
    : 0;

  role =
    aws_iam_role.ebs_csi_driver[0].name

  policy_arn =
    "arn:aws:iam::aws:policy/service-role/AmazonEBSCSIDriverPolicy"
}

resource "aws_eks_addon" "ebs_csi_driver" {
  count =
    var.enable_ebs_csi_driver
    ? 1
    : 0;

  cluster_name =
    aws_eks_cluster.main.name

  addon_name =
    "aws-ebs-csi-driver"

  service_account_role_arn =
    var.enable_irsa
    ? aws_iam_role.ebs_csi_driver[0].arn
    : null

  resolve_conflicts_on_create =
    "OVERWRITE"

  resolve_conflicts_on_update =
    "OVERWRITE"

  tags =
    local.common_tags
}

resource "aws_eks_fargate_profile" "main" {
  count =
    var.create_fargate_profiles
    ? length(
        var.fargate_namespaces
      )
    : 0;

  cluster_name =
    aws_eks_cluster.main.name

  fargate_profile_name =
    "${local.cluster_name}-${var.fargate_namespaces[count.index]}"

  pod_execution_role_arn =
    aws_iam_role.fargate[0].arn

  subnet_ids =
    var.private_subnet_ids

  selector {
    namespace =
      var.fargate_namespaces[count.index]
  }

  tags =
    local.common_tags
}

resource "aws_iam_role" "fargate" {
  count =
    var.create_fargate_profiles
    ? 1
    : 0;

  name =
    "${local.cluster_name}-fargate-role"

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
                "eks-fargate-pods.amazonaws.com"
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

resource "aws_iam_role_policy_attachment" "fargate" {
  count =
    var.create_fargate_profiles
    ? 1
    : 0;

  role =
    aws_iam_role.fargate[0].name

  policy_arn =
    "arn:aws:iam::aws:policy/AmazonEKSFargatePodExecutionRolePolicy"
}