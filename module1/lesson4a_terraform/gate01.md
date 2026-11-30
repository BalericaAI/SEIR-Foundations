# SEIR Foundations — Module 1
## Special Lab 4A: Terraform Foundations
### Gate 01 — Declarative versus Imperative Programming

**Prerequisite:** Completion of Lab 4 — Cloud Network Automation Scripting.

**Estimated time:** 45–60 minutes. **AWS deployment:** None. **Cost:** No new AWS resources required.

## 1. Learning objectives

By the end of this gate, you must be able to explain imperative and declarative programming, identify HCL resource declarations, explain resource references and dependency graphs, distinguish configuration from state and actual infrastructure, and describe why Terraform does not automatically manage every resource in an AWS account.

## 2. Why are we learning Terraform?

In Lab 4 you created a VPC, nine subnets, an Internet Gateway and route tables using AWS CLI and Bash. You also implemented a teardown script. You were responsible for operation order, resource IDs, error handling and dependency management.

Terraform addresses many of these problems through a declarative infrastructure model. It is not a replacement for networking knowledge. You are still responsible for the architecture and consequences of changes.

## 3. Imperative programming: HOW

Imperative programming specifies operations to perform. Bash scripts typically describe a sequence of commands, variables, conditions and loops.

The following is an illustrative excerpt, not a command to execute during this gate:

```bash
VPC_ID=$(aws ec2 create-vpc \
  --region us-east-1 \
  --cidr-block 10.20.0.0/16 \
  --query Vpc.VpcId --output text)

aws ec2 wait vpc-available --region us-east-1 --vpc-ids "$VPC_ID"
aws ec2 modify-vpc-attribute --region us-east-1 \
  --vpc-id "$VPC_ID" --enable-dns-support '{"Value":true}'
aws ec2 modify-vpc-attribute --region us-east-1 \
  --vpc-id "$VPC_ID" --enable-dns-hostnames '{"Value":true}'
```

The engineer specifies how to create the VPC, capture its identifier, wait for availability and configure DNS. A robust script must also consider existing resources, failures, partial deployment and retries. Running this excerpt twice may create two VPCs.

## 4. Declarative programming: WHAT

Declarative programming expresses a desired result rather than prescribing every operation needed to achieve it. Terraform uses a declarative configuration language based on HCL (HashiCorp Configuration Language). Its provider plugins communicate with APIs to manage infrastructure.

```hcl
resource "aws_vpc" "balerica" {
  cidr_block           = "10.20.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "balerica-vpc"
  }
}
```

This declaration describes a VPC with a particular CIDR, DNS settings and tag. Terraform determines the necessary operations using configuration, state and provider observations. This is an example, not a complete deployable project.

| Element | Meaning |
|---|---|
| `resource` | Declares infrastructure managed by Terraform |
| `aws_vpc` | AWS provider resource type |
| `balerica` | Local Terraform resource name |
| `aws_vpc.balerica` | Resource address in this root module |
| `cidr_block` | Resource argument |
| `tags` | Map of tag keys and values |

The local name `balerica` is not the AWS VPC ID or its Name tag. Terraform records the association with the actual AWS ID in state.

## 5. Variables: one student configuration file

```hcl
# variables.tf — declaration
variable "network_prefix" {
  type = string
}
```

```hcl
# terraform.tfvars — student input
network_prefix = "10.20"
```

```hcl
# locals.tf — derived value
locals {
  vpc_cidr = "${var.network_prefix}.0.0/16"
}
```

The resource can now use `cidr_block = local.vpc_cidr`. The declaration defines the input, the tfvars file supplies it, and the local expression derives the CIDR. Changing the prefix to `10.30` changes the desired CIDR to `10.30.0.0/16`. It does not change AWS until an approved operation is applied; a CIDR change may require replacement.

In the complete lab, students edit only `terraform.tfvars`, including their own available Balerica Bank AMI ID, region, subnet numbering, instance type, key pair and permitted client IP. No hardcoded AWS resource IDs are required for resources created by this project.

