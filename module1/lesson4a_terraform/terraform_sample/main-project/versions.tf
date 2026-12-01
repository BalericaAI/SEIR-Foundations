# versions.tf
# Gate 05 — Terraform Project Structure and HCL
# Also referenced in Gates 02, 03, 08, 09, 10, 11, 12, 13, 15, 16

terraform {
  required_version = ">= 1.10.0, < 2.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
