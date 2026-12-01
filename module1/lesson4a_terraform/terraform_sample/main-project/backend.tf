# backend.tf
# Gate 05 — Terraform Project Structure and HCL
# Gate 08 — S3 Remote Backend Bootstrap
#
# Partial S3 backend configuration. The bucket, key, region and locking
# settings are supplied at init time via the generated backend.hcl file
# (created by bootstrap_state.sh in Gate 08).
#
# Do NOT run terraform init -backend-config=backend.hcl until bootstrap_state.sh
# has been executed and the S3 bucket is confirmed configured.
# For structural validation only (Gates 05–07), use: terraform init -backend=false

terraform {
  backend "s3" {}
}
