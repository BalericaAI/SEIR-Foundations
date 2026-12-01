# SEIR Foundations — Module 1 | Special Lab 4A
# Gate 11 — Internet Gateway and Route Tables

**Duration:** 75–90 minutes | **Prerequisites:** Gates 01–10 | **Scope:** 14 additional Terraform-managed resources.

## 1. Learning objectives

- Explain public versus private subnet routing, longest-prefix matching and the implicit main route table association.
- Attach an Internet Gateway (IGW) to the Terraform-managed nondefault VPC.
- Create three route tables, one IPv4 default route and nine explicit associations using `for_each`.
- Review a saved plan, apply with approval and independently verify AWS routing and remote state.
- Distinguish routing, addressing and security. No NAT Gateway, EC2, ALB, Aurora or new security group rules in this gate.

## 2. Target architecture

The existing Gate 10 network is retained. Example addressing from the existing tfvars:

| Tier | AZ A | AZ B | AZ C | Route table |
|---|---|---|---|---|
| Public | 10.20.1.0/24 | 10.20.2.0/24 | 10.20.3.0/24 | balerica-public-rt |
| Private 1 | 10.20.11.0/24 | 10.20.12.0/24 | 10.20.13.0/24 | balerica-private1-rt |
| Private 2 | 10.20.21.0/24 | 10.20.22.0/24 | 10.20.23.0/24 | balerica-private2-rt |

```mermaid
flowchart TD
 Internet((Internet)) <--> IGW[Internet Gateway]
 subgraph VPC[Custom Balerica VPC 10.20.0.0/16]
 IGW <--> PUBRT[Public RT: local + default via IGW]
 PUBRT --- PA[Public A]
 PUBRT --- PB[Public B]
 PUBRT --- PC[Public C]
 P1RT[Private 1 RT: local only] --- P1A[Private 1 A]
 P1RT --- P1B[Private 1 B]
 P1RT --- P1C[Private 1 C]
 P2RT[Private 2 RT: local only] --- P2A[Private 2 A]
 P2RT --- P2B[Private 2 B]
 P2RT --- P2C[Private 2 C]
 MAIN[Main RT: local only; no lab subnet implicitly associated]
 end
```

Lines between route tables and subnets represent associations, not physical network links. Local routing permits traffic between VPC subnets subject to security controls. Private tiers are not automatically isolated from one another.

## 3. Routing fundamentals

A route table determines the next hop for a destination. AWS selects the most specific matching destination prefix (with additional priority rules for equal prefixes). For our simple IPv4 configuration:

| Destination | Public target | Private 1 target | Private 2 target |
|---|---|---|---|
| 10.20.0.0/16 | local | local | local |
| 0.0.0.0/0 | IGW | No route | No route |

AWS automatically supplies the local route for the VPC CIDR in each route table. Do not create another local route. The default route matches any IPv4 address not matched by a more specific route. Example: a packet to 10.20.21.10 matches /16 rather than /0. A packet to 8.8.8.8 matches /0 in the public table; the private tables have no matching route.

The route table is not a firewall. A route does not grant permission to connect. Security groups, network ACLs, host firewall and application listener still matter. An EC2 instance using the IPv4 IGW also needs a public IPv4 address or Elastic IP. The IGW performs the public/private IPv4 address mapping; the instance normally sees its private address. Automatic public IP assignment is a subnet launch setting, not a route.

## 4. Main versus custom route tables

Every VPC has a main route table. A subnet without an explicit association uses that main table. Gate 10 subnets therefore use the main table implicitly. Each subnet can have only one effective route table at a time, but a route table can serve multiple subnets.

We retain the main table and explicitly associate every lab subnet with its tier's custom table. We do not manage the main table using `aws_default_route_table` or replace the main association. This prevents unintended changes to other subnets. A custom table is not automatically used merely because it exists.

## 5. Preflight — protect Gate 10

Use Bash and the existing application root `module1/lesson4a_terraform`. Use the approved deployment identity, not the bootstrap administrator or Gate 09 demonstration directory.

```bash
pwd
terraform version
aws sts get-caller-identity
terraform workspace show
terraform state list
terraform output -raw vpc_id
terraform plan -lock-timeout=30s -detailed-exitcode
```

