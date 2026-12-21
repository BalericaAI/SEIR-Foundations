terraform {
  required_version = ">= 1.15"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
  # edit "bucket =" and "region =" arguments to appropriate values
  backend "s3" {
    bucket       = "<your s3 bucket for terraform state"
    key          = "actions/state"
    region       = "<your s3 bucket's region"
    use_lockfile = true
    encrypt      = true
  }
}

# Configure the AWS Provider
provider "aws" {
  region = "us-east-1"
}

# Create a VPC
resource "aws_vpc" "example" {
  cidr_block = "10.0.0.0/16"

  tags = {
    "Name" = "tf-actions-vpc"
  }
}
