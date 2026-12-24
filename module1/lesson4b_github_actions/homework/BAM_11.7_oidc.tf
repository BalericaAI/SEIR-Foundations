# BAM_11.7_oidc.tf: lets ONE GitHub repo, on ONE branch, borrow an AWS role.
#
# Run this from your laptop, in its own folder, with its own local state. It is the
# one-time setup that the pipeline depends on, so the pipeline can't create it.
#
# How it fits: GitHub signs a short-lived token for each job. AWS checks the token
# against the provider and the trust policy below, then hands back credentials that
# expire on their own. No access key is stored anywhere.
#
# COST: IAM is free.

terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

variable "aws_region" {
  description = "Region the pipeline is allowed to build in."
  type        = string
  default     = "us-east-1"
}

variable "github_subject" {
  description = "The exact token subject to trust: repo:OWNER@OWNER_ID/REPO@REPO_ID:ref:refs/heads/main"
  type        = string

  # SECURITY: a wildcard here would let other repos or branches use this role.
  validation {
    condition     = startswith(var.github_subject, "repo:") && !strcontains(var.github_subject, "*")
    error_message = "Use the full subject from the gh command, starting with repo: and with no * in it."
  }
}

variable "state_bucket" {
  description = "Your Week 9 S3 state bucket."
  type        = string
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Owner   = "Chewbacca"
      Project = "seir-bam-11-7"
    }
  }
}

# Tells AWS that GitHub's token issuer exists. One per AWS account.
resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

# WHO may use the role: only tokens from GitHub whose subject matches exactly.
data "aws_iam_policy_document" "trust" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    # SECURITY: without this condition, any repo on GitHub could try the role.
    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values   = [var.github_subject]
    }
  }
}

# WHAT the role may do: manage VPCs in one region, and read/write this week's state.
data "aws_iam_policy_document" "permissions" {
  statement {
    sid = "ManageVpcs"
    actions = [
      "ec2:CreateVpc",
      "ec2:DeleteVpc",
      "ec2:ModifyVpcAttribute",
      "ec2:CreateTags",
      "ec2:DeleteTags",
      "ec2:Describe*", # SECURITY: read-only. Terraform reads many things to refresh a VPC.
    ]
    resources = ["*"]

    condition {
      test     = "StringEquals"
      variable = "aws:RequestedRegion"
      values   = [var.aws_region]
    }
  }

  statement {
    sid       = "FindState"
    actions   = ["s3:ListBucket"]
    resources = ["arn:aws:s3:::${var.state_bucket}"]
  }

  statement {
    sid       = "UseState"
    actions   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"] # Delete is for the lock file
    resources = ["arn:aws:s3:::${var.state_bucket}/wk11/*"]
  }
}

resource "aws_iam_role" "github_actions" {
  name                 = "wk11-github-actions-oidc"
  description          = "Assumed by one GitHub repo through OIDC. No access keys."
  assume_role_policy   = data.aws_iam_policy_document.trust.json
  max_session_duration = 3600 # SECURITY: one hour is plenty for a VPC
}

resource "aws_iam_role_policy" "github_actions" {
  name   = "vpc-and-state"
  role   = aws_iam_role.github_actions.id
  policy = data.aws_iam_policy_document.permissions.json
}

output "role_arn" {
  description = "Save this as the AWS_ROLE_ARN secret in your GitHub repo."
  value       = aws_iam_role.github_actions.arn
}
