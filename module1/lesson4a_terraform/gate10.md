# SEIR Foundations — Module 1 | Special Lab 4A
# Gate 10 — VPC and Dynamic Subnet Creation

**Duration:** 75–90 minutes | **Prerequisite:** Gates 01–09 | **Scope:** One new nondefault VPC and nine subnets.

## 1. Learning objectives

- Translate the Lab 4 Bash network into declarative HCL.
- Use maps, `for_each`, `each.key`, `each.value`, references and outputs.
- Review a saved plan before applying it to the protected S3 backend.
- Verify AWS resources independently and demonstrate convergence.

No IGW, custom route tables, NAT, EC2, Aurora or security group rules are deliberately provisioned in this gate. AWS creates a main route table, default security group and default network ACL with the VPC. Those are not extra Terraform-managed resource instances.

## 2. Target network

Default example; actual values originate in your own `terraform.tfvars`.

| Tier | us-east-1a | us-east-1b | us-east-1c |
|---|---|---|---|
| Public | 10.20.1.0/24 | 10.20.2.0/24 | 10.20.3.0/24 |
| Private 1 | 10.20.11.0/24 | 10.20.12.0/24 | 10.20.13.0/24 |
| Private 2 | 10.20.21.0/24 | 10.20.22.0/24 | 10.20.23.0/24 |

VPC: `10.20.0.0/16`. Each /24 has 256 addresses, of which AWS reserves five, leaving 251 assignable. Nine subnets give 2,259 assignable addresses. AZ letters are account-specific mappings, not universal physical zone identifiers.

```mermaid
flowchart TD
 V[Custom Balerica VPC /16] --> A[AZ A]
 V --> B[AZ B]
 V --> C[AZ C]
 A --> PA[Public A .1/24]
 A --> P1A[Private 1 A .11/24]
 A --> P2A[Private 2 A .21/24]
 B --> PB[Public B .2/24]
 B --> P1B[Private 1 B .12/24]
 B --> P2B[Private 2 B .22/24]
 C --> PC[Public C .3/24]
 C --> P1C[Private 1 C .13/24]
 C --> P2C[Private 2 C .23/24]
```

Public is an intended tier designation, not yet a routing property. Even with automatic public IPv4 assignment enabled, no subnet has Internet connectivity through an IGW until Gate 11. The main route table provides local VPC routing; private tiers are not automatically isolated from each other.

## 3. Preflight: verify identity and backend

Use the application root `module1/lesson4a_terraform`, not the Gate 09 demonstration directory. Use the approved deployment identity, not the bootstrap administrator. The following commands assume Bash, AWS CLI, Terraform and the Gate 08 Python HCL parser environment. Activate that environment first if necessary.

```bash
pwd
terraform version
aws sts get-caller-identity
terraform workspace show
```

Compare the account to `expected_account_id` and confirm the workspace is `default`. Inspect `backend.hcl` locally: the bucket must be yours, region `us-east-1`, key `module1/lab4a/terraform.tfstate`, encryption and locking enabled, expected account guard correct. Never use the demo key. Verify the initialized backend matches that file; if uncertain, stop and ask the instructor. Do not blindly reconfigure or migrate the backend. Ensure no unintended `TF_VAR_*`, `TF_CLI_ARGS*`, `TF_WORKSPACE`, AWS profile or credential overrides, additional auto-loaded tfvars, or alternative variable files. Do not print secret environment values.

```bash
terraform state list
aws ec2 describe-availability-zones --region us-east-1 \
  --filters Name=state,Values=available \
  --query 'AvailabilityZones[].[ZoneName,ZoneId]' --output table
```

A new backend may report no state rather than a list. Confirm with the instructor that the app key has never held state (including historical versions/delete markers); this is not permission to treat arbitrary missing state as normal. Any unexpected existing resources, access errors or missing previously used state are stop conditions. Gate 09 demo state must remain separate. Confirm all configured AZs are available. Verify approved EC2 VPC/subnet create, describe, tagging and attribute permissions in addition to backend permissions. No new broad IAM grants.

