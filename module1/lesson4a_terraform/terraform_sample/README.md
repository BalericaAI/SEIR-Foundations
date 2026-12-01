# Terraform Sample — Module 1, Lab 4A

Ready-to-use Terraform files for Special Lab 4A: Terraform Foundations.
Copy or clone this directory and work through it alongside the gate instructions.
You should not need to copy code from lesson text — everything deployable is here.

---

## Folder Structure

```
terraform_sample/
├── README.md                        ← this file
├── main-project/                    ← the full Balerica Bank Terraform project
│   ├── .gitignore
│   ├── versions.tf                  ← Gates 05, 02-03
│   ├── provider.tf                  ← Gates 05, 02
│   ├── backend.tf                   ← Gates 05, 08
│   ├── variables.tf                 ← Gates 05 (declarations), 06 (validation)
│   ├── terraform.tfvars.example     ← Gates 05-06  ← COPY → terraform.tfvars
│   ├── locals.tf                    ← Gate 06
│   ├── vpc.tf                       ← Gate 10
│   ├── subnets.tf                   ← Gate 10
│   ├── routing.tf                   ← Gate 11
│   ├── security_groups.tf           ← Gate 12
│   ├── ec2.tf                       ← Gate 12 (tag exercise in Gate 13)
│   ├── outputs.tf                   ← Gates 10, 11, 12 (combined)
│   ├── bootstrap_state.sh           ← Gate 08 — run ONCE to create S3 backend
│   ├── generate_backend_policy.py   ← Gate 09 — generate runtime IAM policy
│   ├── check_gate13_plan.py         ← Gate 13 — tag-change plan guard
│   ├── check_gate14.py              ← Gate 14 — application HTTP validator
│   ├── check_gate15_plan.py         ← Gate 15 — drift reconciliation plan guard
│   └── check_gate16_plan.py         ← Gate 16 — destruction plan guard
└── exercises/
    ├── gate03-provider-check/       ← Gate 03 isolated smoke test
    │   ├── versions.tf
    │   ├── provider.tf
    │   ├── terraform.tfvars.example
    │   └── .gitignore
    └── gate06-variable-check/       ← Gate 06 isolated CIDR preview exercise
        ├── variables.tf
        ├── locals.tf
        ├── outputs.tf
        ├── terraform.tfvars.example
        └── .gitignore
```

---

## File-to-Gate Map

| File | Gates |
|------|-------|
| `main-project/versions.tf` | 02, 03, 05 |
| `main-project/provider.tf` | 02, 05 |
| `main-project/backend.tf` | 05, 08 |
| `main-project/variables.tf` | 05 (skeleton), 06 (final with validation) |
| `main-project/terraform.tfvars.example` | 05, 06 |
| `main-project/locals.tf` | 06 |
| `main-project/vpc.tf` | 10 |
| `main-project/subnets.tf` | 10 |
| `main-project/routing.tf` | 11 |
| `main-project/security_groups.tf` | 12 |
| `main-project/ec2.tf` | 12 (tag exercise: 13) |
| `main-project/outputs.tf` | 10, 11, 12 |
| `main-project/bootstrap_state.sh` | 08 |
| `main-project/generate_backend_policy.py` | 09 |
| `main-project/check_gate13_plan.py` | 13 |
| `main-project/check_gate14.py` | 14 |
| `main-project/check_gate15_plan.py` | 15 |
| `main-project/check_gate16_plan.py` | 16 |
| `exercises/gate03-provider-check/` | 03 |
| `exercises/gate06-variable-check/` | 06 |

---

## Quick Start

### Prerequisites (complete Gate 03 before these steps)

- Terraform >= 1.10
- AWS CLI v2
- Python 3 with `python-hcl2>=7,<8` (needed by `bootstrap_state.sh` only)
- Git
- Authorized AWS identity in your dedicated training account

### 1 — Copy and configure your inputs (Gates 05–06)

```bash
cd main-project
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars — replace ALL REPLACE-ME placeholders:
#   expected_account_id  → your 12-digit AWS training account ID
#   balerica_ami_id      → your personal AMI from Gate 04 (ami-xxxxxxxxx)
#   key_name             → your existing EC2 key pair name in us-east-1
#   allowed_client_cidr  → your actual public IPv4 /32 (e.g. 1.2.3.4/32)
#   student_name         → your name or identifier
```

> **Never commit `terraform.tfvars`.** It is excluded by `.gitignore`.

### 2 — Structural validation, no backend (Gates 05–07)

```bash
terraform fmt
terraform init -backend=false
terraform validate
terraform providers
```

