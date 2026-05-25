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

      Governance =
        "Audit-Safe"

      Runtime =
        "Deterministic-Orchestration"
    },
    var.tags
  );

  nat_gateway_count =
    var.enable_nat_gateway
    ? (
        var.single_nat_gateway
        ? 1
        : length(
            var.availability_zones
          )
      )
    : 0;
}

resource "aws_vpc" "main" {
  cidr_block =
    var.vpc_cidr

  enable_dns_support =
    var.enable_dns_support

  enable_dns_hostnames =
    var.enable_dns_hostnames

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-vpc"
    }
  );
}

resource "aws_internet_gateway" "main" {
  vpc_id =
    aws_vpc.main.id

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-igw"
    }
  );
}

resource "aws_subnet" "public" {
  count =
    length(
      var.public_subnet_cidrs
    );

  vpc_id =
    aws_vpc.main.id

  cidr_block =
    var.public_subnet_cidrs[count.index]

  availability_zone =
    var.availability_zones[count.index]

  map_public_ip_on_launch =
    true

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-public-${count.index + 1}"

      Tier =
        "public"

      Runtime =
        "edge-ingress"
    }
  );
}

resource "aws_subnet" "private_app" {
  count =
    length(
      var.private_app_subnet_cidrs
    );

  vpc_id =
    aws_vpc.main.id

  cidr_block =
    var.private_app_subnet_cidrs[count.index]

  availability_zone =
    var.availability_zones[count.index]

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-private-app-${count.index + 1}"

      Tier =
        "private-application"

      Runtime =
        "orchestration-runtime"
    }
  );
}

resource "aws_subnet" "private_data" {
  count =
    length(
      var.private_data_subnet_cidrs
    );

  vpc_id =
    aws_vpc.main.id

  cidr_block =
    var.private_data_subnet_cidrs[count.index]

  availability_zone =
    var.availability_zones[count.index]

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-private-data-${count.index + 1}"

      Tier =
        "private-data"

      Runtime =
        "audit-persistence"
    }
  );
}

resource "aws_eip" "nat" {
  count =
    local.nat_gateway_count;

  domain =
    "vpc"

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-nat-eip-${count.index + 1}"
    }
  );

  depends_on =
    [
      aws_internet_gateway.main
    ];
}

resource "aws_nat_gateway" "main" {
  count =
    local.nat_gateway_count;

  allocation_id =
    aws_eip.nat[count.index].id

  subnet_id =
    aws_subnet.public[
      var.single_nat_gateway
      ? 0
      : count.index
    ].id

  connectivity_type =
    "public"

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-nat-${count.index + 1}"

      Runtime =
        "controlled-egress"
    }
  );

  depends_on =
    [
      aws_internet_gateway.main
    ];
}

resource "aws_route_table" "public" {
  vpc_id =
    aws_vpc.main.id

  route {
    cidr_block =
      "0.0.0.0/0"

    gateway_id =
      aws_internet_gateway.main.id
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-public-rt"
    }
  );
}

resource "aws_route_table_association" "public" {
  count =
    length(
      aws_subnet.public
    );

  subnet_id =
    aws_subnet.public[count.index].id

  route_table_id =
    aws_route_table.public.id
}

resource "aws_route_table" "private_app" {
  count =
    length(
      aws_subnet.private_app
    );

  vpc_id =
    aws_vpc.main.id

  dynamic "route" {
    for_each =
      var.enable_nat_gateway
      ? [1]
      : [];

    content {
      cidr_block =
        "0.0.0.0/0"

      nat_gateway_id =
        aws_nat_gateway.main[
          var.single_nat_gateway
          ? 0
          : count.index
        ].id
    }
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-private-app-rt-${count.index + 1}"
    }
  );
}

resource "aws_route_table_association" "private_app" {
  count =
    length(
      aws_subnet.private_app
    );

  subnet_id =
    aws_subnet.private_app[count.index].id

  route_table_id =
    aws_route_table.private_app[count.index].id
}

resource "aws_route_table" "private_data" {
  count =
    length(
      aws_subnet.private_data
    );

  vpc_id =
    aws_vpc.main.id

  dynamic "route" {
    for_each =
      var.enable_nat_gateway
      ? [1]
      : [];

    content {
      cidr_block =
        "0.0.0.0/0"

      nat_gateway_id =
        aws_nat_gateway.main[
          var.single_nat_gateway
          ? 0
          : count.index
        ].id
    }
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-private-data-rt-${count.index + 1}"
    }
  );
}

resource "aws_route_table_association" "private_data" {
  count =
    length(
      aws_subnet.private_data
    );

  subnet_id =
    aws_subnet.private_data[count.index].id

  route_table_id =
    aws_route_table.private_data[count.index].id
}

