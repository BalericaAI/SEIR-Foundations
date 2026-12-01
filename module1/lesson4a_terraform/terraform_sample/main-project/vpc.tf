# vpc.tf
# Gate 10 — VPC and Dynamic Subnet Creation
#
# Creates one nondefault VPC. AWS assigns the VPC ID after creation;
# all dependent resources reference aws_vpc.balerica.id rather than
# a hardcoded ID. instance_tenancy = "default" means shared AWS hardware
# tenancy — it is NOT the AWS default VPC.

resource "aws_vpc" "balerica" {
  cidr_block           = local.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  instance_tenancy     = "default"

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-vpc"
  })
}
