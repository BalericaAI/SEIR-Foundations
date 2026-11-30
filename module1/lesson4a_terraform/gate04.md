# SEIR Foundations — Module 1
## Special Lab 4A — Gate 04: Personal Balerica Bank AMI Preparation

**Prerequisite:** Gates 01–03 and a working Balerica Bank EC2 installation from the earlier lab.

**Estimated duration:** 75–120 minutes, plus image creation time.

**Objective:** Produce a private, reusable, tested Amazon Machine Image (AMI) containing the banking application. Terraform will later launch it into the student's custom VPC, not the default VPC.

> Chewbacca's rule: An image is not a backup strategy, a credential vault, or proof that an application works.

## 1. Learning objectives

- Distinguish an AMI, EBS snapshot, EC2 instance and launch template.
- Prepare a clean application image with automatic startup.
- Understand image ownership, region, CPU architecture and storage costs.
- Create and test a personal AMI using the AWS console or CLI.
- Record the AMI ID for the single student-editable `terraform.tfvars` file.
- Preserve the source instance, Terraform configuration and state unless authorized to change them.

## 2. What is an AMI?

An Amazon Machine Image supplies the operating system and launch-time disk contents for a new EC2 instance. An EBS-backed image references snapshots of its included EBS volumes and contains block device mapping and launch metadata. It does not capture running process memory. Each launched instance receives its own volumes; it does not share the source instance's SQLite file.

| Component | Responsibility |
|---|---|
| AMI | Reusable machine image and launch metadata |
| EBS snapshot | Point-in-time block storage backup |
| EC2 instance | Running virtual machine |
| Launch template | Parameters used to launch instances, including AMI and networking choices |
| Terraform | Declares and manages the infrastructure lifecycle |

```mermaid
flowchart TD
 A[Working Balerica Bank EC2] --> B[Sanitize and configure startup]
 B --> C[Private AMI and EBS snapshots]
 C --> D[Terraform AMI data source]
 D --> E[New EC2 in custom Balerica VPC]
```

## 3. What travels with the image?

| Usually preserved on included EBS volumes | Not automatically inherited from source instance |
|---|---|
| Operating system and installed packages | VPC and subnet membership |
| Application source and compiled COBOL | Public and private IP addresses |
| Python virtual environment | Security groups |
| systemd unit files and enabled services | IAM instance profile |
| SQLite database files | Running processes and RAM |
| Files, including unwanted secrets | Original EC2 instance ID |

Instance-store contents are not captured by EBS snapshots. Verify which volumes are included. Do not assume that an AMI is portable across regions or CPU architectures without preparation.

## 4. Verify identity and source instance

Run on the workstation or CloudShell authenticated in Gate 03, not inside the bank instance unless it has an approved role.

```bash
export AWS_REGION=us-east-1
export AWS_DEFAULT_REGION="$AWS_REGION"
export AWS_PAGER=""
aws sts get-caller-identity
aws ec2 describe-instances --filters Name=instance-state-name,Values=running,stopped --query 'Reservations[].Instances[].{ID:InstanceId,Name:Tags[?Key==`Name`]|[0].Value,VPC:VpcId,Arch:Architecture,Type:InstanceType}' --output table
```

Compare the account to your authorized lab account. Select the correct source instance in the EC2 console. Do not choose another student's machine or a production system.

```bash
read -r -p 'Enter your source EC2 instance ID: ' SOURCE_INSTANCE_ID
aws ec2 describe-instances --instance-ids "$SOURCE_INSTANCE_ID" --query 'Reservations[0].Instances[0].{ID:InstanceId,Architecture:Architecture,Root:RootDeviceType,State:State.Name,Volumes:BlockDeviceMappings}' --output json
```

For this lab use an EBS-backed x86_64 Amazon Linux 2023 source with a compatible t3.micro target. ARM64 requires an ARM-compatible instance type instead. If the source differs, consult the instructor before proceeding.