Before adding files, expect ten managed addresses and a zero-change plan (exit 0; exit 2 means proposed changes, exit 1 means error). Verify account against `expected_account_id`, region us-east-1, default workspace and initialized backend against `backend.hcl`. Confirm the application key is `module1/lab4a/terraform.tfstate`, not the demo key. Confirm no unintended environment or CLI overrides. If any check fails, stop. Do not migrate, reconfigure, import or delete state. Verify authorized permissions for IGW, route tables, routes, associations, tagging and describe operations in addition to backend permissions.

```bash
VPC_ID=$(terraform output -raw vpc_id) || exit 1
[[ "$VPC_ID" =~ ^vpc-[0-9a-f]+$ ]] || exit 1
aws ec2 describe-vpcs --region us-east-1 --vpc-ids "$VPC_ID" \
  --query 'Vpcs[].[VpcId,CidrBlock,IsDefault]' --output table
aws ec2 describe-route-tables --region us-east-1 \
  --filters "Name=vpc-id,Values=$VPC_ID" --output json
aws ec2 describe-internet-gateways --region us-east-1 \
  --filters "Name=attachment.vpc-id,Values=$VPC_ID" --output json
```

Expect the nondefault Gate 10 VPC, one main table with local routing, and no attached IGW. Investigate any discrepancy before proceeding. Do not touch the separate Bash-created VPC even if its Name and CIDR match.

## 6. Create routing.tf — complete file

Create the following file once. Keep all existing files and variable names. No additional student-specific variables are required.

```hcl
resource "aws_internet_gateway" "balerica" {
  vpc_id = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-igw"
  })
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-public-rt"
    Tier = "public"
  })
}

resource "aws_route_table" "private1" {
  vpc_id = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-private1-rt"
    Tier = "private1"
  })
}

resource "aws_route_table" "private2" {
  vpc_id = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-private2-rt"
    Tier = "private2"
  })
}

resource "aws_route" "public_internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.balerica.id
}

resource "aws_route_table_association" "public" {
  for_each = aws_subnet.public

  subnet_id      = each.value.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "private1" {
  for_each = aws_subnet.private1

  subnet_id      = each.value.id
  route_table_id = aws_route_table.private1.id
}

resource "aws_route_table_association" "private2" {
  for_each = aws_subnet.private2

  subnet_id      = each.value.id
  route_table_id = aws_route_table.private2.id
}
```

## 7. Understand the dependency graph

```mermaid
flowchart TD
 V[aws_vpc.balerica] --> I[aws_internet_gateway.balerica]
 V --> R[aws_route_table.public]
 V --> S[aws_subnet.public instances]
 I --> D[aws_route.public_internet]
 R --> D
 R --> A[aws_route_table_association.public instances]
 S --> A
```

Private associations follow the same pattern without an Internet route. References establish implicit dependencies. The public route and public associations can be created independently once their own prerequisites exist. In Gate 12, EC2 should explicitly depend on both the public route and the public associations if we require network routing to be ready before instance startup.

`for_each = aws_subnet.public` chains the existing AZ-keyed subnet resource map into another resource. `each.key` is the AZ; `each.value.id` is the AWS subnet ID. Unlike Gate 10, each.value is now a resource object rather than the local CIDR object. The keys are already known from the original input map. Example address: `aws_route_table_association.public["us-east-1a"]`.

We use a standalone `aws_route` resource, not an inline `route` block. Do not mix inline routes and standalone route resources for the same route table; competing ownership can cause perpetual differences or overwritten routes.

## 8. Append to outputs.tf

Keep all five Gate 10 outputs. Append these four blocks once.

```hcl
output "internet_gateway_id" {
  description = "Balerica VPC Internet Gateway ID"
  value       = aws_internet_gateway.balerica.id
}

output "public_route_table_id" {
  value = aws_route_table.public.id
}

output "private1_route_table_id" {
  value = aws_route_table.private1.id
}

output "private2_route_table_id" {
  value = aws_route_table.private2.id
}
```

## 9. Format, validate and plan

```bash
terraform fmt
terraform fmt -check
terraform validate
terraform plan -lock-timeout=30s -out=gate11.tfplan
terraform show gate11.tfplan
```

| Resource | Adds |
|---|---:|
| Internet Gateway | 1 |
| Custom route tables | 3 |
| Public default route | 1 |
| Explicit associations | 9 |
| Total | 14 |

