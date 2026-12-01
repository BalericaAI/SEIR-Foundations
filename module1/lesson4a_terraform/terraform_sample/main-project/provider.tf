# provider.tf
# Gate 05 — Terraform Project Structure and HCL
# Also referenced in Gates 02, 08, 09, 10, 11, 12

provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.expected_account_id]

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}
