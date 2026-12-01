# SEIR Foundations — Module 1 | Special Lab 4A
## Gate 08 — S3 Remote Backend Bootstrap

**Duration:** 75–100 minutes. **Prerequisites:** Gates 01–07, Bash, AWS CLI v2, Terraform >= 1.10, Python 3 and an approved personal AWS lab account. This gate creates an S3 bucket, not the application VPC. S3 requests and storage may incur charges.

## 1. Objectives

- Explain the bootstrap problem and separate backend and provider authentication.
- Read the existing student configuration without executing it as shell code.
- Provision a private, encrypted, versioned S3 backend outside the application lifecycle.
- Generate backend configuration, initialize Terraform and verify the result.
- Distinguish a missing state object on a new project from unexpected state loss.

## 2. The bootstrap problem

Terraform cannot initialize an S3 backend whose bucket does not exist. Putting the bucket resource in the same root module does not solve this circular dependency. Initialization precedes planning and applying resources. In this lab Bash and AWS CLI establish the backend; later Terraform manages the application. Enterprise teams may instead use a separately managed infrastructure stack or centrally provisioned backend.

```mermaid
flowchart TD
 A[terraform.tfvars] --> B[bootstrap_state.sh]
 B --> C[AWS STS identity check]
 C --> D[Private S3 bucket]
 B --> E[Generated backend.hcl]
 E --> F[terraform init]
 D --> F
 F --> G[Later application plan and apply]
 G --> D
```

Destroying the application must not destroy its operational records. The backend is not a resource in the application root module.

## 3. The single input file

Continue using the Gate 06 variables. Do not replace your existing file with this excerpt.

```hcl
aws_region          = "us-east-1"
expected_account_id = "123456789012" # Replace with authorized account
state_bucket_prefix = "seir-balerica-tfstate"
state_key           = "module1/lab4a/terraform.tfstate"
```

The bucket name is derived as `PREFIX-ACCOUNT-REGION`. For example `seir-balerica-tfstate-123456789012-us-east-1`. S3 bucket names are globally unique within an AWS partition; this convention reduces collisions but does not guarantee availability. The fixed key is safe only when each student has a dedicated account or separately approved unique bucket prefix. Never share this bucket/key combination between independent deployments. The script checks ownership but cannot prove that a bucket belongs to this particular project. Existing buckets require explicit review.

## 4. Backend versus provider

The existing `provider.tf` uses `allowed_account_ids`. The S3 backend is a separate Terraform subsystem and cannot reference `var.aws_region` or other normal input variables. It is initialized before ordinary input evaluation. We use partial configuration in `backend.tf` and generate a separate file for initialization. The backend also receives an account guard.

```hcl
# backend.tf (already introduced in Gate 05)
terraform {
  backend "s3" {}
}
```

Do not add a second backend block. Do not put credentials in either file. Use the same approved credential chain as Gate 03. Run in the project directory and do not introduce AWS profile or Terraform variable overrides. Verify that the AWS CLI and Terraform resolve the same identity.

## 5. Prepare the environment

```bash
pwd
terraform version
aws --version
python3 --version
aws sts get-caller-identity
```

Use Bash on Linux, macOS, WSL or CloudShell with the prerequisites installed. Use an approved Python environment to install the HCL parser; do not install into a system-managed Python environment with sudo.

```bash
python3 -m venv .bootstrap-venv
source .bootstrap-venv/bin/activate
python3 -m pip install 'python-hcl2>=7,<8'
python3 -c 'import hcl2; print("HCL parser ready")'
```

This is a lab dependency range, not a fully reproducible production dependency lock. Enterprise teams should use reviewed, pinned packages and hashes. Add `.bootstrap-venv/` to `.gitignore`. Never `source terraform.tfvars` or parse arbitrary HCL with shell evaluation.

## 6. Preflight and bootstrap script

