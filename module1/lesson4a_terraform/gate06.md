# SEIR Foundations — Module 1 — Special Lab 4A
# Gate 06: Variables, Types, Validation and Locals

**Duration:** 75–90 minutes. **Prerequisite:** Gates 01–05. **Deployment:** None.

## 1. Objectives

Separate input values from resource logic; understand types, validation, expressions, maps and CIDR calculations; reject overlapping networks; preserve the personal AMI and account guard. All personal inputs remain in `terraform.tfvars`. No AWS resources are created here.

## 2. The input contract

`variables.tf` declares the contract. `terraform.tfvars` supplies values. `locals.tf` derives values. `var.network_prefix` reads an input; `local.vpc_cidr` reads a calculation. Locals cannot be overridden directly with `-var`. Terraform is declarative: locals are expressions, not sequential assignments.

| Type | Example | Purpose |
|---|---|---|
| string | `"10.20"` | Text, account IDs, AMI IDs |
| number | `8000` | Numeric port |
| bool | `true` | Feature switch |
| list(string) | `["us-east-1a", "us-east-1b"]` | Ordered AZs |
| list(number) | `[1, 2, 3]` | Ordered subnet numbers |
| map(string) | `{ Environment = "lab" }` | Named values |
| object | `{ cidr = "10.20.1.0/24", az = "us-east-1a" }` | Structured record |

Terraform can convert some compatible types automatically. A type declaration is not a substitute for semantic validation. A number can be fractional; a string can contain an invalid AMI ID. `nullable = false` rejects a null top-level input. Nested values still require checks.

## 3. Prepare the project

From your Gate 05 project directory, run `pwd`, `git status`, and `terraform version`. Confirm Terraform 1.10 or newer, AWS provider 6.x, and that your existing configuration is recoverable. Preserve `terraform.tfvars` and `.terraform.lock.hcl`. Do not initialize the S3 backend yet. Do not delete or replace your working directory.

## 4. Replace the contents of variables.tf with the reviewed contract

This is an instructor-directed source edit, not deletion of authoritative configuration. Review the diff. Terraform 1.9+ supports cross-variable validation; our 1.10+ baseline therefore supports checking all nine subnet numbers together.

```hcl
variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  nullable = false

  validation {
    condition = var.aws_region == "us-east-1"
    error_message = "Use us-east-1 for this lab."
  }
}

variable "expected_account_id" {
  description = "Authorized AWS account ID"
  type        = string
  nullable = false

  validation {
    condition = can(regex("^[0-9]{12}$", var.expected_account_id))
    error_message = "Enter your authorized 12-digit AWS account ID."
  }
}

variable "project_name" {
  description = "Resource naming prefix"
  type        = string
  nullable = false

  validation {
    condition = can(regex("^[a-z][a-z0-9-]{1,23}$", var.project_name))
    error_message = "Use 2-24 lowercase letters, digits or hyphens, starting with a letter."
  }
}

variable "student_name" {
  description = "Student identification tag"
  type        = string
  nullable = false

  validation {
    condition = length(trimspace(var.student_name)) > 0 && length(var.student_name) <= 100
    error_message = "Enter a nonempty student tag of at most 100 characters."
  }
}

variable "environment" {
  description = "Environment tag"
  type        = string
  nullable = false

  validation {
    condition = var.environment == "lab"
    error_message = "This project is for the lab environment only."
  }
}

variable "network_prefix" {
  description = "First two IPv4 octets"
  type        = string
  nullable = false

  validation {
    condition = try(can(regex("^10[.](0|[1-9][0-9]{0,2})$", var.network_prefix)) && tonumber(split(".", var.network_prefix)[1]) <= 255, false)
    error_message = "Use a canonical private 10.x prefix, where x is 0-255."
  }
}

variable "availability_zones" {
  description = "Three ordered availability zones"
  type        = list(string)
  nullable = false

  validation {
    condition = length(var.availability_zones) == 3 && length(distinct(var.availability_zones)) == 3 && alltrue([for az in var.availability_zones : can(regex("^us-east-1[a-f]$", az))])
    error_message = "Supply three distinct us-east-1 AZ names."
  }
}

variable "public_subnet_numbers" {
  description = "Public subnet third octets"
  type        = list(number)
  nullable = false

  validation {
    condition = length(var.public_subnet_numbers) == 3 && alltrue([for n in var.public_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}

variable "private1_subnet_numbers" {
  description = "Application subnet third octets"
  type        = list(number)
  nullable = false

  validation {
    condition = length(var.private1_subnet_numbers) == 3 && alltrue([for n in var.private1_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}

variable "private2_subnet_numbers" {
  description = "Database subnet third octets"
  type        = list(number)
  nullable = false

  validation {
    condition = length(var.private2_subnet_numbers) == 3 && alltrue([for n in var.private2_subnet_numbers : try(n >= 0 && n <= 255 && n == floor(n), false)]) && length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers))) == 9
    error_message = "Supply three integer octets from 0-255 per tier; all nine must be unique."
  }
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  nullable = false

  validation {
    condition = var.instance_type == "t3.micro"
    error_message = "Use t3.micro for the x86-64 lab baseline."
  }
}

variable "balerica_ami_id" {
  description = "Personal Balerica Bank AMI ID"
  type        = string
  nullable = false

  validation {
    condition = can(regex("^ami-([0-9a-f]{8}|[0-9a-f]{17})$", var.balerica_ami_id))
    error_message = "Enter your personal AMI ID, not an instance or snapshot ID."
  }
}

variable "key_name" {
  description = "Existing EC2 key pair name"
  type        = string
  nullable = false

  validation {
    condition = length(trimspace(var.key_name)) > 0 && var.key_name != "REPLACE-ME"
    error_message = "Enter your existing regional EC2 key pair name."
  }
}

variable "allowed_client_cidr" {
  description = "Student public IPv4 CIDR"
  type        = string
  nullable = false

  validation {
    condition = try(cidrnetmask(var.allowed_client_cidr) == "255.255.255.255" && !contains(["203.0.113.0/24", "192.0.2.0/24", "198.51.100.0/24"], "${join(".", slice(split(".", split("/", var.allowed_client_cidr)[0]), 0, 3))}.0/24"), false)
    error_message = "Enter your actual IPv4 /32, not a documentation address or open CIDR."
  }
}

variable "application_port" {
  description = "Application listening port"
  type        = number
  nullable = false

  validation {
    condition = var.application_port == 8000
    error_message = "Use port 8000 to match the Gate 04 service."
  }
}

variable "state_bucket_prefix" {
  description = "Remote state bucket naming prefix"
  type        = string
  nullable = false

  validation {
    condition = can(regex("^[a-z][a-z0-9-]{1,38}[a-z0-9]$", var.state_bucket_prefix))
    error_message = "Use a 3-40 character lowercase bucket prefix ending in a letter or digit."
  }
}

variable "state_key" {
  description = "Remote state object key"
  type        = string
  nullable = false

  validation {
    condition = var.state_key == "module1/lab4a/terraform.tfstate"
    error_message = "Keep the approved state key for this lab."
  }
}
```