## 6. Dependencies and resource references

```hcl
resource "aws_subnet" "public_a" {
  vpc_id                  = aws_vpc.balerica.id
  cidr_block              = "10.20.1.0/24"
  availability_zone       = "us-east-1a"
  map_public_ip_on_launch = true
}
```

The expression `aws_vpc.balerica.id` refers to the VPC ID. Terraform infers a dependency from this reference. It does not require the student to copy an ID or manually order the resource blocks in files.

```text
VPC
 ├── Internet Gateway
 ├── Subnets
 ├── Route tables
 └── Security group
      
Public subnet + security group + personal AMI --> EC2
```

This is a simplified dependency illustration. Route associations depend on both subnets and route tables. Internet routing also requires an Internet Gateway and a route. Independent resources may be created in parallel. Explicit dependencies are sometimes necessary when a dependency cannot be inferred from references.

## 7. The Balerica architecture remains unchanged

| Tier | AZ A | AZ B | AZ C |
|---|---|---|---|
| Public | 10.20.1.0/24 | 10.20.2.0/24 | 10.20.3.0/24 |
| Private 1 | 10.20.11.0/24 | 10.20.12.0/24 | 10.20.13.0/24 |
| Private 2 | 10.20.21.0/24 | 10.20.22.0/24 | 10.20.23.0/24 |

VPC: `10.20.0.0/16`; region: `us-east-1`. Public subnets use an Internet Gateway default route; private tiers initially have local routing only. The student's EC2 instance will use their personal AMI and Public A in the new VPC. No NAT, Aurora, ALB or ASG in this special lab.

Terraform will create a separate VPC, not adopt the default VPC or automatically import the previous Bash deployment. Existing resources may continue to incur costs. Verify and clean up earlier lab resources through their approved lifecycle before deploying the new lab.

## 8. Three distinct realities

| Component | Meaning |
|---|---|
| HCL configuration | Desired infrastructure |
| Terraform state | Mapping and metadata for managed resources |
| AWS infrastructure | Actual deployed resources |

Terraform uses all three to determine proposed changes. It is not a continuously running controller: configuration edits alone do not deploy anything.

Example: configuration declares a VPC, state maps its address to an AWS VPC ID, and AWS reports the VPC exists. If configuration and observed infrastructure agree, a normal plan should propose no changes. If someone changes a managed tag in the console, a later plan may propose restoring the configured value. This is infrastructure drift.

Repeated application is generally convergent when configuration, state and infrastructure remain consistent. It is not a guarantee against every external change, provider behavior or failure.

## 9. The state file: Sith warning number one

**THE STATE FILE IS NOT A CACHE. DO NOT DELETE IT.**

Deleting state does not delete the actual AWS resources. Terraform can lose the mapping to existing infrastructure and may attempt duplicate creation or encounter conflicts. Recovery can require authorized restoration or import.

Our lab will use a separate S3 remote backend with versioning, encryption, public access blocking and native state locking (Terraform 1.10 or later). The state bucket is outside the application teardown lifecycle. These protections reduce risk; they do not authorize deletion or guarantee recovery.

Unauthorized deletion or manipulation of enterprise state is a critical incident and can result in immediate termination under employer policy. An AI suggestion, a failed deployment or frustration is not authorization.

## 10. HCL: Sith warning number two

**INFRASTRUCTURE CONFIGURATION IS COMPANY SOURCE CODE.**

Removing a resource declaration while its resource remains tracked in state can cause Terraform to propose destruction. Missing references may instead cause errors. Deleting files is not troubleshooting.

Preserve authoritative configuration in approved Git repositories. Protect uncommitted changes and environment inputs. Commit the provider dependency lock file `.terraform.lock.hcl`; do not commit state, saved plans or secrets. A disposable local clone can be removed only when its required contents are safely recoverable and organizational policy permits it.

If state or configuration is unexpectedly missing: stop, verify account/backend/workspace, inspect Git and state safely, notify the infrastructure owner, and obtain an approved recovery plan. Never bypass a lock or blindly apply a plan.