Create `bootstrap_state.sh` in the project root. This script intentionally refuses to adopt or modify an existing bucket. If a prior attempt partially succeeded, stop and follow section 10; do not delete the bucket to retry. The script requires a fresh backend and no local state or existing backend configuration. It does not migrate state.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
export AWS_PAGER=""
trap 'echo "Bootstrap stopped. Inspect any partially created bucket; do not delete it." >&2' ERR

for cmd in aws python3 terraform; do
  command -v "$cmd" >/dev/null || { echo "Missing $cmd" >&2; exit 1; }
done
[[ -f terraform.tfvars && -f backend.tf ]] || { echo "Wrong project directory" >&2; exit 1; }
for f in backend.hcl terraform.tfstate terraform.tfstate.backup terraform.tfstate.d; do
  [[ ! -e "$f" ]] || { echo "Existing $f: stop and review" >&2; exit 1; }
done
# Reject environment/CLI overrides that could alter the approved configuration.
if env | grep -qE '^(TF_VAR_|TF_CLI_ARGS|TF_WORKSPACE=|TF_DATA_DIR=|AWS_ENDPOINT_URL)'; then
  echo "Unexpected environment override; review before continuing" >&2
  exit 1
fi
if compgen -G '*.auto.tfvars' >/dev/null || compgen -G '*.auto.tfvars.json' >/dev/null || [[ -e terraform.tfvars.json ]]; then
  echo "Unexpected variable file; stop" >&2; exit 1
fi