The Bash-created Lab 4 VPC is a separate network. Do not import, delete or reuse it here. Identical CIDRs can exist in independent VPCs, but overlapping networks complicate later interconnection. Identify resources by VPC ID, not Name alone. Coordinate subnet prefixes if future peering is planned.

## 4. Understand the input contract

Keep the 17 variables and validation rules from Gate 06. Review these example values in your existing tfvars; do not replace the entire file or overwrite personal values.

```hcl
network_prefix          = "10.20"
availability_zones      = ["us-east-1a", "us-east-1b", "us-east-1c"]
public_subnet_numbers    = [1, 2, 3]
private1_subnet_numbers  = [11, 12, 13]
private2_subnet_numbers  = [21, 22, 23]
```

The lists are positional: index 0 in each subnet list corresponds to index 0 in `availability_zones`. Never reorder AZs independently of their subnet numbers after deployment: the resulting CIDR changes may replace subnets. Validation prevents duplicate numbers, but it does not guarantee a proposed change is operationally safe. The personal AMI remains configured from Gate 04 but is not consumed until Gate 12.

## 5. Review Gate 06 locals

Do not create a second locals block with duplicate names. Existing `locals.tf` builds `local.vpc_cidr`, `local.public_subnets`, `local.private1_subnets`, `local.private2_subnets` and `local.common_tags`. Example generated public entry:

```hcl
"us-east-1a" = {
  cidr = "10.20.1.0/24"
  az   = "us-east-1a"
}
```

`cidrsubnet(local.vpc_cidr, 8, 1)` adds eight network bits to a /16 and selects subnet number one. The map key is the AZ; the value is an object containing CIDR and AZ. A `for` expression constructs the map; `for_each` uses the map to declare resource instances. Neither is a Bash imperative loop.

## 6. Create vpc.tf

```hcl
resource "aws_vpc" "balerica" {
  cidr_block           = local.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  instance_tenancy     = "default"

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-vpc"
  })
}
```

The address is `aws_vpc.balerica`. AWS assigns the ID after creation. `instance_tenancy = "default"` means shared AWS hardware tenancy, NOT the AWS default VPC. Both DNS settings prepare the VPC for our later application, endpoints and database DNS needs. `merge()` preserves common tags and adds the resource-specific Name. Terraform does not search for an existing VPC with that Name and adopt it.

## 7. Create subnets.tf

```hcl
resource "aws_subnet" "public" {
  for_each = local.public_subnets

  vpc_id                  = aws_vpc.balerica.id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = true

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-public-${substr(each.key, -1, 1)}"
    Tier = "public"
  })
}

resource "aws_subnet" "private1" {
  for_each = local.private1_subnets

  vpc_id                  = aws_vpc.balerica.id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = false

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-private1-${substr(each.key, -1, 1)}"
    Tier = "private1"
  })
}

resource "aws_subnet" "private2" {
  for_each = local.private2_subnets

  vpc_id                  = aws_vpc.balerica.id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = false

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-private2-${substr(each.key, -1, 1)}"
    Tier = "private2"
  })
}
```

## 8. Anatomy of for_each

| Expression | Meaning in Public A |
|---|---|
| `for_each = local.public_subnets` | Declare one instance per map entry |
| `each.key` | `us-east-1a` |
| `each.value.cidr` | `10.20.1.0/24` |
| `each.value.az` | `us-east-1a` |
| `substr(each.key, -1, 1)` | Final character `a` |
| `aws_vpc.balerica.id` | ID of the newly managed VPC |

A resource using `for_each` has keyed instances. Example: `aws_subnet.public["us-east-1a"]`. The keys must be known before apply. A `count`-based design would use numeric positions; here AZ keys convey network identity. Changing an AZ key changes the resource address and can imply deletion and creation. Never rename keys casually.

Terraform infers the VPC dependency from `vpc_id = aws_vpc.balerica.id`. The nine subnets may be created concurrently after the VPC becomes available. No `sleep` or explicit `depends_on` is needed for that relationship.

## 9. Create outputs.tf

