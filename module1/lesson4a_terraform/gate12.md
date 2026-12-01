# SEIR Foundations — Module 1 | Special Lab 4A
# Gate 12 — Security Groups and EC2 Deployment

**Prerequisites:** Gates 01–11 passed; Terraform >= 1.10; AWS CLI authenticated; personal Balerica Bank AMI from Gate 04. **Duration:** 90 minutes. **Scope:** synthetic lab data only.

## 1. Mission

Deploy the student's own Balerica Bank AMI into the Terraform-managed VPC, in the first configured public AZ. Do not use the default VPC, hardcode subnet IDs, reinstall the application or change the remote backend. Student-specific inputs belong exclusively in `terraform.tfvars`.

## 2. Architecture

```mermaid
flowchart TD
    C[Authorized client IPv4 /32] --> I[Internet Gateway]
    I --> R[Public route table]
    R --> S[First configured public subnet]
    S --> G[Security group: TCP 22 and 8000]
    G --> E[EC2 t3.micro / personal AMI]
    E --> A[systemd / FastAPI / COBOL / SQLite]
    T[Terraform] --> B[S3 state backend]
    T --> E
```

The security group is associated with the EC2 network interface, not the subnet. The diagram represents the logical access path. Private1 and Private2 remain reserved; no NAT, ALB, Aurora or ASG is added. The instance has a public IPv4 address for this temporary lab. HTTP is unencrypted; never send real banking data or credentials over it. Public IPv4, EC2 and EBS may incur charges.

## 3. Understand the security boundary

Security groups are stateful, allow-only virtual firewalls. Return traffic for an allowed connection is automatically permitted. Network ACLs are separate, subnet-level and stateless. Routing establishes a path; security groups determine whether traffic is allowed. An Internet Gateway alone does not expose every instance.

| Direction | Protocol | Port | Source/destination |
|---|---|---|---|
| Ingress | TCP | 22 | Student public IPv4 /32 |
| Ingress | TCP | 8000 | Student public IPv4 /32 |
| Egress | All | All | 0.0.0.0/0 |

Broad IPv4 egress is a deliberate introductory lab choice, not a production least-privilege design. No IPv6 ingress or egress is configured. Production access should normally use private instances, managed administrative access and TLS at an approved ingress layer.

## 4. Preflight — verify identity and state

From the existing `lesson4a_terraform` directory:

```bash
aws sts get-caller-identity
terraform workspace show
terraform state list
terraform output vpc_id
terraform output public_subnet_ids
terraform output public_route_table_id
terraform plan -lock-timeout=30s -detailed-exitcode
```

Confirm the account matches `expected_account_id`, the workspace is `default`, and the backend is the Gate 08 backend. Expect 24 managed resources and exit code 0 from the baseline plan. Exit code 2 indicates changes; exit code 1 indicates an error. Stop on either until investigated. Do not initialize a different backend, migrate state or delete anything to resolve errors.

## 5. Review the single input file

The following are existing variables, not new declarations. Review the values in your own `terraform.tfvars`; do not replace the entire file with this example.

```hcl
instance_type       = "t3.micro"
balerica_ami_id     = "ami-REPLACE-ME"
key_name            = "REPLACE-ME"
allowed_client_cidr = "203.0.113.10/32"
application_port    = 8000
```

Replace placeholders with your own existing AMI ID, regional EC2 key pair name and actual public IPv4 /32. The documentation address above is intentionally invalid under Gate 06 validation. Obtain the address from an approved IP-check service on the machine/network from which you will connect, not from a different CloudShell session. VPN and ISP changes can alter it. Keep the private key outside the repository; Terraform needs only the key pair name. Never widen ingress to the entire Internet to troubleshoot.

## 6. AMI and key pair verification

In the EC2 console in us-east-1, confirm the image is owned by your account, available, x86_64, HVM, EBS-backed, and compatible with t3.micro. Confirm the image was tested in Gate 04 and has the enabled `balerica-bank.service`. Check the key pair exists in the same region and that you possess its matching private key. AMIs do not carry the source instance's VPC, subnet, security group or public IP. Do not bake secrets into an image.

## 7. Create `security_groups.tf`

```hcl
resource "aws_security_group" "balerica_app" {
  name        = "${var.project_name}-app-sg"
  description = "Restricted Balerica Bank lab access"
  vpc_id      = aws_vpc.balerica.id

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-app-sg"
  })
}

resource "aws_vpc_security_group_ingress_rule" "ssh" {
  security_group_id = aws_security_group.balerica_app.id
  description       = "SSH from authorized student IPv4"
  cidr_ipv4         = var.allowed_client_cidr
  ip_protocol       = "tcp"
  from_port         = 22
  to_port           = 22
}

resource "aws_vpc_security_group_ingress_rule" "application" {
  security_group_id = aws_security_group.balerica_app.id
  description       = "Balerica Bank from authorized student IPv4"
  cidr_ipv4         = var.allowed_client_cidr
  ip_protocol       = "tcp"
  from_port         = var.application_port
  to_port           = var.application_port
}

resource "aws_vpc_security_group_egress_rule" "ipv4" {
  security_group_id = aws_security_group.balerica_app.id
  description       = "Lab IPv4 outbound access"
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}
```