## 5. Inspect the application on the source EC2

Connect using your approved SSH method. The following commands run **inside the source EC2**. The paths below assume the standard Balerica installation; verify them rather than blindly overwriting a working deployment.

```bash
whoami
cat /etc/os-release
uname -m
cd /opt/balerica-bank
pwd
command -v cobc
cobc -V
ls -l app/main.py cobol/bin/ data/
find . -maxdepth 3 -name pyvenv.cfg -print
command -v sqlite3
```

Identify the virtual environment. The examples below assume `/opt/balerica-bank/.venv`; substitute the actual existing path if different.

```bash
/opt/balerica-bank/.venv/bin/python -c 'import fastapi, uvicorn; print("Python dependencies OK")'
```

If this fails, locate the existing environment. Do not install random packages or create a second environment to hide the problem.

If the bank is already running, verify it:

```bash
curl -fsS http://127.0.0.1:8000/status
curl -fsS http://127.0.0.1:8000/accounts/100001
sudo ss -ltnp | grep ':8000'
```

A successful HTTP response demonstrates more than a running EC2 instance. The account lookup also exercises the application bridge. Use only synthetic banking data.

## 6. Sanitize before imaging

Prefer a dedicated disposable image-building instance, not a production server or the only copy of important work. Obtain approval before removing any files. Back up authorized configuration securely outside the image.

Inspect for `.env` files, AWS credentials, SSH private keys, Git tokens, Slack webhooks, Jira tokens, shell history, application logs, customer data and secrets in configuration or source. List filenames, not secret contents, during screen sharing.

```bash
sudo find /opt/balerica-bank /home/ec2-user /root -xdev -type f \( -name '.env' -o -name 'credentials' -o -name '*.pem' -o -name 'id_rsa' -o -name 'id_ed25519' -o -name '.git-credentials' \) -print
```

This is a preliminary inventory, not a comprehensive secret scanner. Inspect Git history, logs, cloud-init artifacts, service environment files, other users and attached volumes as appropriate. Never bake long-lived credentials into an AMI. Remove or replace sensitive material using an approved sanitization procedure; rotate any credentials suspected of exposure. Deleting a file does not guarantee that old disk blocks or existing snapshots no longer contain its contents. For real sensitive workloads, build a clean image from trusted inputs instead of imaging a previously secret-bearing disk.

Preserve required non-secret application settings. Use only synthetic SQLite data. Do not copy a student's Terraform state, backend configuration, SSH private keys or personal credentials into the bank image. Verify launch-time SSH key provisioning and host identity behavior on the test instance; use the organization's approved image-generalization process in production.

> SITH WARNING: Do not solve a missing credential by embedding an administrator key in an AMI. Every instance launched from that image could inherit it.

## 7. Automatic application startup with systemd

A manual `uvicorn` command ends when its process exits. An AMI does not capture that running process. We need an enabled service that starts at boot.

Inspect existing services and listeners first:

```bash
systemctl list-unit-files | grep -i balerica || true
sudo ss -ltnp | grep ':8000' || true
id ec2-user
```

If a working service already exists, inspect and reuse it. Otherwise, stop the existing manually launched Uvicorn process gracefully from its owning terminal before creating the service. Do not indiscriminately kill processes. Confirm the service account can read application files, execute COBOL binaries and write the synthetic database and required data/log directories. Do not use chmod 777 or run the application as root.

Create the following unit on the dedicated lab image builder. Adjust the virtual environment path and service user to match the verified installation.

```bash
sudo tee /etc/systemd/system/balerica-bank.service >/dev/null <<'UNIT'
[Unit]
Description=Balerica Bank FastAPI and COBOL Application
After=network.target

[Service]
Type=simple
User=ec2-user
Group=ec2-user
WorkingDirectory=/opt/balerica-bank
Environment=BANK_HOME=/opt/balerica-bank
ExecStart=/opt/balerica-bank/.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=on-failure
RestartSec=5
UMask=0027

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable --now balerica-bank.service
systemctl is-enabled balerica-bank.service
systemctl is-active balerica-bank.service
curl -fsS http://127.0.0.1:8000/status
```