Expected: **14 to add, 0 to change, 0 to destroy**. Existing ten resources must remain. The AWS-created main table and automatic local routes are not separately managed resources. Review all nine association targets and the public default route. Private tables must not contain a default route. Any unexpected action is a stop condition. Keep saved plans private and ignored by Git.

## 10. Apply the approved plan

```bash
terraform apply -lock-timeout=30s gate11.tfplan
```

Only execute after instructor approval and verification of account, backend and workspace. A saved plan applies without another approval prompt. Do not use `-auto-approve`, `-lock=false`, `-target` or manual console changes to force success. If apply fails, preserve state and inspect the partial deployment before generating a new approved plan.

## 11. Independent AWS verification

```bash
terraform state list
terraform output
VPC_ID=$(terraform output -raw vpc_id) || exit 1
[[ "$VPC_ID" =~ ^vpc-[0-9a-f]+$ ]] || exit 1
aws ec2 describe-internet-gateways --region us-east-1 \
  --filters "Name=attachment.vpc-id,Values=$VPC_ID" \
  --query 'InternetGateways[].{ID:InternetGatewayId,Attachments:Attachments}'
aws ec2 describe-route-tables --region us-east-1 \
  --filters "Name=vpc-id,Values=$VPC_ID" \
  --query 'RouteTables[].{ID:RouteTableId,Routes:Routes,Associations:Associations}' \
  --output json
```

Expect 24 Terraform-managed addresses, one attached IGW, four AWS route tables including main, and nine explicit subnet associations. Compare each association's SubnetId with the corresponding Gate 10 output map. Verify the public table contains the active local route and active default route to the exact IGW; each private table contains only the local route. Main remains local-only. Verify no NAT or EC2 was created. In the console, select the exact VPC ID and inspect Resource map and Route tables > Routes / Subnet associations.

## 12. Automated read-only routing checker

Run this Bash block from the application root after apply. It compares Terraform outputs with live AWS data, not Name tags. Python 3 and AWS CLI are required. It writes no infrastructure and does not download state. The approved identity and backend preflight still apply.

```bash
python3 - <<'PY'
import json
import subprocess


def run(*args):
    return json.loads(subprocess.check_output(args, text=True))


def check(condition, message):
    if not condition:
        raise SystemExit('FAIL: ' + message)
    print('PASS: ' + message)


out = {k: v['value'] for k, v in run('terraform', 'output', '-json').items()}
vpc = out['vpc_id']
region = 'us-east-1'
aws = ['aws', 'ec2']
opts = ['--region', region, '--output', 'json']
tables = run(*aws, 'describe-route-tables', *opts,
             '--filters', f'Name=vpc-id,Values={vpc}')['RouteTables']
by_id = {t['RouteTableId']: t for t in tables}
check(len(tables) == 4, 'Four route tables including main')
igws = run(*aws, 'describe-internet-gateways', *opts,
           '--filters', f'Name=attachment.vpc-id,Values={vpc}')['InternetGateways']
check(len(igws) == 1 and igws[0]['InternetGatewayId'] == out['internet_gateway_id']
      and any(a['VpcId'] == vpc and a['State'] == 'available'
              for a in igws[0]['Attachments']), 'Correct IGW attached')
main = [t for t in tables if any(a.get('Main') for a in t['Associations'])]
check(len(main) == 1, 'One main route table')
for tier in ('public', 'private1', 'private2'):
    table = by_id[out[f'{tier}_route_table_id']]
    expected = set(out[f'{tier}_subnet_ids'].values())
    actual = {a['SubnetId'] for a in table['Associations']
              if 'SubnetId' in a and a.get('AssociationState', {}).get('State') == 'associated'}
    check(len(expected) == 3 and actual == expected, f'{tier}: exact three associations')
    routes = table['Routes']
    local = [r for r in routes if r.get('DestinationCidrBlock') == out['vpc_cidr']
             and r.get('GatewayId') == 'local' and r.get('State') == 'active']
    check(len(local) == 1, f'{tier}: active local route')
    if tier == 'public':
        default = [r for r in routes if r.get('DestinationCidrBlock') == '0.0.0.0/0'
                   and r.get('GatewayId') == out['internet_gateway_id']
                   and r.get('State') == 'active']
        check(len(routes) == 2 and len(default) == 1, 'Public: active IGW default route only besides local')
    else:
        check(len(routes) == 1, f'{tier}: local only')
check(len(main[0]['Routes']) == 1 and main[0]['Routes'][0].get('GatewayId') == 'local'
      and main[0]['Routes'][0].get('DestinationCidrBlock') == out['vpc_cidr']
      and main[0]['Routes'][0].get('State') == 'active', 'Main: active local route only')
check(not any('SubnetId' in a for a in main[0]['Associations']), 'No explicit subnet associations to main')
print('Gate 11 routing checks passed.')
PY
```

