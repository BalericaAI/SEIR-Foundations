# versions.tf
# Gate 03 — Terraform Installation and AWS Authentication
#
# Isolated smoke-test project. Used ONLY to verify that Terraform is installed,
# the AWS provider can be downloaded, and your credentials reach the correct account.
#
# Do NOT use this directory for the main Balerica project.
# Keep it separate from the lesson4_terraform project directory.

terraform {
  required_version = ">= 1.10.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
