output "vpc_id" {
  description =
    "Primary VPC identifier for deterministic orchestration runtime"

  value =
    aws_vpc.main.id
}

output "vpc_arn" {
  description =
    "Primary VPC ARN"

  value =
    aws_vpc.main.arn
}

output "vpc_cidr_block" {
  description =
    "Primary orchestration VPC CIDR block"

  value =
    aws_vpc.main.cidr_block
}

output "internet_gateway_id" {
  description =
    "Internet gateway identifier for edge ingress routing"

  value =
    aws_internet_gateway.main.id
}

output "public_subnet_ids" {
  description =
    "Public subnet identifiers for ingress and edge orchestration workloads"

  value =
    aws_subnet.public[*].id
}

output "public_subnet_cidrs" {
  description =
    "Public subnet CIDR ranges"

  value =
    aws_subnet.public[*].cidr_block
}

output "private_app_subnet_ids" {
  description =
    "Private application subnet identifiers for orchestration runtime services"

  value =
    aws_subnet.private_app[*].id
}

output "private_app_subnet_cidrs" {
  description =
    "Private application subnet CIDR ranges"

  value =
    aws_subnet.private_app[*].cidr_block
}

output "private_data_subnet_ids" {
  description =
    "Private data subnet identifiers for audit-safe persistence infrastructure"

  value =
    aws_subnet.private_data[*].id
}

output "private_data_subnet_cidrs" {
  description =
    "Private data subnet CIDR ranges"

  value =
    aws_subnet.private_data[*].cidr_block
}

output "availability_zones" {
  description =
    "Availability zones configured for high-availability orchestration runtime"

  value =
    var.availability_zones
}

output "nat_gateway_ids" {
  description =
    "NAT gateway identifiers for controlled outbound orchestration connectivity"

  value =
    aws_nat_gateway.main[*].id
}

output "public_route_table_id" {
  description =
    "Public route table identifier"

  value =
    aws_route_table.public.id
}

output "private_app_route_table_ids" {
  description =
    "Private application route table identifiers"

  value =
    aws_route_table.private_app[*].id
}

output "private_data_route_table_ids" {
  description =
    "Private data route table identifiers"

  value =
    aws_route_table.private_data[*].id
}

output "flow_log_group_name" {
  description =
    "CloudWatch log group for immutable VPC flow telemetry"

  value =
    var.enable_flow_logs
    ? aws_cloudwatch_log_group.vpc_flow_logs[0].name
    : null
}

output "flow_log_group_arn" {
  description =
    "CloudWatch log group ARN for governance-safe network observability"

  value =
    var.enable_flow_logs
    ? aws_cloudwatch_log_group.vpc_flow_logs[0].arn
    : null
}

output "vpc_flow_log_id" {
  description =
    "VPC flow log identifier"

  value =
    var.enable_flow_logs
    ? aws_flow_log.main[0].id
    : null
}

output "s3_vpc_endpoint_id" {
  description =
    "Private S3 VPC endpoint identifier"

  value =
    var.enable_vpc_endpoints
    ? aws_vpc_endpoint.s3[0].id
    : null
}

output "ecr_api_vpc_endpoint_id" {
  description =
    "Private ECR API VPC endpoint identifier"

  value =
    var.enable_vpc_endpoints
    ? aws_vpc_endpoint.ecr_api[0].id
    : null
}

output "ecr_dkr_vpc_endpoint_id" {
  description =
    "Private ECR Docker registry VPC endpoint identifier"

  value =
    var.enable_vpc_endpoints
    ? aws_vpc_endpoint.ecr_dkr[0].id
    : null
}

output "cloudwatch_logs_vpc_endpoint_id" {
  description =
    "Private CloudWatch Logs VPC endpoint identifier"

  value =
    var.enable_vpc_endpoints
    ? aws_vpc_endpoint.logs[0].id
    : null
}

output "ssm_vpc_endpoint_id" {
  description =
    "Private Systems Manager VPC endpoint identifier"

  value =
    var.enable_vpc_endpoints
    ? aws_vpc_endpoint.ssm[0].id
    : null
}

output "ec2_messages_vpc_endpoint_id" {
  description =
    "Private EC2 messages VPC endpoint identifier"

  value =
    var.enable_vpc_endpoints
    ? aws_vpc_endpoint.ec2messages[0].id
    : null
}

output "ssm_messages_vpc_endpoint_id" {
  description =
    "Private SSM messages VPC endpoint identifier"

  value =
    var.enable_vpc_endpoints
    ? aws_vpc_endpoint.ssmmessages[0].id
    : null
}

output "bastion_security_group_id" {
  description =
    "Governance-safe bastion security group identifier"

  value =
    var.create_bastion_security_group
    ? aws_security_group.bastion[0].id
    : null
}

output "application_security_group_id" {
  description =
    "Application orchestration security group identifier"

  value =
    aws_security_group.application.id
}

output "data_security_group_id" {
  description =
    "Audit-safe persistence security group identifier"

  value =
    aws_security_group.data.id
}

output "network_acl_public_id" {
  description =
    "Public subnet network ACL identifier"

  value =
    aws_network_acl.public.id
}

output "network_acl_private_app_id" {
  description =
    "Private application subnet network ACL identifier"

  value =
    aws_network_acl.private_app.id
}

output "network_acl_private_data_id" {
  description =
    "Private data subnet network ACL identifier"

  value =
    aws_network_acl.private_data.id
}

output "orchestration_runtime_summary" {
  description =
    "Deterministic orchestration infrastructure runtime summary"

  value = {
    project_name =
      var.project_name

    environment =
      var.environment

    region =
      var.aws_region

    high_availability =
      length(
        var.availability_zones
      ) >= 2

    nat_gateway_enabled =
      var.enable_nat_gateway

    flow_logs_enabled =
      var.enable_flow_logs

    vpc_endpoints_enabled =
      var.enable_vpc_endpoints

    governance_state =
      "audit-safe"

    runtime_mode =
      "deterministic-sequential"
  }
}