values=$(python3 - <<'PY'
import hcl2, re
with open('terraform.tfvars', encoding='utf-8') as f:
    d = hcl2.load(f)
checks = {
    'aws_region': r'us-east-1',
    'expected_account_id': r'[0-9]{12}',
    'state_bucket_prefix': r'[a-z][a-z0-9-]{1,38}[a-z0-9]',
    'state_key': r'module1/lab4a/terraform\.tfstate',
}
for k, pattern in checks.items():
    v = d.get(k)
    if not isinstance(v, str) or not re.fullmatch(pattern, v):
        raise SystemExit(f'Invalid bootstrap input: {k}')
    print(v)
PY
)
{ read -r REGION; read -r ACCOUNT; read -r PREFIX; read -r KEY; } <<< "$values"
ACTUAL=$(aws sts get-caller-identity --query Account --output text --region "$REGION")
[[ "$ACTUAL" == "$ACCOUNT" ]] || { echo "AWS account mismatch" >&2; exit 1; }
BUCKET="${PREFIX}-${ACCOUNT}-${REGION}"
[[ ${#BUCKET} -le 63 ]] || { echo "Bucket name too long" >&2; exit 1; }
# Gate 06 allows prefixes up to 40 characters; the derived name must also fit S3.
printf 'Account: %s\nRegion: %s\nBucket: %s\nState key: %s\n' "$ACCOUNT" "$REGION" "$BUCKET" "$KEY"
# ListBuckets is a bootstrap-only permission. Refuse if this bucket already exists in our account.
existing=$(aws s3api list-buckets --query "Buckets[?Name=='${BUCKET}'].Name" --output text --region "$REGION")
[[ -z "$existing" || "$existing" == None ]] || { echo "Existing bucket: review, do not adopt" >&2; exit 1; }
read -r -p "Type CREATE $BUCKET to authorize: " confirmation
[[ "$confirmation" == "CREATE $BUCKET" ]] || { echo "Cancelled"; exit 1; }
# us-east-1 is special: omit LocationConstraint.
aws s3api create-bucket --bucket "$BUCKET" --region "$REGION"
aws s3api wait bucket-exists --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION"
aws s3api put-public-access-block --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION" \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-ownership-controls --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION" \
  --ownership-controls 'Rules=[{ObjectOwnership=BucketOwnerEnforced}]'
aws s3api put-bucket-encryption --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION" \
  --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
aws s3api put-bucket-versioning --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION" \
  --versioning-configuration Status=Enabled
policy=$(python3 - "$BUCKET" <<'PY'
import json, sys
arn = 'arn:aws:s3:::' + sys.argv[1]
print(json.dumps({'Version':'2012-10-17','Statement':[{
    'Sid':'DenyInsecureTransport','Effect':'Deny','Principal':'*',
    'Action':'s3:*','Resource':[arn,arn+'/*'],
    'Condition':{'Bool':{'aws:SecureTransport':'false'}}
}]}))
PY
)
aws s3api put-bucket-policy --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION" --policy "$policy"
# Verify the settings before writing the backend configuration.
[[ $(aws s3api get-bucket-versioning --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION" --query Status --output text) == Enabled ]]
aws s3api get-public-access-block --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION"
aws s3api get-bucket-encryption --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION"
aws s3api get-bucket-ownership-controls --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION"
aws s3api get-bucket-policy --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --region "$REGION"
# Noclobber protects an existing local backend file.
( set -o noclobber; cat > backend.hcl <<HCL
bucket              = "$BUCKET"
key                 = "$KEY"
region              = "$REGION"
encrypt             = true
use_lockfile        = true
allowed_account_ids = ["$ACCOUNT"]
HCL
)
echo "Backend configuration generated. Review controls before initialization."
echo "Wait at least 15 minutes after first enabling versioning before writing objects."
```

**Instructor note:** Run this only in a dedicated lab account with one bootstrap operator. S3 CreateBucket has legacy behavior in us-east-1 for a bucket already owned by the caller; the preflight is not an atomic reservation. Do not run concurrent bootstraps. A collision with another account must fail; never try to take over a bucket. A partially configured bucket requires controlled recovery, not blind reruns.

## 7. Execute the bootstrap

```bash
bash -n bootstrap_state.sh
chmod 700 bootstrap_state.sh
./bootstrap_state.sh
```

Review the account, bucket and state key before confirming. `bash -n` checks syntax, not correctness or authorization. The script prints the security settings; inspect all four public-access flags, AES256 encryption, BucketOwnerEnforced ownership, Enabled versioning and the TLS deny policy. Do not proceed if any differs. Allow at least 15 minutes after first enabling versioning before object writes.

## 8. Initialize Terraform

```bash
cat backend.hcl
terraform init -backend-config=backend.hcl
terraform fmt -check
terraform validate
terraform providers
terraform workspace show
```

The workspace must be `default`. If initialization asks to migrate or copy existing state, stop and consult the instructor. Do not use `-migrate-state`, `-force-copy` or `-reconfigure` as generic error fixes. Gate 05 initialized provider plugins with `-backend=false`; that is not the same as initializing remote state. The backend file is generated, not another student input file.

## 9. Verify the backend in AWS

Set shell variables from the reviewed generated file or the displayed bootstrap output (these are temporary command arguments, not a second persistent configuration file).

```bash
# Replace placeholders with the values printed by the script.
BUCKET='REPLACE-WITH-YOUR-BUCKET'
ACCOUNT='REPLACE-WITH-YOUR-ACCOUNT'
aws s3api get-bucket-location --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api get-bucket-versioning --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api get-public-access-block --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api get-bucket-encryption --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api list-objects-v2 --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --prefix module1/lab4a/
```

A null location constraint means us-east-1. On a fresh backend there may be no state object yet: initialization does not require a persistent state write. Do not create a fake empty state file. If state unexpectedly exists, stop; if previously managed infrastructure exists but state is missing, stop. No application apply in this gate.

## 10. Recovery and reruns

A successful bootstrap is performed once. For later sessions use the reviewed existing `backend.hcl` and ordinary initialization when required. If bootstrap fails after bucket creation, record the failed step, verify identity and bucket ownership, inspect existing controls and objects/versions, and ask the instructor to approve completing missing settings and regenerating the backend file. Never blindly overwrite an existing bucket policy. If backend.hcl is lost, reconstruct it from approved records after verifying the exact bucket/key; do not create a replacement backend. If state is missing unexpectedly, follow Gate 07 incident response.

## 11. Security model and IAM

Bootstrap identity requires approved bucket creation, listing and configuration permissions, including the relevant Get/Put operations for public access block, ownership, encryption, versioning and policy. Runtime identity should be separate and scoped to the approved bucket and key. It needs ListBucket (appropriate prefix), GetObject and PutObject on state, and GetObject, PutObject and DeleteObject on the exact `.tflock` key. It does not need DeleteObject on state, DeleteObjectVersion or DeleteBucket. A broad allow elsewhere can defeat a narrow allow policy; Gate 09 covers explicit denies and effective permissions. SSE-S3 is the lab baseline; production may require SSE-KMS and associated key permissions. TLS enforcement is not an authorization policy. Versioning is not immutability.

## 12. Git hygiene

Commit `bootstrap_state.sh`, `backend.tf`, approved HCL, `.gitignore`, and `.terraform.lock.hcl`. Ignore `.bootstrap-venv/`, `.terraform/`, `backend.hcl`, actual `terraform.tfvars`, state files, saved plans and credentials. Never commit the backend metadata inside `.terraform/`. The generated backend file contains no credentials but is environment-specific. Do not publish state contents or screenshots of sensitive values.

## 13. Troubleshooting

| Symptom | Investigation |
|---|---|
| Account mismatch | Check STS, profile, session expiry and approved account |
| AccessDenied | Check approved bootstrap role and effective policies; do not grant yourself admin |
| Bucket already exists | Verify ownership and project records; do not adopt blindly |
| InvalidLocationConstraint | This lab uses us-east-1 without LocationConstraint |
| No module named hcl2 | Activate the approved virtual environment |
| Backend configuration changed | Stop and compare approved backend records; no automatic migration |
| State absent | Expected only for a verified fresh project; otherwise incident |
| Lock error | Investigate owner and active operations; no force-unlock in this gate |

## 14. Sith warning

The S3 bucket is not a disposable lab artifact. Do not delete it, suspend versioning, weaken encryption, remove public access controls, overwrite state or remove a lock to make an error disappear. Unauthorized manipulation is a critical incident and may result in immediate termination under employer policy. Chewbacca does not accept `AccessDenied` as justification for disabling security.

## 15. Exercises and instructor answers

| Question | Expected answer |
|---|---|
| Why not create the bucket in the application root? | Backend initialization precedes resource creation. |
| Why use an HCL parser? | Read typed configuration without executing it as shell code. |
| Why two account guards? | Provider and backend are independent clients. |
| What is the state key? | Object path within the bucket, not a filesystem directory. |
| Does init necessarily create state? | No. |
| Why versioning? | Retain previous object versions for approved recovery. |
| Does encryption prevent deletion? | No. |
| What is use_lockfile? | Native S3 state locking for cooperating Terraform operations. |
| Can two students share one key? | Not for independent deployments. |
| Why separate bootstrap and runtime roles? | Least privilege and lifecycle separation. |
| What if the bucket exists? | Stop, verify ownership and approved project association. |
| What if init requests migration? | Stop and obtain approved migration guidance. |

## 16. Gate completion checklist

- [ ] Correct AWS account and region verified.
- [ ] Personal configuration remains in terraform.tfvars.
- [ ] Dedicated bucket created or separately approved recovery completed.
- [ ] All four public access flags true; ownership enforced; encryption and versioning enabled; TLS deny verified.
- [ ] Generated backend.hcl reviewed and ignored by Git.
- [ ] Terraform initialized with S3 backend, validated, default workspace verified.
- [ ] No application resources deployed, no fake state object uploaded.
- [ ] Student can explain the bootstrap problem and state preservation policy.

Submit `gate08_answers.md` and sanitized evidence of controls and initialization. Do not submit state or credentials.

## 17. References

- [Terraform S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Backend configuration](https://developer.hashicorp.com/terraform/language/backend)
- [Terraform init](https://developer.hashicorp.com/terraform/cli/commands/init)
- [S3 versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)
- [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)

**Next: Gate 09 — State locking, versioning and security.**