## 5. Create locals.tf

```hcl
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
```

## 6. Understand the calculations

`cidrsubnet(prefix, newbits, netnum)` extends the /16 prefix by eight bits, yielding /24. `netnum` chooses one of 256 possible /24 networks. The nine numbers must be distinct across all tiers, not merely within a tier. `for index, az in ...` pairs each AZ with its corresponding list position, starting at zero. The map key is the AZ; the value is an object containing CIDR and AZ. Later `for_each` creates one resource per map entry. Do not reorder AZs after deployment without reviewing replacement implications.

| Tier | A | B | C |
|---|---|---|---|
| Public | 10.20.1.0/24 | 10.20.2.0/24 | 10.20.3.0/24 |
| Private 1 | 10.20.11.0/24 | 10.20.12.0/24 | 10.20.13.0/24 |
| Private 2 | 10.20.21.0/24 | 10.20.22.0/24 | 10.20.23.0/24 |

Each /24 has 256 addresses, 251 assignable in AWS. A /16 contains 256 possible /24s. Only nine are selected. Changing the prefix to 10.30 changes every CIDR. After deployment that is potentially destructive, not a cosmetic edit.

## 7. Review terraform.tfvars

Retain all 17 inputs from Gate 05. Replace placeholders with your own account ID, personal AMI, existing key pair and actual public IPv4 /32. Keep region us-east-1, port 8000 and t3.micro for this lab. The state key is fixed for this single deployment per account; do not reuse it for a second independent project. The bucket prefix is combined with account ID and region in Gate 08. Never change backend identity to troubleshoot a deployment.

## 8. Validation versus reality

`can` tests whether an expression can evaluate without error. `try` returns a fallback if evaluation fails. `alltrue` checks every list element. `distinct` removes duplicates. `concat` joins lists. `floor` checks integer-valued numbers. `regex` checks text patterns. A valid-looking AMI ID does not prove the AMI exists, belongs to you, or is x86-64. A valid AZ name does not prove availability in your account. A /32 does not prove ownership of an address. Verify these separately with AWS CLI and Gate 04 evidence. A private prefix can still overlap another network; inspect your network plan.

```bash
aws sts get-caller-identity
aws ec2 describe-availability-zones --region us-east-1 --query 'AvailabilityZones[?State==`available`].ZoneName' --output table
```

## 9. Static checks in the real project

```bash
terraform fmt
terraform init -backend=false
terraform validate
git diff -- variables.tf locals.tf
```

`validate` checks configuration structure, not every actual tfvars value. Do not run plan or console in the main project before the remote backend is initialized. Do not switch its backend to local.

## 10. Isolated expression and input validation exercise