## 11. Basic Terraform command preview

Do not execute these in Gate 01. Later gates provide installation, backend bootstrap and the complete configuration.

| Command | Purpose |
|---|---|
| `terraform version` | Check installed version |
| `terraform init -backend-config=backend.hcl` | Initialize the prepared remote backend and providers |
| `terraform fmt` | Format configuration |
| `terraform validate` | Check structural validity, not live operational correctness |
| `terraform plan` | Preview proposed changes |
| `terraform plan -out=balerica.tfplan` | Save a plan for review |
| `terraform show balerica.tfplan` | Inspect the saved plan |
| `terraform apply balerica.tfplan` | Execute the saved plan without another approval prompt |
| `terraform output` | Display root-module outputs |
| `terraform state list` | Inspect tracked resource addresses |
| `terraform plan -destroy` | Preview destruction |
| `terraform destroy` | Request destruction of managed resources |

Plan symbols: `+` create, `~` update, `-` destroy, `-/+` destroy then recreate, `+/-` create replacement before destruction. Review every proposed replacement and deletion. Saved plans and state can contain sensitive data.

## 12. Student exercises (no AWS deployment)

1. Explain the difference between imperative and declarative programming in your own words.
2. Identify four operations the Bash example explicitly performs.
3. Identify the resource type, local name and address in the HCL example.
4. Explain how the subnet obtains its VPC ID without copying it from the console.
5. Calculate all nine subnet CIDRs if the network prefix changes to `10.30`.
6. Explain why a second execution of the Bash excerpt differs from a second Terraform plan after a successful apply.
7. Explain why the student's AMI does not determine which VPC the new instance belongs to.
8. A colleague deletes state while AWS resources remain. Explain the risk and the first three actions you should take.
9. A colleague removes an EC2 resource block. A plan now proposes one destruction. Explain why you must stop.
10. Your task is to change a Name tag. The plan shows 17 resources to destroy. What do you do?

## 13. Instructor answer key

1. Imperative describes operations; declarative describes the desired result.
2. Create, capture ID, wait, configure DNS (two attribute operations).
3. Type `aws_vpc`, local name `balerica`, address `aws_vpc.balerica`.
4. The resource reference supplies the ID and establishes a dependency.
5. Public: 10.30.1/2/3.0/24; Private 1: 10.30.11/12/13.0/24; Private 2: 10.30.21/22/23.0/24 (each number represents a separate third octet).
6. The Bash excerpt unconditionally creates; Terraform normally reconciles resources already tracked in state.
7. AMI supplies image contents; subnet selection determines VPC membership.
8. Resources may become untracked. Stop changes, verify identity/backend, escalate to the owner for approved recovery.
9. The absent declaration may signal that the tracked instance is no longer desired; investigate and restore approved configuration before applying.
10. Do not apply. Inspect configuration, state, identity and plan; escalate unexpected destruction.

## 14. Gate completion criteria

- [ ] Explain both programming models without reading a definition.
- [ ] Explain HCL resource addresses and references.
- [ ] Correctly calculate all nine subnet CIDRs.
- [ ] Distinguish configuration, state and actual AWS resources.
- [ ] Explain state deletion and configuration deletion consequences.
- [ ] Explain the purpose of remote state and locking.
- [ ] Identify plan creation, update, replacement and destruction symbols.
- [ ] Submit answers as `gate01_answers.md` in the student repository; do not include credentials, state or plans.

## 15. Recommended reading

- [Terraform language](https://developer.hashicorp.com/terraform/language)
- [Terraform state](https://developer.hashicorp.com/terraform/language/state)
- [Terraform S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform CLI](https://developer.hashicorp.com/terraform/cli)

## Gate 01 exit statement

I understand that Terraform configuration describes desired infrastructure, state tracks managed resources, and AWS hosts actual infrastructure. I will not delete or manipulate authoritative state or configuration without authorization. I will review plans before applying changes.

**Chewbacca is watching. Ignorance is not a change management procedure.**

Next: Gate 02 — Terraform architecture and providers.