Use standalone rule resources consistently. Do not mix inline rules and standalone rules on this security group. Terraform removes the default outbound rule when creating a managed VPC security group; the explicit egress resource establishes the desired rule. No default security group is attached.

## 8. Create `ec2.tf`

```hcl
data "aws_ami" "balerica" {
  owners = ["self"]

  filter {
    name   = "image-id"
    values = [var.balerica_ami_id]
  }
  filter {
    name   = "state"
    values = ["available"]
  }
  filter {
    name   = "architecture"
    values = ["x86_64"]
  }
  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
  filter {
    name   = "root-device-type"
    values = ["ebs"]
  }
}

data "aws_key_pair" "student" {
  key_name = var.key_name
}

resource "aws_instance" "balerica_bank" {
  ami                         = data.aws_ami.balerica.id
  instance_type               = var.instance_type
  key_name                    = data.aws_key_pair.student.key_name
  subnet_id                   = aws_subnet.public[var.availability_zones[0]].id
  vpc_security_group_ids      = [aws_security_group.balerica_app.id]
  associate_public_ip_address = true

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    encrypted             = true
    delete_on_termination = true
  }

  tags = merge(local.common_tags, {
    Name = "${var.project_name}-bank"
  })

  depends_on = [
    aws_route.public_internet,
    aws_route_table_association.public,
    aws_vpc_security_group_ingress_rule.ssh,
    aws_vpc_security_group_ingress_rule.application,
    aws_vpc_security_group_egress_rule.ipv4
  ]
}
```

The data sources read existing objects; they do not create AMIs or keys. Exact image ID plus owner and compatibility filters fail closed when the wrong AMI is supplied. The first configured AZ is the placement choice, not necessarily us-east-1a. The subnet reference creates an implicit dependency. Explicit dependencies ensure the route, associations and rules are ready before launching. IMDSv2 requires session tokens for metadata access; it does not grant IAM permissions. No instance profile is attached in this gate, so agents requiring AWS APIs will need a separately approved role later. Do not copy credentials to the instance. No user data is necessary because Gate 04 installed and enabled the service. Root volume deletion on termination is intentional for synthetic disposable lab data; the source AMI and snapshots remain separate. Review any additional AMI volumes and encryption/KMS permissions before applying.

## 9. Append to `outputs.tf`

Preserve all existing Gate 10 and 11 outputs.

```hcl
output "instance_id" {
  value = aws_instance.balerica_bank.id
}

output "instance_public_ip" {
  value = aws_instance.balerica_bank.public_ip
}

output "instance_private_ip" {
  value = aws_instance.balerica_bank.private_ip
}

output "instance_subnet_id" {
  value = aws_instance.balerica_bank.subnet_id
}

output "security_group_id" {
  value = aws_security_group.balerica_app.id
}

output "application_url" {
  value = "http://${aws_instance.balerica_bank.public_ip}:${var.application_port}"
}
```

A public IP is not a permanent endpoint; stop/start can change it. Outputs are recorded in state. Do not publish them indiscriminately.

## 10. Format, validate and plan

```bash
terraform fmt
terraform validate
terraform plan -lock-timeout=30s -out=gate12.tfplan
terraform show gate12.tfplan
```

Expected first Gate 12 plan: **5 to add, 0 to change, 0 to destroy** (one SG, three rules, one EC2). Two data sources may be read but are not managed resource additions. Verify AMI, instance type, selected subnet, SG rules, encrypted root and IMDSv2. Stop if any existing network resource is modified or destroyed. Saved plans can contain sensitive values; keep them outside Git and do not share them. An authorized reviewer must approve the exact plan before apply.

## 11. Deploy

```bash
terraform apply -lock-timeout=30s gate12.tfplan
terraform output
terraform state list
```

Applying a saved plan does not prompt for another confirmation. Expected managed count after success: 29. If apply fails partially, preserve state and investigate; do not blindly rerun the saved plan. Generate a fresh reviewed plan after resolving the issue.

## 12. Independent AWS verification

```bash
INSTANCE_ID=$(terraform output -raw instance_id)
SG_ID=$(terraform output -raw security_group_id)
VPC_ID=$(terraform output -raw vpc_id)
aws ec2 wait instance-running --region us-east-1 --instance-ids "$INSTANCE_ID"
aws ec2 wait instance-status-ok --region us-east-1 --instance-ids "$INSTANCE_ID"
aws ec2 describe-instances --region us-east-1 --instance-ids "$INSTANCE_ID" \
  --query 'Reservations[0].Instances[0].{ID:InstanceId,VPC:VpcId,Subnet:SubnetId,AMI:ImageId,Type:InstanceType,PublicIP:PublicIpAddress,SGs:SecurityGroups,Metadata:MetadataOptions}'
aws ec2 describe-security-group-rules --region us-east-1 \
  --filters "Name=group-id,Values=$SG_ID"
```

