# SEIR Foundations — Module 1
## Special Lab 4A — Gate 03: Terraform Installation and AWS Authentication

**Prerequisites:** Gates 01–02 and Lab 4.  
**Estimated duration:** 60–90 minutes.  
**Region:** us-east-1.  
**Minimum Terraform version:** 1.10 (native S3 state locking in later gates).

> This gate creates no AWS infrastructure. Do not run apply or destroy. Use your own authorized training account, never an employer's production account.

## 1. Learning objectives

- Install Terraform and AWS CLI v2 and understand their separate responsibilities.
- Understand PATH, executable architecture, providers and credential discovery.
- Authenticate with temporary credentials and verify the actual AWS account and principal.
- Initialize an isolated practice project, install the AWS provider and perform a read-only AWS lookup.
- Understand the provider dependency lock file and preserve configuration.

## 2. What are we installing?

| Component | Responsibility |
|---|---|
| Terraform CLI | Parses HCL, builds dependency graphs, plans and coordinates operations |
| AWS provider | Plugin that translates resource operations into AWS API requests |
| AWS CLI v2 | Independent command-line client for AWS APIs and identity verification |
| AWS credentials | Establish the identity used to sign AWS requests |
| IAM policies | Determine which requests that identity is authorized to make |
| Git | Preserves source configuration and its history |

Terraform does not run AWS CLI commands to create ordinary AWS provider resources. The provider uses AWS SDK/API operations. The CLI is our independent diagnostic instrument.

```mermaid
flowchart TD
    H[HCL configuration] --> T[Terraform Core]
    T --> P[AWS provider]
    P --> A[AWS APIs]
    C[AWS CLI] --> A
    I[Authorized AWS credentials] --> P
    I --> C
```

## 3. Choose ONE installation environment

Do not install every operating system below. Select the environment in which you will run the lab. Do not mix Windows and WSL binaries or credential directories without understanding the distinction.

### macOS

With Homebrew already installed:

```bash
brew tap hashicorp/tap
brew install hashicorp/tap/terraform
brew install awscli
```

If already installed, inspect versions first; upgrade only when necessary and authorized. Apple Silicon uses ARM64 binaries, Intel Macs use AMD64 binaries.

### Windows (PowerShell)

Using WinGet:

```powershell
winget install --id Hashicorp.Terraform --exact
winget install --id Amazon.AWSCLI --exact
```

Open a new PowerShell terminal after installation. If WinGet cannot locate the packages, use the official installers linked in Section 18. Do not download executables from random repositories.

### Ubuntu (Bash)

Use the official HashiCorp APT repository. These commands require administrative access on your own lab machine.

```bash
sudo apt-get update
sudo apt-get install -y gnupg curl unzip ca-certificates
curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com ${VERSION_CODENAME} main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt-get update
sudo apt-get install -y terraform
```

For AWS CLI v2, select the installer matching your architecture:

```bash
case "$(uname -m)" in
  x86_64) AWS_ARCH=x86_64 ;;
  aarch64) AWS_ARCH=aarch64 ;;
  *) echo 'Unsupported architecture'; exit 1 ;;
esac
curl -fL "https://awscli.amazonaws.com/awscli-exe-linux-${AWS_ARCH}.zip" -o awscliv2.zip
unzip awscliv2.zip
sudo ./aws/install
```

Use a fresh download directory. If AWS CLI v2 is already installed, use the official update procedure instead. Consult AWS's signature verification instructions before installing downloaded software.

### Amazon Linux 2023 (Bash)

Check `aws --version` first; AWS CLI v2 is normally included in standard AL2023 images. For Terraform, use the official Linux binary installation method below rather than assuming an RPM repository for another distribution is compatible.

### AWS CloudShell

CloudShell normally supplies AWS CLI and temporary credentials for the signed-in console identity. Check `terraform version` first. If Terraform is missing or too old, install the official binary into your home directory using the following method. Home directory persistence is region-specific and is not a substitute for Git or remote state. Do not put permanent access keys into CloudShell.

### Official Linux binary method (AL2023 / CloudShell / Ubuntu alternative)

Open https://developer.hashicorp.com/terraform/install and choose an instructor-approved stable version at least 1.10. Download the matching Linux ZIP and verify its checksum against the authenticated release checksum file; follow HashiCorp's signature verification instructions. Do not substitute a checksum from an unrelated release.

After downloading and verifying the ZIP, from its download directory:

```bash
mkdir -p "$HOME/.local/bin"
unzip terraform_*_linux_*.zip -d "$HOME/.local/bin"
export PATH="$HOME/.local/bin:$PATH"
terraform version
```

Use a directory containing only the selected ZIP and do not overwrite another installed binary without checking its version. Persist the PATH setting in your shell startup file if needed. `~/.bashrc` is common for Bash; `~/.zshrc` for Zsh.

## 4. Verify executables and PATH

Bash/Zsh:

```bash
command -v terraform
command -v aws
terraform version
aws --version
git --version
```

PowerShell:

```powershell
Get-Command terraform
Get-Command aws
terraform version
aws --version
git --version
```

PATH is the ordered list of directories the shell searches for executable programs. Installing a binary does not guarantee the shell can locate it. Multiple installations can cause the wrong version to run. On Unix, `type -a terraform` can reveal multiple candidates. On Windows, use `Get-Command terraform -All`.

**Checkpoint:** Terraform >= 1.10 and AWS CLI v2. If Git is missing, install it from https://git-scm.com/downloads before the source-control exercises.

## 5. Authentication versus authorization

Authentication answers: who are you? Authorization answers: what may you do?

An IAM user or assumed role can have valid credentials and still receive AccessDenied. Never respond by granting AdministratorAccess without authorization. Never use root credentials for this class.

Prefer temporary credentials: IAM Identity Center, an approved assumed role, CloudShell's supplied credentials, or an EC2 instance role. Temporary credentials include a session token and expire. Do not put credentials into `.tf`, `.tfvars`, backend configuration, Git, screenshots or AI prompts.

## 6. Select your authentication method

### A. IAM Identity Center (recommended for configured organizations)

```bash
aws configure sso --profile seir-lab
aws sso login --profile seir-lab
aws sts get-caller-identity --profile seir-lab
```

Use the start URL, SSO region, account and permission set supplied by your administrator. The SSO region is not necessarily the deployment region. Do not invent these values. Choose us-east-1 as the default client region for this lab.

Bash/Zsh:

```bash
export AWS_PROFILE=seir-lab
export AWS_REGION=us-east-1
export AWS_DEFAULT_REGION=us-east-1
```

PowerShell:

```powershell
$env:AWS_PROFILE = 'seir-lab'
$env:AWS_REGION = 'us-east-1'
$env:AWS_DEFAULT_REGION = 'us-east-1'
```

### B. CloudShell or authorized EC2 instance role

Use the supplied credentials. Do not configure static credentials to override them. Run the identity checks in Section 7. If on EC2, the attached role must have the approved lab permissions; the role is not automatically privileged merely because it is attached to an instance.

### C. Existing authorized lab profile

Use an existing named profile provided by the instructor or administrator. Set AWS_PROFILE as above using its actual name. If your lab requires an IAM user access key, follow the instructor's approved credential provisioning procedure and use `aws configure --profile seir-lab` locally; never paste keys into a shared terminal or document. Long-lived keys are a fallback, not the enterprise default. Temporary session credentials require their session token as well.

## 7. Verify account and region — mandatory before every deployment

```bash
aws sts get-caller-identity
aws configure list
aws ec2 describe-availability-zones --region us-east-1 --query 'AvailabilityZones[].{Zone:ZoneName,State:State}' --output table
```

Example identity (fictional):

```json
{
  "UserId": "EXAMPLE",
  "Account": "123456789012",
  "Arn": "arn:aws:sts::123456789012:assumed-role/SEIR-Lab/Student"
}
```

Account identifies the AWS account. ARN identifies the calling principal. An assumed-role ARN is normal when using temporary credentials. Compare the account with your independently confirmed training account. A successful STS response does not prove that you have permission to create VPCs, EC2 instances or S3 buckets.

The AZ query verifies a read-only EC2 operation. Confirm us-east-1a/b/c are available to your account; AZ letters can map to different physical zones across accounts.

`aws configure list` shows credential and region sources (with key values masked). Do not publish unredacted account IDs, principal names or credential information in public submissions.

## 8. Credential discovery and precedence

The AWS CLI, AWS provider and S3 backend each resolve credentials through supported credential mechanisms. They can use environment variables, shared profiles, SSO sessions and role credentials. Their exact precedence can differ. Explicit provider/backend settings can also select different identities.

A stale environment credential can override the profile you intended to use. Inspect variable names without printing their values:

```bash
compgen -e | grep '^AWS_' || true
```

PowerShell equivalent:

```powershell
Get-ChildItem Env:AWS_* | Select-Object -ExpandProperty Name
```