These are the first outputs; append new outputs in later gates, do not overwrite these.

```hcl
output "vpc_id" {
  description = "Terraform-managed Balerica VPC ID"
  value       = aws_vpc.balerica.id
}

output "vpc_cidr" {
  description = "Balerica VPC IPv4 CIDR"
  value       = aws_vpc.balerica.cidr_block
}

output "public_subnet_ids" {
  value = { for az, subnet in aws_subnet.public : az => subnet.id }
}

output "private1_subnet_ids" {
  value = { for az, subnet in aws_subnet.private1 : az => subnet.id }
}

output "private2_subnet_ids" {
  value = { for az, subnet in aws_subnet.private2 : az => subnet.id }
}
```

An output exposes values from Terraform state; it does not create infrastructure. Maps preserve AZ-to-ID associations for Gate 11 routing and Gate 12 EC2 placement.

## 10. Format, validate and inspect the plan

Use the existing remote backend. Do not rerun bootstrap. If initialization is necessary use the previously verified `terraform init -backend-config=backend.hcl` without migration/reconfiguration flags. Stop on unexpected backend prompts.

```bash
terraform fmt
terraform fmt -check
terraform validate
terraform plan -lock-timeout=30s -out=gate10.tfplan
terraform show gate10.tfplan
```

Expected first deployment summary: **10 to add, 0 to change, 0 to destroy**. One VPC and nine subnets. No AWS-created default VPC components are separately counted. Output changes may also be shown. Review every address, CIDR, AZ, tag and public-IP setting. VPC ID and subnet IDs will be known after apply. Any different resource action or unexpected scope requires investigation. Saved plans may contain sensitive information; ensure `*.tfplan` is ignored by Git and store privately.

## 11. Apply only the approved plan

After instructor approval, using the same configuration, account, backend and workspace:

```bash
terraform apply -lock-timeout=30s gate10.tfplan
```

A saved-plan apply does not ask for additional confirmation. Never use `-auto-approve` or `-lock=false`. If configuration, credentials, backend or scope changes, generate and review a new plan. A failed or interrupted apply can leave partial resources; stop, preserve state and inspect before retrying. Never delete state to start again.

## 12. Verify Terraform and AWS independently

```bash
terraform state list
terraform output
terraform output -raw vpc_id
```

Expect ten managed resource addresses. In Bash, retrieve the actual ID, not a Name tag:

```bash
VPC_ID=$(terraform output -raw vpc_id) || exit 1
[[ "$VPC_ID" =~ ^vpc-[0-9a-f]+$ ]] || exit 1
aws ec2 describe-vpcs --region us-east-1 --vpc-ids "$VPC_ID" \
  --query 'Vpcs[].[VpcId,CidrBlock,IsDefault,State]' --output table
aws ec2 describe-subnets --region us-east-1 \
  --filters "Name=vpc-id,Values=$VPC_ID" \
  --query 'Subnets[].[SubnetId,CidrBlock,AvailabilityZone,MapPublicIpOnLaunch,State]' --output table
aws ec2 describe-vpc-attribute --region us-east-1 --vpc-id "$VPC_ID" --attribute enableDnsSupport
aws ec2 describe-vpc-attribute --region us-east-1 --vpc-id "$VPC_ID" --attribute enableDnsHostnames
aws ec2 describe-route-tables --region us-east-1 \
  --filters "Name=vpc-id,Values=$VPC_ID" --query 'RouteTables[].Routes' --output json
```

Check `IsDefault=false`, VPC available, nine available subnets, nine correct CIDRs, three per selected AZ, three public-IP flags true and six false, both DNS attributes true. Expect only the main route table with local routing in a fresh VPC. Unexpected network components require investigation. AWS console: VPC > Your VPCs > select exact ID > Resource map, Subnets, Route tables. Verify no IGW attachment or EC2 deployment yet.

## 13. Verify remote state and convergence

Using the approved bucket name from backend.hcl, set a shell variable (not another project configuration file):