| Directive | Meaning |
|---|---|
| User / Group | Run as a non-root account |
| WorkingDirectory | Establish the application's execution directory |
| Environment | Supply non-secret application configuration |
| ExecStart | Start Uvicorn using the existing Python environment |
| Restart | Restart after a process failure |
| WantedBy | Enable startup during normal multi-user boot |

`0.0.0.0` binds to all IPv4 interfaces. It does not grant Internet access by itself; security groups and routes control reachability. Port 8000 is the lab baseline. Changing Terraform's application port alone does not reconfigure Uvicorn.

Troubleshoot with:

```bash
sudo systemctl status balerica-bank.service --no-pager
sudo journalctl -u balerica-bank.service -n 50 --no-pager
```

Do not share logs containing secrets. If the app depends on optional agent integrations, verify that the core banking endpoints operate without baked-in credentials.

## 8. Reboot validation

On the approved lab builder, schedule a reboot after confirming no other users or important operations are affected.

```bash
sudo reboot
```

Reconnect after EC2 becomes healthy. Do not manually start Uvicorn.

```bash
systemctl is-enabled balerica-bank.service
systemctl is-active balerica-bank.service
curl -fsS http://127.0.0.1:8000/status
curl -fsS http://127.0.0.1:8000/accounts/100001
```

If the application does not start automatically, Gate 04 is not complete. Repair the service before imaging.

## 9. Prepare a consistent SQLite image

Stop synthetic traffic generators and the banking service before capture. Confirm no other processes are writing the database. If sqlite3 is installed and the standard database path is correct:

```bash
sudo systemctl stop balerica-bank.service
sqlite3 /opt/balerica-bank/data/bank.db 'PRAGMA integrity_check;'
```

Expected output: `ok`. Do not delete SQLite journal or WAL files to fix errors. Resolve integrity problems first. For a predictable capture, shut down the dedicated builder gracefully and wait until it is stopped. The enabled systemd service will start on the next boot. This causes downtime; do not do it to a shared or production instance without approval.

## 10. Create the AMI — console method

