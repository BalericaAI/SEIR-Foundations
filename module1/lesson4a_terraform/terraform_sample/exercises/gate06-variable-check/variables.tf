# variables.tf
# Gate 06 — Variables, Types, Validation and Locals (exercise copy)
# This file mirrors main-project/variables.tf for the isolated validation exercise.
# If you update variables.tf in main-project, update this copy to match.
#
# All student-specific values live exclusively in terraform.tfvars.
# Never hardcode account IDs, AMI IDs, key pair names or IP addresses here.

variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  nullable    = false

  validation {
    condition     = var.aws_region == "us-east-1"
    error_message = "Use us-east-1 for this lab."
  }
}

variable "expected_account_id" {
  description = "Authorized AWS account ID"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]{12}$", var.expected_account_id))
    error_message = "Enter your authorized 12-digit AWS account ID."
  }
}

variable "project_name" {
  description = "Resource naming prefix"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,23}$", var.project_name))
    error_message = "Use 2-24 lowercase letters, digits or hyphens, starting with a letter."
  }
}

variable "student_name" {
  description = "Student identification tag"
  type        = string
  nullable    = false

  validation {
    condition     = length(trimspace(var.student_name)) > 0 && length(var.student_name) <= 100
    error_message = "Enter a nonempty student tag of at most 100 characters."
  }
}

variable "environment" {
  description = "Environment tag"
  type        = string
  nullable    = false

  validation {
    condition     = var.environment == "lab"
    error_message = "This project is for the lab environment only."
  }
}

variable "network_prefix" {
  description = "First two IPv4 octets (e.g. 10.20)"
  type        = string
  nullable    = false

  validation {
    condition     = try(can(regex("^10[.](0|[1-9][0-9]{0,2})$", var.network_prefix)) && tonumber(split(".", var.network_prefix)[1]) <= 255, false)
    error_message = "Use a canonical private 10.x prefix, where x is 0-255."
  }
}

variable "availability_zones" {
  description = "Three ordered availability zones"
  type        = list(string)
  nullable    = false

  validation {
    condition     = length(var.availability_zones) == 3 && length(distinct(var.availability_zones)) == 3 && alltrue([for az in var.availability_zones : can(regex("^us-east-1[a-f]$", az))])
    error_message = "Supply three distinct us-east-1 AZ names."
  }
}

variable "public_subnet_numbers" {
  description = "Public subnet third octets (must be unique across all nine subnets)"
  type        = list(number)
  nullable    = false

  validation {
    condition     = length(var.public_subnet_numbers) == 3 && alltrue([for n in var.public_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}

variable "private1_subnet_numbers" {
  description = "Application subnet third octets (must be unique across all nine subnets)"
  type        = list(number)
  nullable    = false

  validation {
    condition     = length(var.private1_subnet_numbers) == 3 && alltrue([for n in var.private1_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}

variable "private2_subnet_numbers" {
  description = "Database subnet third octets (must be unique across all nine subnets)"
  type        = list(number)
  nullable    = false

  validation {
    condition     = length(var.private2_subnet_numbers) == 3 && alltrue([for n in var.private2_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  nullable    = false

  validation {
    condition     = var.instance_type == "t3.micro"
    error_message = "Use t3.micro for the x86-64 lab baseline."
  }
}

variable "balerica_ami_id" {
  description = "Personal Balerica Bank AMI ID (created in Gate 04)"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^ami-([0-9a-f]{8}|[0-9a-f]{17})$", var.balerica_ami_id))
    error_message = "Enter your personal AMI ID, not an instance or snapshot ID."
  }
}

variable "key_name" {
  description = "Existing EC2 key pair name in us-east-1"
  type        = string
  nullable    = false

  validation {
    condition     = length(trimspace(var.key_name)) > 0 && var.key_name != "REPLACE-ME"
    error_message = "Enter your existing regional EC2 key pair name."
  }
}

variable "allowed_client_cidr" {
  description = "Student public IPv4 /32 CIDR (must be your actual IP, not a documentation address)"
  type        = string
  nullable    = false

  validation {
    condition     = try(cidrnetmask(var.allowed_client_cidr) == "255.255.255.255" && !contains(["203.0.113.0/24", "192.0.2.0/24", "198.51.100.0/24"], "${join(".", slice(split(".", split("/", var.allowed_client_cidr)[0]), 0, 3))}.0/24"), false)
    error_message = "Enter your actual IPv4 /32, not a documentation address or open CIDR."
  }
}

variable "application_port" {
  description = "Application listening port (must match Gate 04 service configuration)"
  type        = number
  nullable    = false

  validation {
    condition     = var.application_port == 8000
    error_message = "Use port 8000 to match the Gate 04 service."
  }
}

variable "state_bucket_prefix" {
  description = "Remote state S3 bucket naming prefix (combined with account and region)"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,38}[a-z0-9]$", var.state_bucket_prefix))
    error_message = "Use a 3-40 character lowercase bucket prefix ending in a letter or digit."
  }
}

variable "state_key" {
  description = "Remote state object key path"
  type        = string
  nullable    = false

  validation {
    condition     = var.state_key == "module1/lab4a/terraform.tfstate"
    error_message = "Keep the approved state key for this lab."
  }
}
