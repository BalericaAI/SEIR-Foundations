# Two security groups, no ingress on either.
#
# - host:    the EC2 container instance (image pulls, ECS agent, SSM).
# - scanner: the task ENI (awsvpc). This is the source address of every probe,
#            so target security groups/NACLs must allow inbound from it.
#            In the same VPC or across peering (same region) you can reference
#            this SG ID; across a Transit Gateway, allow the subnet CIDRs instead.

resource "aws_security_group" "host" {
  name        = "${var.name_prefix}-host"
  description = "OpenVAS ECS container instance"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_egress_rule" "host_all" {
  security_group_id = aws_security_group.host.id
  description       = "Image pulls (Greenbone registry, ECR), ECS/SSM endpoints"
  ip_protocol       = "-1"
  cidr_ipv4         = "0.0.0.0/0"
}

resource "aws_security_group" "scanner" {
  name        = "${var.name_prefix}-scanner"
  description = "OpenVAS scan task ENI - source of all scan traffic"
  vpc_id      = var.vpc_id
}

# A vulnerability scanner needs every port/protocol toward its targets, plus
# HTTPS to S3 for report upload. Tighten to target CIDRs + S3 prefix list if
# your policy requires it.
resource "aws_vpc_security_group_egress_rule" "scanner_all" {
  security_group_id = aws_security_group.scanner.id
  description       = "Scan traffic to targets and report upload to S3"
  ip_protocol       = "-1"
  cidr_ipv4         = "0.0.0.0/0"
}