The checker assumes our exact IPv4-only lab topology. It is not a general-purpose enterprise routing auditor and does not test packet connectivity. An error or missing output is a failed verification, not permission to alter infrastructure manually.

## 13. Convergence and state verification

```bash
terraform plan -lock-timeout=30s -detailed-exitcode
read -r -p 'Verified backend bucket: ' STATE_BUCKET
aws s3api head-object --bucket "$STATE_BUCKET" \
  --key module1/lab4a/terraform.tfstate --region us-east-1 \
  --query '{Version:VersionId,Encryption:ServerSideEncryption,Modified:LastModified}'
```

Expect exit 0 for the plan. Confirm state metadata is present in the protected application backend. Do not submit raw state, saved plans or historical state versions. An absent active lock after completion is normal.

## 14. Troubleshooting

| Symptom | Required response |
|---|---|
| IGW already attached | Verify VPC ID, existing state and partial apply; do not detach an unknown gateway. |
| RouteAlreadyExists | Inspect current routes and state ownership; do not delete routes blindly. |
| Association conflict | Verify explicit versus implicit association and existing ownership. |
| Blackhole route | Verify target existence and attachment; investigate before changing. |
| Invalid for_each | Verify Gate 10 subnet map names and keys. |
| Unexpected private default route | Stop and investigate drift or unauthorized change. |
| AccessDenied | Request narrowly scoped approved permissions. |
| Lock error | Follow Gate 09; never bypass locking. |
| No Internet test possible | Expected: no EC2 exists yet. Gate 12/14 validate connectivity. |

## 15. Sith infrastructure policy

A route table change can disconnect an entire application tier. A default route is not a harmless string. Never modify the main route table, detach an IGW, delete an association or open private routing merely to make a test pass. Preserve authoritative HCL and state. Unauthorized manipulation may result in immediate termination under employer policy. Chewbacca does not recognize a networking error as authorization to dismantle the network.

## 16. Twelve exercises and instructor answers

| Question | Expected answer |
|---|---|
| What makes a subnet public? | A route to an IGW; actual IPv4 Internet connectivity also needs public addressing and permitted traffic. |
| Does public IP assignment create a route? | No. |
| Which route wins for 10.20.21.10? | The local /16 rather than /0. |
| What does 0.0.0.0/0 mean? | Default IPv4 destination prefix. |
| How many route tables exist? | Four, including the AWS-created main table. |
| Why not modify main? | Preserve default behavior and avoid unintended changes to implicitly associated subnets. |
| Can three subnets share one route table? | Yes. |
| Can one subnet use two effective route tables? | No. |
| What is each.value.id in an association? | The managed subnet ID. |
| Can Private 1 reach Private 2? | Routing permits local VPC traffic; security controls determine whether it succeeds. |
| Why no NAT? | Not needed for the current public application tier; private Internet egress is deferred. |
| How many managed resources after Gate 11? | 24: ten previous plus fourteen new. |

## 17. Completion checklist

- [ ] Verified account, backend, workspace and unchanged Gate 10 baseline.
- [ ] Created routing.tf and appended four outputs.
- [ ] Reviewed and applied approved 14-add, zero-change, zero-destroy plan.
- [ ] Verified one IGW, four route tables, nine explicit associations and correct routes.
- [ ] Read-only checker passed; subsequent Terraform plan shows no changes.
- [ ] Submitted sanitized plan summary, route table screenshots and checker result through approved class channel.
- [ ] Retained infrastructure and protected state for Gate 12.

IGWs and route tables generally have no direct hourly charge, but traffic, public IPv4 addresses, future EC2 and S3 usage may incur costs. Do not tear down until Gate 16 unless authorized.

## 18. Reading material

- [AWS: VPC route tables](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Route_Tables.html)
- [AWS: Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)
- [AWS provider: aws_route](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/route)
- [AWS provider: aws_route_table_association](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/route_table_association)
- [HashiCorp: for_each](https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)

**Next: Gate 12 — Security Groups and EC2 Deployment.**