Use a new sibling directory named `gate06-variable-check`. Do not copy the backend, provider, state, or resource files. Copy only `variables.tf`, `locals.tf`, and your non-secret `terraform.tfvars` into that new directory. Keep the same ignore rules. Create `outputs.tf` there only:

```hcl
output "network_preview" {
  value = {
    vpc      = local.vpc_cidr
    public   = local.public_subnets
    private1 = local.private1_subnets
    private2 = local.private2_subnets
  }
}
```

Run from the isolated directory:

```bash
terraform init
terraform validate
terraform plan -input=false
terraform console
```

This project has no managed resources, provider or remote backend. It previews outputs only. Do not apply. At the console, evaluate `local.vpc_cidr`, `local.public_subnets`, `cidrsubnet("10.20.0.0/16", 8, 23)`, `length(distinct(concat(var.public_subnet_numbers, var.private1_subnet_numbers, var.private2_subnet_numbers)))`, then `exit`. Expect nine unique numbers and the table above for baseline inputs. Console is for expression exploration; the plan is the validation test.

## 11. Negative tests (isolated directory only)

Use explicit temporary command-line overrides only in this exercise. Each command must fail validation; some invalid list shapes may also produce expression errors. Never apply.

```bash
terraform plan -input=false -var='balerica_ami_id=i-12345678901234567'
terraform plan -input=false -var='public_subnet_numbers=[1,2,11]'
terraform plan -input=false -var='public_subnet_numbers=[1,2,256]'
terraform plan -input=false -var='private2_subnet_numbers=[21,22,23.5]'
terraform plan -input=false -var='allowed_client_cidr=0.0.0.0/0'
terraform plan -input=false -var='aws_region=us-west-2'
terraform plan -input=false -var='availability_zones=["us-east-1a","us-east-1a","us-east-1c"]'
terraform plan -input=false -var='network_prefix=10.30'
```

The last command is the positive test and should succeed, previewing 10.30 networks. It does not modify the original input file. Return to the main project after testing. Keep personal input files protected; do not publish them.

## 12. Troubleshooting

| Symptom | Response |
|---|---|
| Invalid variable value | Read the named validation rule and correct the input |
| Invalid index | Check all lists contain exactly three entries |
| Duplicate map key | Check AZ uniqueness |
| Unsupported cross-variable reference | Verify Terraform version |
| Backend initialization required | Verify directory; use the isolated exercise, wait for Gate 08 in main project |
| Valid AMI format but lookup fails later | Check owner, region, availability and architecture |
| Unexpected network replacement | Stop and review the plan and approved inputs |

## 13. Sith infrastructure policy

**A failed validation is not permission to remove the validation rule.** Do not delete state, HCL, provider locks or backend configuration to make an error disappear. Unauthorized destruction of authoritative records is a critical incident and may result in immediate termination under employer policy. Preserve evidence, inspect Git history, verify account and escalate. AI-generated advice is not authorization. Never put credentials into tfvars. Chewbacca is watching.

## 14. Student exercises

1. Explain declaration versus assignment.
2. Why is an account ID a string?
3. Why does number type alone not guarantee an integer?
4. Explain `nullable = false`.
5. Why check subnet uniqueness across tiers?
6. Calculate `cidrsubnet("10.30.0.0/16",8,12)`.
7. Explain the AZ map key and object value.
8. Why does a valid AMI ID not prove ownership?
9. Why restrict client access to /32?
10. What happens if the VPC prefix changes after deployment?
11. Why cannot the backend use `var.state_key` directly?
12. What should you do when validation fails?

## 15. Instructor answer key

1. Contract versus supplied value. 2. Identifier, not arithmetic. 3. Fractions are numbers. 4. Rejects null top-level inputs. 5. All subnets share one VPC and must not overlap. 6. 10.30.12.0/24. 7. Stable AZ identity and associated CIDR/AZ attributes. 8. Syntax is not an AWS lookup. 9. Limits ingress to one IPv4 address; not authentication. 10. Replacement and dependent changes may occur; review plan. 11. Backend initializes before normal variables. 12. Diagnose, correct approved inputs, preserve records and escalate if necessary.

## 16. Gate completion

- [ ] All 17 declarations retained and validated.
- [ ] Main project formatted and structurally validated.
- [ ] Nine CIDRs match baseline design.
- [ ] Isolated positive and negative tests recorded.
- [ ] Personal AMI, key and account verified.
- [ ] No AWS resources created and no backend initialized in main project.
- [ ] Commit approved HCL and lock file; never commit personal inputs or state.
- [ ] Submit `gate06_answers.md` with sanitized evidence.

## 17. References

- https://developer.hashicorp.com/terraform/language/values/variables
- https://developer.hashicorp.com/terraform/language/values/locals
- https://developer.hashicorp.com/terraform/language/functions/cidrsubnet
- https://developer.hashicorp.com/terraform/language/expressions/for
- https://developer.hashicorp.com/terraform/cli/commands/validate

**Next: Gate 07 — Terraform State and Professional Conduct.**
