# locals.tf
# Gate 06 — Variables, Types, Validation and Locals (exercise copy)
# This file mirrors main-project/locals.tf for the isolated validation exercise.
#
# Derives all nine /24 subnet CIDRs and common tags from terraform.tfvars inputs.
# cidrsubnet(prefix, 8, N) extends the /16 by 8 bits to produce /24 number N.
# Map keys are AZ names (stable identifiers for for_each in vpc.tf, subnets.tf, routing.tf).

locals {
  vpc_cidr = "${var.network_prefix}.0.0/16"

  public_subnets = {
    for index, az in var.availability_zones : az => {
      cidr = cidrsubnet(local.vpc_cidr, 8, var.public_subnet_numbers[index])
      az   = az
    }
  }

  private1_subnets = {
    for index, az in var.availability_zones : az => {
      cidr = cidrsubnet(local.vpc_cidr, 8, var.private1_subnet_numbers[index])
      az   = az
    }
  }

  private2_subnets = {
    for index, az in var.availability_zones : az => {
      cidr = cidrsubnet(local.vpc_cidr, 8, var.private2_subnet_numbers[index])
      az   = az
    }
  }

  common_tags = {
    Project     = var.project_name
    Student     = var.student_name
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}