resource "aws_cloudwatch_log_group" "vpc_flow_logs" {
  count =
    var.enable_flow_logs
    ? 1
    : 0;

  name =
    "/aws/vpc/${var.project_name}/${var.environment}/flow-logs"

  retention_in_days =
    var.flow_log_retention_days

  tags =
    local.common_tags
}

resource "aws_iam_role" "flow_logs" {
  count =
    var.enable_flow_logs
    ? 1
    : 0;

  name =
    "${var.project_name}-${var.environment}-flow-logs-role"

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
                "vpc-flow-logs.amazonaws.com"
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

resource "aws_iam_role_policy" "flow_logs" {
  count =
    var.enable_flow_logs
    ? 1
    : 0;

  name =
    "${var.project_name}-${var.environment}-flow-logs-policy"

  role =
    aws_iam_role.flow_logs[0].id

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
              "logs:CreateLogGroup",
              "logs:CreateLogStream",
              "logs:PutLogEvents",
              "logs:DescribeLogGroups",
              "logs:DescribeLogStreams"
            ]

            Resource =
              "*"
          }
        ]
      }
    )
}

resource "aws_flow_log" "main" {
  count =
    var.enable_flow_logs
    ? 1
    : 0;

  iam_role_arn =
    aws_iam_role.flow_logs[0].arn

  log_destination =
    aws_cloudwatch_log_group.vpc_flow_logs[0].arn

  traffic_type =
    "ALL"

  vpc_id =
    aws_vpc.main.id

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-flow-logs"
    }
  );
}

resource "aws_security_group" "application" {
  name =
    "${var.project_name}-${var.environment}-application-sg"

  description =
    "Deterministic orchestration application security group"

  vpc_id =
    aws_vpc.main.id

  ingress {
    description =
      "HTTPS ingress"

    from_port =
      443

    to_port =
      443

    protocol =
      "tcp"

    cidr_blocks =
      var.allowed_ingress_cidrs
  }

  ingress {
    description =
      "HTTP ingress"

    from_port =
      80

    to_port =
      80

    protocol =
      "tcp"

    cidr_blocks =
      var.allowed_ingress_cidrs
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
        "${var.project_name}-${var.environment}-application-sg"
    }
  );
}

resource "aws_security_group" "data" {
  name =
    "${var.project_name}-${var.environment}-data-sg"

  description =
    "Audit-safe persistence security group"

  vpc_id =
    aws_vpc.main.id

  ingress {
    description =
      "PostgreSQL ingress from orchestration runtime"

    from_port =
      5432

    to_port =
      5432

    protocol =
      "tcp"

    security_groups =
      [
        aws_security_group.application.id
      ]
  }

  ingress {
    description =
      "Redis ingress from orchestration runtime"

    from_port =
      6379

    to_port =
      6379

    protocol =
      "tcp"

    security_groups =
      [
        aws_security_group.application.id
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
        "${var.project_name}-${var.environment}-data-sg"
    }
  );
}

resource "aws_security_group" "bastion" {
  count =
    var.create_bastion_security_group
    ? 1
    : 0;

  name =
    "${var.project_name}-${var.environment}-bastion-sg"

  description =
    "Governance-safe bastion runtime security group"

  vpc_id =
    aws_vpc.main.id

  ingress {
    description =
      "SSH ingress"

    from_port =
      22

    to_port =
      22

    protocol =
      "tcp"

    cidr_blocks =
      var.bastion_allowed_cidrs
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
        "${var.project_name}-${var.environment}-bastion-sg"
    }
  );
}

resource "aws_network_acl" "public" {
  vpc_id =
    aws_vpc.main.id

  subnet_ids =
    aws_subnet.public[*].id

  ingress {
    rule_no =
      100

    protocol =
      "-1"

    action =
      "allow"

    cidr_block =
      "0.0.0.0/0"

    from_port =
      0

    to_port =
      0
  }

  egress {
    rule_no =
      100

    protocol =
      "-1"

    action =
      "allow"

    cidr_block =
      "0.0.0.0/0"

    from_port =
      0

    to_port =
      0
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-public-nacl"
    }
  );
}

resource "aws_network_acl" "private_app" {
  vpc_id =
    aws_vpc.main.id

  subnet_ids =
    aws_subnet.private_app[*].id

  ingress {
    rule_no =
      100

    protocol =
      "-1"

    action =
      "allow"

    cidr_block =
      var.vpc_cidr

    from_port =
      0

    to_port =
      0
  }

  egress {
    rule_no =
      100

    protocol =
      "-1"

    action =
      "allow"

    cidr_block =
      "0.0.0.0/0"

    from_port =
      0

    to_port =
      0
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-private-app-nacl"
    }
  );
}