```bash
read -r -p 'Verified backend bucket: ' STATE_BUCKET
aws s3api head-object --bucket "$STATE_BUCKET" \
  --key module1/lab4a/terraform.tfstate --region us-east-1 \
  --query '{Version:VersionId,Encryption:ServerSideEncryption,Modified:LastModified}'
terraform plan -lock-timeout=30s -detailed-exitcode
```

The plan exit code is 0 for no changes, 2 for proposed changes, 1 for error. In an unchanged environment expect 0 and no changes. Do not apply a second plan merely because it exists. Inspect state metadata only; do not download or submit raw state. The lock object is normally absent once operations finish; historical lock versions may remain in the versioned bucket. Do not delete them.

## 14. Troubleshooting

| Symptom | Required response |
|---|---|
| Invalid index | Check the three list lengths and AZ-to-number alignment |
| Invalid for_each | Verify map keys are known from inputs |
| InvalidSubnet.Conflict | Check overlapping CIDRs in the exact VPC, inspect partial apply |
| InvalidParameterValue for AZ | Verify account-specific zone availability |
| VPC quota exceeded | Request approved quota or cleanup review; never delete an unrelated VPC |
| AccessDenied | Identify action, role and policy; seek approved permissions |
| State lock error | Wait or follow Gate 09 incident procedure |
| Unexpected replacements | Stop and inspect changes in CIDR, AZ or resource address |
| Unexpected state empty | Stop; verify backend and escalate |

## 15. Sith policy

The VPC is now real. Your state is now real. Your responsibility is now real.

Never erase HCL, state, state versions or locks to resolve a deployment error. Never casually change subnet keys or CIDRs after deployment. Never modify these resources manually in the console to make Terraform appear successful. Unauthorized manipulation of authoritative infrastructure records is a critical incident and may result in immediate termination under employer policy. Chewbacca does not recognize frustration as a change ticket.

## 16. Exercises and instructor answer key

| Question | Expected answer |
|---|---|
| Why four blocks but ten resources? | One VPC and three maps of three subnet instances. |
| What is each.key? | The AZ map key. |
| What is each.value.cidr? | The calculated subnet CIDR. |
| Why no hardcoded VPC ID? | The reference establishes dependency and selects the managed VPC. |
| Does default tenancy mean default VPC? | No, it selects tenancy. |
| Is Public A Internet-ready? | No, Gate 11 must add IGW routing. |
| How many assignable IPs per /24? | 251. |
| Why not nine resource blocks? | Maps and for_each reduce duplication and preserve keyed identities. |
| What happens when an AZ key changes? | Resource identity changes; plan can delete/create instances. |
| Why use the output map? | Retain AZ-to-subnet-ID association. |
| What does a zero-change plan demonstrate? | No proposed changes at that observation, not perpetual absence of drift. |
| What if apply partially fails? | Preserve state, inspect and obtain an approved corrective plan. |

## 17. Completion checklist

- [ ] Verified account, region, default workspace and application backend.
- [ ] Created vpc.tf, subnets.tf, outputs.tf using Gate 06 locals unchanged.
- [ ] Reviewed first plan: ten adds, zero changes, zero destroys.
- [ ] Applied authorized plan and verified ten state addresses.
- [ ] AWS independently confirms nondefault VPC, nine subnets and DNS settings.
- [ ] Verified remote state metadata and subsequent no-change plan.
- [ ] Submit sanitized plan summary, resource-map screenshot, subnet inventory and no-change summary through approved class channel. Never submit state or saved plan files, credentials or tokens.

Keep the infrastructure for Gate 11. VPC and subnet objects alone normally incur no direct hourly charge; S3 storage/requests and future resources can cost money. No teardown until Gate 16 unless instructor approves an exception.

## 18. Reading material

- [HashiCorp: for_each](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)
- [HashiCorp: cidrsubnet](https://developer.hashicorp.com/terraform/language/functions/cidrsubnet)
- [AWS provider: aws_vpc](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc)
- [AWS provider: aws_subnet](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/subnet)
- [AWS VPC subnet sizing](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)

**Next: Gate 11 — Internet Gateway and Route Tables.**