The first command requires Bash. Never run `env` or print all environment values for a screenshot. If unexpected credentials exist, consult your instructor before removing them; do not remove CloudShell's supplied session credentials. Open a clean terminal and authenticate using the approved method when appropriate.

## 9. Create an isolated provider smoke-test directory

This is NOT the final Balerica Terraform project. Keep it separate so that we do not accidentally initialize the future application with a local backend.

```bash
mkdir gate03-provider-check
cd gate03-provider-check
```

Create the following files using your editor. Do not copy these into an existing Terraform project.

### versions.tf

```hcl
terraform {
  required_version = ">= 1.10.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
```

`required_version` constrains Terraform Core. `source` identifies the provider in the registry. `~> 6.0` allows AWS provider 6.x releases but excludes 7.x. The dependency lock file records the selected version and checksums.

### provider.tf

```hcl
variable "aws_region" {
  type = string
}

variable "expected_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.expected_account_id))
    error_message = "Enter your authorized 12-digit training account ID."
  }
}

provider "aws" {
  region              = var.aws_region
  allowed_account_ids = [var.expected_account_id]
}

data "aws_caller_identity" "current" {}

output "verified_account_id" {
  value = data.aws_caller_identity.current.account_id
}
```

`allowed_account_ids` is a safety guard: the AWS provider should refuse to operate against an unexpected account. It does not restrict the identity's permissions outside this provider, nor does it configure the future S3 backend.

### terraform.tfvars

```hcl
aws_region          = "us-east-1"
expected_account_id = "REPLACE-ME"
```

Replace the placeholder with your independently confirmed training account ID. This is the only student-editable configuration file in this exercise. An account ID is not a password, but it is still environment metadata that should not be published unnecessarily.

### .gitignore

```gitignore
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
terraform.tfvars
*.auto.tfvars
backend.hcl
.env
*.pem
crash.log
crash.*.log
```

Do not ignore `.terraform.lock.hcl`. Preserve it in source control.

## 10. Initialize the provider

```bash
terraform init -backend=false
```

This downloads the provider and creates `.terraform.lock.hcl`. `-backend=false` skips backend initialization for this isolated exercise; it is not a way to bypass a production backend. Gate 08 will initialize the actual S3 backend.

Expected messages include provider installation and successful initialization. Exact versions and wording vary. Internet access to the Terraform registry and release hosts is required unless your organization supplies an approved provider mirror.

## 11. Format and validate

```bash
terraform fmt
terraform fmt -check
terraform validate
terraform providers
```

`fmt` rewrites formatting, not the intended infrastructure. `validate` checks syntax and internal consistency, not whether your AWS credentials work or whether an application will start. `providers` displays provider requirements. Review any changes before committing them.

## 12. Perform a read-only Terraform plan

```bash
terraform plan
```

This configuration contains only a data source and an output, no managed resource blocks. Terraform should read the caller identity and propose an output value, with no AWS resources to add, change or destroy. It may show a change to outputs. Do not apply it; we do not need to persist this exercise's state.

Compare the planned account ID with `aws sts get-caller-identity`. If they differ, stop. If Terraform reports a backend initialization requirement, verify you are in the isolated practice directory and that it contains only the files above; do not bypass a backend in an existing project.

The AWS provider's read-only calls are still API operations. Do not confuse a plan with an offline syntax check.

## 13. Understand the files Terraform generated

| File | Meaning | Policy |
|---|---|---|
| `.terraform/` | Downloaded plugins and working metadata | Regenerable in an authorized clean working copy; never commit |
| `.terraform.lock.hcl` | Provider version selections and checksums | Preserve and commit; upgrades are reviewed changes |
| `*.tf` | Infrastructure source configuration | Preserve and commit |
| `terraform.tfvars` | Environment-specific input values | Preserve securely; do not publish actual values |
| `terraform.tfstate` | Managed resource mapping, if created | Never manually delete or edit authoritative state |
| `backend.hcl` | Backend configuration, generated in Gate 08 | Preserve or regenerate through approved procedure |

This smoke test does not intentionally write managed state. The application project will use S3 remote state with versioning and native locking.

> SITH WARNING: `.terraform.lock.hcl` is not the S3 state lock. Deleting either lock file is not a troubleshooting strategy. Unauthorized deletion of authoritative state or source configuration is a critical incident and may result in immediate termination under employer policy. A disposable, verified working copy is not the same as authoritative configuration. Preserve uncommitted work before any cleanup.