1. In EC2, select region US East (N. Virginia), `us-east-1`.
2. Select your verified source instance. Stop it if following the consistent-capture procedure above; wait for Stopped.
3. Choose Actions > Image and templates > Create image.
4. Use a unique name such as `balerica-bank-v1-20261129` (use today's date or a version suffix).
5. Review included volumes, encryption and snapshot settings. Do not add unrelated disks.
6. Create image. In EC2 > AMIs > Owned by me, wait for Available.
7. Verify ownership, architecture and private launch permissions. Record the AMI ID.

Do not select no-reboot imaging of a busy running database merely to save time. The stopped-source procedure avoids active application writes.

## 11. Create the AMI — CLI alternative

Use this instead of the console creation method, not in addition to it. Run in the same authorized workstation shell as Section 4.

```bash
aws ec2 stop-instances --instance-ids "$SOURCE_INSTANCE_ID"
aws ec2 wait instance-stopped --instance-ids "$SOURCE_INSTANCE_ID"
AMI_NAME="balerica-bank-v1-$(date -u +%Y%m%dT%H%M%SZ)"
AMI_ID=$(aws ec2 create-image --instance-id "$SOURCE_INSTANCE_ID" --name "$AMI_NAME" --description 'SEIR Module 1 Balerica Bank synthetic lab image' --query ImageId --output text)
printf 'AMI ID: %s\n' "$AMI_ID"
aws ec2 wait image-available --image-ids "$AMI_ID"
aws ec2 describe-images --owners self --image-ids "$AMI_ID" --query 'Images[0].{ID:ImageId,Name:Name,Owner:OwnerId,State:State,Architecture:Architecture,Public:Public,Root:RootDeviceType}' --output table
aws ec2 describe-image-attribute --image-id "$AMI_ID" --attribute launchPermission
```

If a waiter times out, inspect the image status rather than creating duplicate images. Check that the image is available, owned by your account, x86_64 for t3.micro, EBS-backed, and not public or shared with unintended accounts. Encryption and KMS permissions must permit the intended launch. AMI IDs are region-specific; copying an image to another region creates a different ID.

## 12. Test a fresh instance from the AMI

Use the EC2 console to launch a temporary instance from your personal AMI in an existing authorized lab VPC and subnet with appropriate routing. Do not modify or delete the default VPC. If no suitable lab network exists, obtain instructor approval for a test network or defer the fresh-instance test until Gate 14; record the gate as provisionally complete.

Select t3.micro for the x86_64 baseline, your approved key pair, a security group restricted to your public IPv4 /32 for SSH and optionally port 8000, and IMDSv2 required. Do not attach an administrator IAM role. Do not add user data that manually starts the bank; the image must prove automatic startup.

Connect and run:

```bash
systemctl is-active balerica-bank.service
curl -fsS http://127.0.0.1:8000/status
curl -fsS http://127.0.0.1:8000/accounts/100001
```

Confirm the instance is new and uses your image. On the workstation, substitute its ID:

```bash
read -r -p 'Enter temporary test instance ID: ' TEST_INSTANCE_ID
aws ec2 describe-instances --instance-ids "$TEST_INSTANCE_ID" --query 'Reservations[0].Instances[0].{Instance:InstanceId,AMI:ImageId,VPC:VpcId,Subnet:SubnetId,State:State.Name}' --output table
```

Compare the returned AMI ID to your recorded image. Verify the application works without starting it manually. Terminate only the verified disposable test instance through the console after checking its ID and attached volumes. Confirm termination and review any retained EBS volumes. Preserve the AMI and snapshots for later gates. The original builder may remain stopped if no longer needed; stopped EBS volumes still incur storage charges.

## 13. The single student configuration file

In Gate 05 we will establish the full Terraform project. In Gate 06 you will edit only `terraform.tfvars`. Record your AMI ID now for that file. The following is an excerpt, not the complete configuration:

```hcl
aws_region          = "us-east-1"
expected_account_id = "123456789012" # replace with authorized account
balerica_ami_id     = "ami-REPLACE-ME" # replace with YOUR available AMI
instance_type       = "t3.micro"
application_port    = 8000
```

Do not copy the instructor's AMI ID or another student's ID. Do not enter a snapshot ID (`snap-...`), instance ID (`i-...`), AMI name or public IP address in `balerica_ami_id`. Do not commit credentials. The real student-specific tfvars must be preserved securely even when excluded from Git.

## 14. How Terraform will consume the image

Preview only; do not run this excerpt as a standalone configuration.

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
}

resource "aws_instance" "balerica_bank" {
  ami                    = data.aws_ami.balerica.id
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public[var.availability_zones[0]].id
  vpc_security_group_ids = [aws_security_group.balerica_app.id]
}
```

The data source looks up an existing image. The resource creates an instance. The subnet reference selects the custom Balerica VPC through the Terraform-managed subnet. The AMI does not select the VPC. The complete resource will be implemented in Gate 12, including key pair, public IP, IMDSv2 and routing dependencies.

## 15. Why this matters for Auto Scaling

```mermaid
flowchart LR
 A[Personal AMI] --> B[Launch template in future lab]
 B --> C[EC2 instance A]
 B --> D[EC2 instance B]
 B --> E[EC2 instance C]
