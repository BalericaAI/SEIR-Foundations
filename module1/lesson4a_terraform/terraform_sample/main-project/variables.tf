# variables.tf
# Gate 05 — initial declarations
# Gate 06 — final version with full validation rules (requires Terraform >= 1.10)
#
# All student-specific values live exclusively in terraform.tfvars.
# Never hardcode account IDs, AMI IDs, key pair names or IP addresses here.

# ─────────────────────────────────────────────────────────────────────────────
# 🔒 LOCKED — no action needed
# aws_region is set to us-east-1 for this lab. Every student uses the same
# region so your resources are consistent with the lab guide. You do NOT need
# to change this; just make sure your terraform.tfvars says us-east-1.
# ─────────────────────────────────────────────────────────────────────────────
variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  nullable    = false

  validation {
    condition     = var.aws_region == "us-east-1"
    error_message = "Use us-east-1 for this lab."
  }
}

# 👋 Hey Student! This is your AWS Account ID.
# Every AWS account has a unique 12-digit number that identifies it — think of
# it like a username for your whole account.
#
# How to find it:
#   1. Log in to the AWS Console at https://console.aws.amazon.com
#   2. Click your name or the account icon in the top-right corner.
#   3. You'll see "Account ID" right there — it's 12 digits, like 123456789012.
#      (It may show as 1234-5678-9012 with dashes; ignore the dashes.)
#
# Why does Terraform need it? This lab uses it as a safety check to make sure
# you're deploying into the right account and not accidentally touching
# someone else's.
variable "expected_account_id" {
  description = "Authorized AWS account ID"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[0-9]{12}$", var.expected_account_id))
    error_message = "Enter your authorized 12-digit AWS account ID."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# expected_account_id = "123456789012"   # <-- replace with YOUR 12-digit ID

# 👋 Hey Student! This is your project name — a short label that gets stamped
# on every resource Terraform creates (VPC, subnets, EC2 instance, etc.).
# It's like a name tag so you can find your stuff in the AWS Console.
#
# Rules to follow:
#   - Lowercase letters, numbers, and hyphens only (no spaces, no capitals).
#   - Must start with a letter.
#   - 2 to 24 characters total.
#
# Example good values: "balerica", "my-lab", "jsmith-lab"
# Example bad values:  "My Lab" (spaces + capital), "1lab" (starts with digit)
variable "project_name" {
  description = "Resource naming prefix"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,23}$", var.project_name))
    error_message = "Use 2-24 lowercase letters, digits or hyphens, starting with a letter."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# project_name = "balerica"   # <-- or your own short lowercase label

# 👋 Hey Student! This is just your name (or any short identifier you want).
# It gets attached to your AWS resources as a tag so instructors can tell whose
# work is whose.
#
# Any non-empty string up to 100 characters is fine. Use your first name, your
# GitHub handle, whatever feels natural.
variable "student_name" {
  description = "Student identification tag"
  type        = string
  nullable    = false

  validation {
    condition     = length(trimspace(var.student_name)) > 0 && length(var.student_name) <= 100
    error_message = "Enter a nonempty student tag of at most 100 characters."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# student_name = "Chewbacca"   # <-- replace with your name or identifier

# ─────────────────────────────────────────────────────────────────────────────
# 🔒 LOCKED — no action needed
# environment is always "lab" for this course. It's used to tag resources so
# nobody accidentally treats your lab work as production. Leave it as "lab" in
# your terraform.tfvars.
# ─────────────────────────────────────────────────────────────────────────────
variable "environment" {
  description = "Environment tag"
  type        = string
  nullable    = false

  validation {
    condition     = var.environment == "lab"
    error_message = "This project is for the lab environment only."
  }
}

# 👋 Hey Student! This sets the IP address range (CIDR block) for your whole
# virtual network (VPC). You only need the first two numbers — Terraform builds
# the rest from your subnet octets below.
#
# The example value "10.20" means your VPC will use the range 10.20.0.0/16.
# That's a completely private address range — it only exists inside AWS and
# never conflicts with the public internet.
#
# The default "10.20" works great and you can keep it as-is. Only change it if
# an instructor tells you to (e.g. to avoid a collision with another student's
# network in a shared environment).
variable "network_prefix" {
  description = "First two IPv4 octets (e.g. 10.20)"
  type        = string
  nullable    = false

  validation {
    condition     = try(can(regex("^10[.](0|[1-9][0-9]{0,2})$", var.network_prefix)) && tonumber(split(".", var.network_prefix)[1]) <= 255, false)
    error_message = "Use a canonical private 10.x prefix, where x is 0-255."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# network_prefix = "10.20"   # <-- the default is fine; change only if instructed

# ─────────────────────────────────────────────────────────────────────────────
# 📋 STRUCTURAL — the defaults shown here are correct for us-east-1.
# Availability Zones (AZs) are physically separate data centres inside a
# region. Using three of them means if one goes down, your app keeps running.
#
# us-east-1 has six AZs (a through f). The lab uses a, b, and c. The order
# matters: index 0 here matches index 0 in the subnet number lists below, so
# keep them in alphabetical order.
#
# You can keep the values below as-is.
# ─────────────────────────────────────────────────────────────────────────────
variable "availability_zones" {
  description = "Three ordered availability zones"
  type        = list(string)
  nullable    = false

  validation {
    condition     = length(var.availability_zones) == 3 && length(distinct(var.availability_zones)) == 3 && alltrue([for az in var.availability_zones : can(regex("^us-east-1[a-f]$", az))])
    error_message = "Supply three distinct us-east-1 AZ names."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# availability_zones = ["us-east-1a", "us-east-1b", "us-east-1c"]

# ─────────────────────────────────────────────────────────────────────────────
# 📋 STRUCTURAL — the defaults shown here are correct for this lab.
# These three variables define the third octet of each subnet's CIDR block.
# Combined with network_prefix they build nine /24 subnets across three tiers:
#
#   Public  (internet-facing load balancers): 10.20.1.0/24, 10.20.2.0/24, 10.20.3.0/24
#   Private1 (application servers):          10.20.11.0/24, 10.20.12.0/24, 10.20.13.0/24
#   Private2 (databases):                    10.20.21.0/24, 10.20.22.0/24, 10.20.23.0/24
#
# Every octet across all nine subnets must be unique (Terraform enforces this).
# The values below work and you can keep them as-is.
# ─────────────────────────────────────────────────────────────────────────────
variable "public_subnet_numbers" {
  description = "Public subnet third octets (must be unique across all nine subnets)"
  type        = list(number)
  nullable    = false

  validation {
    condition     = length(var.public_subnet_numbers) == 3 && alltrue([for n in var.public_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# public_subnet_numbers = [1, 2, 3]

variable "private1_subnet_numbers" {
  description = "Application subnet third octets (must be unique across all nine subnets)"
  type        = list(number)
  nullable    = false

  validation {
    condition     = length(var.private1_subnet_numbers) == 3 && alltrue([for n in var.private1_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# private1_subnet_numbers = [11, 12, 13]

variable "private2_subnet_numbers" {
  description = "Database subnet third octets (must be unique across all nine subnets)"
  type        = list(number)
  nullable    = false

  validation {
    condition     = length(var.private2_subnet_numbers) == 3 && alltrue([for n in var.private2_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# private2_subnet_numbers = [21, 22, 23]

# ─────────────────────────────────────────────────────────────────────────────
# 🔒 LOCKED — no action needed
# instance_type controls the size of the EC2 virtual machine Terraform creates.
# t3.micro is a small, free-tier-eligible instance — perfect for a lab and
# cheap enough that it won't hurt if you forget to destroy it. The lab requires
# this exact type, so leave it as "t3.micro" in your terraform.tfvars.
# ─────────────────────────────────────────────────────────────────────────────
variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  nullable    = false

  validation {
    condition     = var.instance_type == "t3.micro"
    error_message = "Use t3.micro for the x86-64 lab baseline."
  }
}

# 👋 Hey Student! This is the ID of the custom Amazon Machine Image (AMI) you
# built in Gate 04. An AMI is a saved snapshot of a configured server — think
# of it as your pre-baked server image that Terraform will use to launch your
# EC2 instance.
#
# How to find YOUR AMI ID:
#   1. In the AWS Console, go to EC2 → Images → AMIs (left sidebar).
#   2. Make sure the region selector in the top-right shows us-east-1.
#   3. Set the filter to "Owned by me" — your AMI should appear there.
#   4. Copy the AMI ID — it starts with "ami-" followed by 8 or 17 hex
#      characters, e.g. ami-0a1b2c3d4e5f67890.
#
# This value is unique to you. Nobody else's AMI ID will work here.
variable "balerica_ami_id" {
  description = "Personal Balerica Bank AMI ID (created in Gate 04)"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^ami-([0-9a-f]{8}|[0-9a-f]{17})$", var.balerica_ami_id))
    error_message = "Enter your personal AMI ID, not an instance or snapshot ID."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# balerica_ami_id = "ami-0a1b2c3d4e5f67890"   # <-- replace with YOUR AMI ID from Gate 04

# 👋 Hey Student! This is the name of the EC2 Key Pair you use to SSH into
# your server. A key pair is like a password — except it's a file on your
# laptop. Terraform needs the name so it can tell AWS which key to install on
# the new instance.
#
# How to find your key pair name:
#   1. In the AWS Console, go to EC2 → Network & Security → Key Pairs
#      (left sidebar).
#   2. Make sure the region is us-east-1.
#   3. You should see your key pair listed — copy the exact Name value.
#      (It might be something like "my-lab-key" or "balerica-key".)
#
# If you don't have a key pair yet, the Gate 04 guide walks you through
# creating one. You need the .pem file on your laptop before continuing.
variable "key_name" {
  description = "Existing EC2 key pair name in us-east-1"
  type        = string
  nullable    = false

  validation {
    condition     = length(trimspace(var.key_name)) > 0 && var.key_name != "REPLACE-ME"
    error_message = "Enter your existing regional EC2 key pair name."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# key_name = "balerica-key"   # <-- replace with YOUR key pair name (not the .pem filename)

# 👋 Hey Student! This is your computer's public IP address in CIDR notation.
# It tells the AWS firewall (Security Group) that ONLY your machine can connect
# to the EC2 instance — nobody else on the internet can reach it.
#
# How to find your public IP:
#   Run this command in your terminal:
#     curl -s https://checkip.amazonaws.com
#   It will print something like: 198.51.100.42
#   Add /32 at the end to make it a CIDR block: 198.51.100.42/32
#
# Important:
#   - Use your REAL IP. If you use 0.0.0.0/0 (which means "everyone"), the
#     validation will reject it — and for good reason, that's a security hole.
#   - If you're on a VPN or your IP changes, you'll need to update this value
#     and re-run `terraform apply`.
variable "allowed_client_cidr" {
  description = "Student public IPv4 /32 CIDR (must be your actual IP, not a documentation address)"
  type        = string
  nullable    = false

  validation {
    condition     = try(cidrnetmask(var.allowed_client_cidr) == "255.255.255.255" && !contains(["203.0.113.0/24", "192.0.2.0/24", "198.51.100.0/24"], "${join(".", slice(split(".", split("/", var.allowed_client_cidr)[0]), 0, 3))}.0/24"), false)
    error_message = "Enter your actual IPv4 /32, not a documentation address or open CIDR."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# allowed_client_cidr = "198.51.100.42/32"   # <-- replace with YOUR actual IP + /32

# ─────────────────────────────────────────────────────────────────────────────
# 🔒 LOCKED — no action needed
# application_port is the TCP port your Balerica Bank API listens on. It must
# match the service you configured in Gate 04 (port 8000). Terraform uses it to
# open exactly that port in the firewall — nothing more, nothing less. Leave it
# as 8000 in your terraform.tfvars.
# ─────────────────────────────────────────────────────────────────────────────
variable "application_port" {
  description = "Application listening port (must match Gate 04 service configuration)"
  type        = number
  nullable    = false

  validation {
    condition     = var.application_port == 8000
    error_message = "Use port 8000 to match the Gate 04 service."
  }
}

# 👋 Hey Student! This is the prefix for the S3 bucket that stores your
# Terraform state file. Terraform uses a "state file" to remember what it
# already built — it's how Terraform knows what to update or destroy later.
#
# The full bucket name will be: PREFIX-ACCOUNTID-REGION
# For example: seir-balerica-tfstate-123456789012-us-east-1
#
# Rules for the prefix:
#   - Lowercase letters, numbers, and hyphens only.
#   - 3 to 40 characters, must start with a letter and end with a letter or digit.
#   - Keep it short and descriptive. Something like "seir-yourname-tfstate" works.
#
# Note: If two students accidentally use the same prefix AND the same account,
# they'll share a state bucket — that would be bad. Make yours unique by
# including your name or initials.
variable "state_bucket_prefix" {
  description = "Remote state S3 bucket naming prefix (combined with account and region)"
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,38}[a-z0-9]$", var.state_bucket_prefix))
    error_message = "Use a 3-40 character lowercase bucket prefix ending in a letter or digit."
  }
}
# ✅ Your finished terraform.tfvars should look like this:
# state_bucket_prefix = "seir-balerica-tfstate"   # <-- swap "balerica" for your name/initials

# ─────────────────────────────────────────────────────────────────────────────
# 🔒 LOCKED — no action needed
# state_key is the path inside the S3 bucket where Terraform writes its state
# file. Think of it like a folder path: module1/lab4a/terraform.tfstate
# Everyone in this lab uses the same path so the grading scripts know where to
# look. Leave it exactly as shown in your terraform.tfvars.
# ─────────────────────────────────────────────────────────────────────────────
variable "state_key" {
  description = "Remote state object key path"
  type        = string
  nullable    = false

  validation {
    condition     = var.state_key == "module1/lab4a/terraform.tfstate"
    error_message = "Keep the approved state key for this lab."
  }
}