resource "aws_network_acl" "private_data" {
  vpc_id =
    aws_vpc.main.id

  subnet_ids =
    aws_subnet.private_data[*].id

  ingress {
    rule_no =
      100

    protocol =
      "-1"

    action =
      "allow"

    cidr_block =
      var.vpc_cidr

    from_port =
      0

    to_port =
      0
  }

  egress {
    rule_no =
      100

    protocol =
      "-1"

    action =
      "allow"

    cidr_block =
      "0.0.0.0/0"

    from_port =
      0

    to_port =
      0
  }

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-private-data-nacl"
    }
  );
}

resource "aws_vpc_endpoint" "s3" {
  count =
    var.enable_vpc_endpoints
    ? 1
    : 0;

  vpc_id =
    aws_vpc.main.id

  service_name =
    "com.amazonaws.${var.aws_region}.s3"

  vpc_endpoint_type =
    "Gateway"

  route_table_ids =
    concat(
      [
        aws_route_table.public.id
      ],
      aws_route_table.private_app[*].id,
      aws_route_table.private_data[*].id
    )

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-s3-endpoint"
    }
  );
}

resource "aws_vpc_endpoint" "ecr_api" {
  count =
    var.enable_vpc_endpoints
    ? 1
    : 0;

  vpc_id =
    aws_vpc.main.id

  service_name =
    "com.amazonaws.${var.aws_region}.ecr.api"

  vpc_endpoint_type =
    "Interface"

  subnet_ids =
    aws_subnet.private_app[*].id

  security_group_ids =
    [
      aws_security_group.application.id
    ]

  private_dns_enabled =
    true

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-ecr-api-endpoint"
    }
  );
}

resource "aws_vpc_endpoint" "ecr_dkr" {
  count =
    var.enable_vpc_endpoints
    ? 1
    : 0;

  vpc_id =
    aws_vpc.main.id

  service_name =
    "com.amazonaws.${var.aws_region}.ecr.dkr"

  vpc_endpoint_type =
    "Interface"

  subnet_ids =
    aws_subnet.private_app[*].id

  security_group_ids =
    [
      aws_security_group.application.id
    ]

  private_dns_enabled =
    true

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-ecr-dkr-endpoint"
    }
  );
}

resource "aws_vpc_endpoint" "logs" {
  count =
    var.enable_vpc_endpoints
    ? 1
    : 0;

  vpc_id =
    aws_vpc.main.id

  service_name =
    "com.amazonaws.${var.aws_region}.logs"

  vpc_endpoint_type =
    "Interface"

  subnet_ids =
    aws_subnet.private_app[*].id

  security_group_ids =
    [
      aws_security_group.application.id
    ]

  private_dns_enabled =
    true

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-logs-endpoint"
    }
  );
}

resource "aws_vpc_endpoint" "ssm" {
  count =
    var.enable_vpc_endpoints
    ? 1
    : 0;

  vpc_id =
    aws_vpc.main.id

  service_name =
    "com.amazonaws.${var.aws_region}.ssm"

  vpc_endpoint_type =
    "Interface"

  subnet_ids =
    aws_subnet.private_app[*].id

  security_group_ids =
    [
      aws_security_group.application.id
    ]

  private_dns_enabled =
    true

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-ssm-endpoint"
    }
  );
}

resource "aws_vpc_endpoint" "ec2messages" {
  count =
    var.enable_vpc_endpoints
    ? 1
    : 0;

  vpc_id =
    aws_vpc.main.id

  service_name =
    "com.amazonaws.${var.aws_region}.ec2messages"

  vpc_endpoint_type =
    "Interface"

  subnet_ids =
    aws_subnet.private_app[*].id

  security_group_ids =
    [
      aws_security_group.application.id
    ]

  private_dns_enabled =
    true

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-ec2messages-endpoint"
    }
  );
}

resource "aws_vpc_endpoint" "ssmmessages" {
  count =
    var.enable_vpc_endpoints
    ? 1
    : 0;

  vpc_id =
    aws_vpc.main.id

  service_name =
    "com.amazonaws.${var.aws_region}.ssmmessages"

  vpc_endpoint_type =
    "Interface"

  subnet_ids =
    aws_subnet.private_app[*].id

  security_group_ids =
    [
      aws_security_group.application.id
    ]

  private_dns_enabled =
    true

  tags = merge(
    local.common_tags,
    {
      Name =
        "${var.project_name}-${var.environment}-ssmmessages-endpoint"
    }
  );
}