```

Each new instance receives an independent copy of the image's disk contents. This is precisely why SQLite is not our final shared banking database. Independent copies of a balance can diverge. Lab 5 will move authoritative banking data to Aurora; subsequent labs will automate connection and scaling. Never treat cloned SQLite databases as a distributed ledger.

## 16. Lifecycle and cost discipline

Creating an AMI creates or references EBS snapshots. Snapshots and retained volumes can incur charges even when no EC2 instance is running. Running test instances and public IPv4 addresses can also incur charges. Check Billing and EC2 inventory. Do not assume free-tier eligibility.

The personal AMI is external to the application Terraform state. `terraform destroy` will not deregister it or automatically delete its backing snapshots. Retain it through the Terraform and future labs. Later, authorized image retirement requires checking launch templates, ASGs, other AMIs and snapshot dependencies before deregistration and snapshot cleanup. Do not delete an image that active deployment or replacement processes depend on.

## 17. Troubleshooting

| Symptom | Investigation |
|---|---|
| AMI pending | Inspect image and snapshot status; wait rather than duplicate |
| AMI not found | Check region, account, exact ID and image availability |
| Architecture mismatch | Match image architecture to instance type |
| Access denied | Verify approved identity, IAM and KMS permissions |
| SSH fails | Check key provisioning, routing, public IP, security group and OS user |
| Service fails at boot | Inspect journal, executable path, permissions and dependencies |
| Port 8000 already in use | Identify existing listener; avoid starting two servers |
| Local curl works, remote fails | Check binding, route, security group, NACL and client IP |
| Account lookup fails | Check COBOL executable, data paths and SQLite permissions |
| New instance contains secrets | Isolate it, notify instructor, rotate exposed credentials and rebuild cleanly |

## 18. Student exercises

1. Explain the difference between an AMI and an EC2 instance.
2. Does an AMI preserve running Uvicorn processes?
3. Which systemd command enables startup at boot?
4. Why do we stop writes before capturing SQLite?
5. Can a us-east-1 AMI ID be used unchanged in us-west-2?
6. Why does an x86_64 AMI not launch on an ARM-only instance type?
7. Does an AMI determine the target VPC?
8. Why use `owners = ["self"]` in our data source?
9. What happens to the AMI after Terraform destroys the bank instance?
10. Why must credentials not be included in the image?
11. Why is a fresh-instance test stronger evidence than a source reboot alone?
12. Why will three instances cloned from this image not share a single SQLite balance?

### Instructor answer key

1. Image is a launch template for disk contents and metadata; instance is a running VM (or stopped VM resource).
2. No; configure startup separately.
3. `systemctl enable` (or `enable --now` to also start immediately).
4. To avoid capturing inconsistent application data during active writes.
5. No; copy to the destination region and use its new ID.
6. Machine code and OS architecture must match supported hardware.
7. No; launch-time subnet selection determines VPC membership.
8. To restrict lookup to the student's owned images.
9. It remains because it is not managed by the application resource configuration.
10. Every clone could expose them; use approved runtime identity and secret retrieval.
11. It tests image contents, new-instance initialization and service startup independently.
12. Each instance has its own EBS volume and local database; Aurora will provide shared authoritative persistence.

## 19. Gate completion and evidence

- [ ] Verified authorized AWS account and region.
- [ ] Verified working bank and correct CPU architecture.
- [ ] Completed image sanitization review.
- [ ] Enabled automatic startup and passed reboot test.
- [ ] Created private personal AMI and verified Available status.
- [ ] Tested fresh instance and verified AMI ID, or recorded instructor-approved deferral to Gate 14.
- [ ] Recorded personal AMI ID for terraform.tfvars.
- [ ] Removed temporary test resources and reviewed remaining costs.
- [ ] Submitted `gate04_answers.md` and redacted evidence of image availability and service/API validation to the approved repository.

Do not upload state, credentials, private keys, full sensitive logs or unredacted account information. Keep the actual AMI ID in approved student configuration. Do not destroy the source or image until authorized.

## 20. Official reading

- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html
- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/creating-an-ami-ebs.html
- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/deregister-ami.html
- https://developer.hashicorp.com/terraform/language/data-sources

**Next: Gate 05 — Terraform Project Structure and HCL.**