Confirm VPC matches the output and is not default; subnet matches the first configured AZ's public subnet; AMI matches tfvars; only intended SG attached; ingress exactly two TCP /32 rules and egress exactly one all-protocol IPv4 rule; metadata tokens required. Verify the root EBS volume encryption in EC2 console. EC2 status checks do not prove application health.

## 13. Initial application smoke test

From the authorized client, with the matching private key:

```bash
PUBLIC_IP=$(terraform output -raw instance_public_ip)
# Replace the key path with your actual local private key path.
ssh -i /path/to/student-key.pem ec2-user@"$PUBLIC_IP"
```

Verify the SSH host key through an approved trusted source before accepting it. On the instance:

```bash
systemctl is-enabled balerica-bank.service
systemctl is-active balerica-bank.service
sudo systemctl status balerica-bank.service --no-pager
curl --fail --show-error --max-time 10 http://127.0.0.1:8000/status
exit
```

Back on the authorized client:

```bash
APP_URL=$(terraform output -raw application_url)
curl --fail --show-error --max-time 15 "$APP_URL/status"
```

Gate 14 will perform detailed application validation. Do not post payment transactions in this gate. If SSH or HTTP fails, check the actual client IP, route, SG, NACL, service and host firewall. Do not open access to the world.

## 14. Convergence and state

```bash
terraform plan -lock-timeout=30s -detailed-exitcode
```

Expect exit code 0 and no changes. Inspect the S3 object metadata/version history without downloading state contents. The lock object should not remain current after successful completion. Retain the backend and HCL. Do not destroy the instance yet; subsequent gates use it.

## 15. Troubleshooting

| Symptom | Investigation |
|---|---|
| AMI query returns no results | Account, region, owner, image state, architecture, ID |
| Key pair not found | Region and exact key pair name |
| UnauthorizedOperation | Approved deployment role and IAM/SCP restrictions; escalate |
| Capacity or quota error | Instructor-approved AZ or quota investigation; do not reorder AZs casually |
| SSH timeout | Client /32, public IP, IGW route, NACL, SG |
| SSH permission denied | Correct ec2-user and matching private key; AMI authorized_keys |
| HTTP refused | systemd, listening address, port, application logs |
| Local HTTP works, remote fails | Client IP, SG, NACL, host firewall, route |
| Encrypted AMI launch fails | Snapshot/KMS permissions and key availability |
| State lock error | Wait or escalate per Gate 09; never bypass locking |
| Unexpected replacement | Stop; inspect AMI/subnet changes and data impact |

## 16. Sith infrastructure policy

Chewbacca does not accept `AccessDenied` as permission to attach AdministratorAccess. Do not delete state, HCL, AMIs or snapshots to resolve errors. Do not open SSH or port 8000 to 0.0.0.0/0. Do not manually replace the instance or modify the SG behind Terraform's back. Changing an AMI or subnet can replace the instance and delete its root volume, including local SQLite data. Review the plan. Unauthorized state/configuration manipulation can result in immediate termination under employer policy. Your ability to click a button is not authorization to click it.

## 17. Assessment and instructor answers

1. Why use `owners = ["self"]`? — Restricts AMI lookup to the student's account.
2. Does an AMI include its original VPC? — No.
3. Why use a subnet resource reference? — Dynamic ID and implicit dependency.
4. Why select AZ index zero? — Deterministic placement from student configuration.
5. Does a public IP alone provide connectivity? — No; routing and security must permit it.
6. Are security groups stateful? — Yes.
7. Why restrict ingress to /32? — Only one authorized IPv4 address matches.
8. Why require IMDSv2? — Token-based metadata access reduces certain metadata abuse risks.
9. Why no user data? — The validated AMI already contains the enabled service.
10. Does the key pair data source create a key? — No.
11. Why five additions rather than seven? — Data sources are reads, not managed additions.
12. What happens to SQLite on instance replacement? — Local root-volume data may be lost; no automatic migration.
13. Does an EC2 status check prove FastAPI works? — No.
14. Why retain the state bucket? — Independent lifecycle and protected operational history.
15. What if the client IP changes? — Update only tfvars, review and apply the authorized rule change.

## 18. Gate completion checklist

- [ ] Verified identity, backend, workspace and unchanged Gate 11 baseline.
- [ ] Personal AMI and regional key pair verified.
- [ ] Added security_groups.tf and ec2.tf; appended outputs.
- [ ] Reviewed and approved 5-add plan with no existing resource changes.
- [ ] EC2 running in custom VPC and first configured public subnet.
- [ ] Exactly two restricted ingress rules and one intended IPv4 egress rule.
- [ ] IMDSv2 required and root volume encrypted.
- [ ] EC2 status checks and local/remote status smoke tests passed.
- [ ] Subsequent plan reports no changes; remote state preserved.
- [ ] No private keys, state, saved plans or sensitive logs committed.

## 19. References

- https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/instance
- https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/ami
- https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/key_pair
- https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/vpc_security_group_ingress_rule
- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html
- https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html

**Next:** Gate 13 — Terraform commands and execution plans.