Expected: `Success! The configuration is valid.`

### 3 — Bootstrap the S3 remote backend (Gate 08, run ONCE)

```bash
# Install HCL parser in a virtual environment
python3 -m venv .bootstrap-venv
source .bootstrap-venv/bin/activate
pip install 'python-hcl2>=7,<8'

# Review and run the bootstrap script
bash -n bootstrap_state.sh      # syntax check
chmod 700 bootstrap_state.sh
./bootstrap_state.sh            # creates S3 bucket and generates backend.hcl
```

### 4 — Initialize the real backend (Gate 08)

```bash
terraform init -backend-config=backend.hcl
terraform workspace show        # must be: default
terraform validate
```

### 5 — Deploy the network (Gates 10–11)

```bash
# Gate 10: VPC + 9 subnets (10 resources)
terraform plan -lock-timeout=30s -out=gate10.tfplan
terraform show gate10.tfplan    # review: 10 to add, 0 to change, 0 to destroy
terraform apply -lock-timeout=30s gate10.tfplan

# Gate 11: IGW + route tables + associations (14 more resources)
terraform plan -lock-timeout=30s -out=gate11.tfplan
terraform show gate11.tfplan    # review: 14 to add, 0 to change, 0 to destroy
terraform apply -lock-timeout=30s gate11.tfplan
```

### 6 — Deploy the application (Gate 12)

Ensure your personal AMI is in `terraform.tfvars` and passes `validate`.

```bash
terraform plan -lock-timeout=30s -out=gate12.tfplan
terraform show gate12.tfplan    # review: 5 to add, 0 to change, 0 to destroy
terraform apply -lock-timeout=30s gate12.tfplan
terraform output
```

### 7 — Validate the application (Gate 14)

```bash
APP_URL=$(terraform output -raw application_url)
python3 check_gate14.py "$APP_URL"
```

### 8 — Authorized teardown (Gate 16)

```bash
# Capture outputs BEFORE destroying
mkdir -p gate16-evidence
terraform output -json > gate16-evidence/outputs-before.json

# Generate, review and check the destruction plan
terraform plan -destroy -out=gate16-evidence/gate16-destroy.tfplan
python3 check_gate16_plan.py gate16-evidence/gate16-destroy.tfplan \
                              gate16-evidence/outputs-before.json

# Apply only after instructor approval
terraform apply gate16-evidence/gate16-destroy.tfplan
```

---

## Gate 03 Smoke Test

Before starting the main project, verify your Terraform installation and
AWS credentials using the isolated practice project:

```bash
cd exercises/gate03-provider-check
cp terraform.tfvars.example terraform.tfvars
# Edit: set expected_account_id to your authorized 12-digit AWS account ID

terraform init -backend=false
terraform fmt -check
terraform validate
terraform plan          # expect: no managed resource changes, one output change
```

Compare the planned `verified_account_id` with `aws sts get-caller-identity`.

---

## Gate 06 CIDR Preview Exercise

Preview your nine subnet CIDRs before deploying:

```bash
cd exercises/gate06-variable-check
cp terraform.tfvars.example terraform.tfvars
# Edit: set your actual values (or keep the defaults to preview 10.20.x.x)

terraform init
terraform validate
terraform plan -input=false     # review network_preview output
terraform console               # then: local.vpc_cidr, local.public_subnets, exit
```

**Do not apply this exercise project.** It has no backend and creates no AWS resources.

---

## Important Rules (from the gates)

- **Never commit** `terraform.tfvars`, `backend.hcl`, `*.tfstate`, `*.tfplan`, `*.pem`, or `.terraform/`.
- **Always commit** `terraform.tfvars.example`, `.terraform.lock.hcl`, and all `.tf` files.
- **Never delete** the S3 state bucket or state files. See Gates 07 and 09.
- **Never apply** without reviewing the saved plan first. Use `-out=` and `terraform show`.
- **Never use** `-auto-approve`, `-lock=false`, or `-refresh=false`.
- State is an operational record. Deleting it does not delete AWS resources.

---

## Resource Count by Gate

| After gate | Managed resources | Action |
|-----------|-------------------|--------|
| Gate 10   | 10 (1 VPC + 9 subnets) | `terraform apply gate10.tfplan` |
| Gate 11   | 24 (+14: IGW, 3 RTs, 1 route, 9 associations) | `terraform apply gate11.tfplan` |
| Gate 12   | 29 (+5: SG, 3 rules, 1 EC2) | `terraform apply gate12.tfplan` |
| Gate 16   | 0 (teardown) | `terraform apply gate16-destroy.tfplan` |