## 14. Basic command reference

| Command | Purpose |
|---|---|
| `terraform version` | Identify the installed CLI version |
| `terraform init` | Initialize backend, modules and providers |
| `terraform fmt` | Standardize formatting |
| `terraform validate` | Check configuration consistency |
| `terraform providers` | Inspect provider requirements |
| `terraform plan` | Preview proposed changes and read relevant infrastructure |
| `terraform apply` | Execute infrastructure changes; prohibited in this gate |
| `terraform destroy` | Remove managed infrastructure; prohibited in this gate |
| `aws sts get-caller-identity` | Verify AWS principal and account |
| `aws sso login --profile seir-lab` | Obtain or renew an approved SSO session |

## 15. Troubleshooting

| Symptom | Investigation |
|---|---|
| terraform not found | Verify PATH and executable installation; open a new terminal |
| exec format error | Verify AMD64 versus ARM64 and OS compatibility |
| Unsupported Terraform version | Install an approved compatible version |
| Unable to locate credentials | Verify the intended profile, SSO login or instance role |
| ExpiredToken | Renew the authorized temporary session |
| AccessDenied | Verify identity and required permission; escalate rather than broaden IAM blindly |
| Wrong AWS account | Stop; correct the credential source, not the expected-account guard |
| Provider download fails | Check network, DNS, proxy and approved registry/mirror access |
| Lock file mismatch | Review version constraints and committed lock file; do not delete it blindly |
| Backend initialization error | Verify working directory and backend configuration; escalate if existing state is involved |
| Invalid region | Check provider variable and CLI region; this lab uses us-east-1 |

Do not disable TLS verification, state locking or account guards to make an error disappear. Capture the error, sanitize sensitive details, and ask the instructor for help.

## 16. Student exercises

1. Explain why installing AWS CLI does not install the AWS Terraform provider.
2. Explain why valid credentials do not guarantee permission to create a VPC.
3. Identify your operating system and CPU architecture.
4. Explain PATH and how to detect two Terraform installations.
5. Explain why the SSO region may differ from the deployment region.
6. Identify the difference between the account ID and caller ARN.
7. Explain why an independently verified account guard matters.
8. Explain the difference between init, validate and plan.
9. Explain why the smoke test has no managed AWS resources.
10. Explain the purpose of `.terraform.lock.hcl` and why it belongs in Git.
11. Describe the correct response to an expired SSO session.
12. Explain why credentials must not be embedded in HCL or an AMI.

### Instructor answer key

1. CLI and provider are separate programs; the provider is installed by Terraform init.
2. Authentication establishes identity; IAM authorization evaluates the requested action.
3. Answers depend on the student's machine; verify with OS information and architecture commands.
4. PATH orders executable search directories; inspect all matching executable locations.
5. Identity Center is hosted in its configured region; resources can be deployed in another region.
6. Account ID identifies the account; ARN identifies the principal or role session.
7. It prevents unintended provider operations in an unexpected account; it must not be populated blindly from an unverified session.
8. Init prepares dependencies/backend, validate checks configuration, plan previews changes and can read APIs.
9. A data source reads information; there are no resource blocks.
10. It records provider selections and checksums for reproducibility.
11. Renew the approved SSO login and verify identity again.
12. Secrets can leak through Git, image copies, logs, plans or state; use approved credential mechanisms.

## 17. Gate completion criteria

- [ ] Terraform >= 1.10 and AWS CLI v2 verified.
- [ ] Correct authorized training account and principal verified.
- [ ] us-east-1 AZ availability checked.
- [ ] Provider initialization successful.
- [ ] Formatting and validation successful.
- [ ] Read-only plan shows the expected account and no managed resource changes.
- [ ] `.terraform.lock.hcl` preserved.
- [ ] Submit `gate03_answers.md`, sanitized evidence and smoke-test source files with a placeholder `terraform.tfvars.example` to the approved Git repository.
- [ ] No credentials, state, actual tfvars or saved plans committed.

Do not deploy anything yet. Chewbacca is watching.

## 18. Official reading material

- [Install Terraform](https://developer.hashicorp.com/terraform/install)
- [Terraform CLI init](https://developer.hashicorp.com/terraform/cli/commands/init)
- [Dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock)
- [AWS provider documentation](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Install AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- [Configure IAM Identity Center for AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html)
- [AWS STS get-caller-identity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
- [Terraform S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)

**Next:** Gate 04 — Personal Balerica Bank AMI Preparation.
