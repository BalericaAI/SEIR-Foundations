# SEIR Foundations — Module 1 | Special Lab 4A
## Gate 09 — State Locking, Versioning and Security

**Duration:** 90–120 minutes. **Prerequisites:** Gates 01–08, initialized S3 backend, Terraform >= 1.10, AWS CLI v2, Bash, and an instructor-authorized IAM administrator. No application infrastructure is deployed. S3 requests, object versions and optional audit logging may incur charges.

## 1. Learning objectives

- Explain concurrency, native S3 locking, versioning, encryption and authorization independently.
- Verify the exact backend and its security controls.
- Generate a scoped runtime IAM policy and understand explicit denies.
- Demonstrate lock contention and state versioning using an isolated Terraform exercise.
- Respond to state loss and stale locks without unauthorized manipulation.

## 2. Five independent controls

| Control | Purpose | Does not guarantee |
|---|---|---|
| SSE-S3 | Encryption at rest | Authorization or deletion protection |
| TLS | Encryption in transit | Correct identity or approved change |
| IAM | Authorization | Correct engineering decisions |
| Native S3 locking | Coordinate cooperating Terraform processes | Protection from direct S3 API writes |
| Versioning | Retain historical object versions | Immutability or automatic recovery |
| CloudTrail data events | Audit object operations when configured | Prevention of unauthorized changes |

## 3. Concurrency: two engineers, one state

```mermaid
sequenceDiagram
 participant A as Engineer A
 participant S as S3 backend
 participant B as Engineer B
 A->>S: Acquire lock conditionally
 S-->>A: Lock acquired
 B->>S: Attempt lock acquisition
 S-->>B: Lock already held
 A->>S: Persist updated state
 A->>S: Release lock
 B->>S: Retry after lock release
 S-->>B: Lock acquired
```

Without coordination, two processes may read the same old state and make incompatible changes. Terraform uses a conditional S3 object write to acquire the native lock. A competing operation must wait or fail. Locking is not a transaction across all AWS resources; an apply can partially succeed. Never assume failure means no changes occurred.

## 4. The two lock files

| File | Location | Purpose |
|---|---|---|
| `.terraform.lock.hcl` | Git-managed project | Provider versions and checksums |
| `terraform.tfstate.tflock` | S3 object | Temporary state operation lock |

Neither is a disposable troubleshooting artifact. Native S3 locking uses `use_lockfile = true`. DynamoDB locking is not required for this lab. With bucket versioning, deleting a lock normally creates a delete marker; old lock versions do not mean an active lock exists. Never restore an old lock version.

## 5. Verify the Gate 08 backend

Run from the application project. Activate the Gate 08 Python environment. Do not change `terraform.tfvars` or `backend.hcl` for this gate.

```bash
source .bootstrap-venv/bin/activate
terraform version
aws sts get-caller-identity
terraform workspace show
```

Workspace must be `default`. Inspect `backend.hcl` locally; confirm `encrypt = true`, `use_lockfile = true`, expected account, region, bucket and exact key. Use the following shell setup for subsequent commands. Run in Bash; stop if any command fails.

```bash
set -euo pipefail
export AWS_PAGER=""
VALUES=$(python3 - <<'PY'
import hcl2, re
with open('terraform.tfvars') as f: v = hcl2.load(f)
with open('backend.hcl') as f: b = hcl2.load(f)
a = v['expected_account_id']; r = v['aws_region']; k = v['state_key']
p = v['state_bucket_prefix']; bucket = f'{p}-{a}-{r}'
assert re.fullmatch(r'[0-9]{12}', a) and r == 'us-east-1'
assert re.fullmatch(r'[a-z][a-z0-9-]{1,38}[a-z0-9]', p) and len(bucket) <= 63
assert k == 'module1/lab4a/terraform.tfstate'
assert (b['bucket'], b['region'], b['key']) == (bucket,r,k)
assert b['encrypt'] is True and b['use_lockfile'] is True
assert b['allowed_account_ids'] == [a]
print('\n'.join([a,r,bucket,k]))
PY
)
{ read -r ACCOUNT; read -r REGION; read -r BUCKET; read -r KEY; } <<< "$VALUES"
export ACCOUNT REGION BUCKET KEY
[[ $(aws sts get-caller-identity --query Account --output text) == "$ACCOUNT" ]]
[[ $(terraform workspace show) == default ]]
aws s3api get-bucket-versioning --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api get-public-access-block --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api get-bucket-encryption --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api get-bucket-ownership-controls --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api get-bucket-policy --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" --query Policy --output text
```

Expected: Enabled versioning, all four public access flags true, AES256 encryption, BucketOwnerEnforced, TLS deny. Stop if any differ. These checks require an audit or bootstrap identity; runtime identity need not administer the bucket. Verify again after switching roles. Wait at least 15 minutes after first enabling versioning before object writes.

## 6. IAM separation

The bootstrap administrator provisions the bucket and controls. The deployment role reads/writes state and manages only its lock. A separate recovery administrator handles approved version recovery. Application EC2 permissions are separate from all three. IAM policy attachment is instructor-controlled; students must not modify their own permissions. Do not attach this policy to the bootstrap or recovery administrator.

## 7. Generate the runtime IAM policy

Create `generate_backend_policy.py` in the project root. It reads the verified shell values exported above. The resulting policy covers the application backend only, not EC2 or VPC permissions. It intentionally supports only the default workspace. The ListBucket grant is bucket-scoped rather than prefix-scoped for compatibility with backend workspace discovery; use a dedicated bucket, and tighten listing after testing if enterprise policy requires it.

```python
import json, os, re
from pathlib import Path
account, region, bucket, key = (os.environ[x] for x in ('ACCOUNT','REGION','BUCKET','KEY'))
assert re.fullmatch(r'[0-9]{12}', account) and region == 'us-east-1'
assert re.fullmatch(r'[a-z][a-z0-9-]{1,38}[a-z0-9]-'+account+'-us-east-1', bucket)
assert len(bucket) <= 63 and key == 'module1/lab4a/terraform.tfstate'
arn = f'arn:aws:s3:::{bucket}'
state = f'{arn}/{key}'
lock = state + '.tflock'
policy = {'Version':'2012-10-17','Statement':[
 {'Sid':'ListBackend','Effect':'Allow','Action':'s3:ListBucket','Resource':arn},
 {'Sid':'ReadWriteState','Effect':'Allow','Action':['s3:GetObject','s3:PutObject'],'Resource':state},
 {'Sid':'ManageLock','Effect':'Allow','Action':['s3:GetObject','s3:PutObject','s3:DeleteObject'],'Resource':lock},
 {'Sid':'DenyStateDeletion','Effect':'Deny','Action':['s3:DeleteObject','s3:DeleteObjectVersion'],'Resource':state},
 {'Sid':'DenyVersionDeletion','Effect':'Deny','Action':'s3:DeleteObjectVersion','Resource':arn+'/*'},
 {'Sid':'DenyBackendControlChanges','Effect':'Deny','Action':[
  's3:DeleteBucket','s3:PutBucketVersioning','s3:PutBucketPolicy','s3:DeleteBucketPolicy',
  's3:PutBucketPublicAccessBlock','s3:PutEncryptionConfiguration','s3:PutBucketOwnershipControls',
  's3:PutLifecycleConfiguration','s3:PutReplicationConfiguration','s3:PutBucketAcl'
 ],'Resource':arn}
]}
with Path('backend-runtime-policy.json').open('x') as f:
    json.dump(policy,f,indent=2)
    f.write('\n')
```

```bash
umask 077
python3 generate_backend_policy.py
python3 -m json.tool backend-runtime-policy.json
```

The exclusive file creation refuses to overwrite an existing policy. Review it rather than deleting it to retry. Ignore the generated account-specific JSON in Git; commit the generator. This is an identity policy, not a bucket policy. Do not replace the Gate 08 TLS bucket policy with it.

## 8. Instructor-only IAM implementation

The administrator reviews the generated policy, verifies the role trust policy and attaches it to a dedicated existing deployment role through IAM console (Roles > role > Add permissions > Create inline policy, JSON), or approved infrastructure management workflow. Example CLI for an authorized administrator only:

```bash
# Replace with the instructor-approved existing role name.
ROLE='REPLACE-WITH-APPROVED-ROLE'
aws iam get-role --role-name "$ROLE" --query Role.Arn
# Confirm role/account and review existing policies before attachment.
aws iam put-role-policy --role-name "$ROLE" \
  --policy-name SEIRLab4ABackendRuntime \
  --policy-document file://backend-runtime-policy.json
```

Do not run this if the policy name already exists without reviewing the proposed update. Do not attach AdministratorAccess. The runtime role also needs separately approved application permissions in later gates. If the instructor cannot provision a role, complete the policy review and simulation only; mark live role enforcement pending. An inline policy does not establish role trust or grant permission to assume a role. Use the approved authentication workflow from Gate 03.

## 9. Effective permissions and policy simulation

An explicit deny overrides an allow. An allow limited to one key does not cancel broader allows from other policies. Review identity policies, bucket policy, permissions boundaries, session policies, SCPs and role assumption paths. The policy above is not a complete boundary against a principal that can change IAM, assume a privileged role, or write arbitrary state content. Restrict those paths separately.

An authorized administrator can use IAM Policy Simulator (requires `iam:SimulatePrincipalPolicy`). Do not test denial by attempting to delete real state.

```bash
aws iam simulate-principal-policy \
 --policy-source-arn "arn:aws:iam::$ACCOUNT:role/$ROLE" \
 --action-names s3:GetObject s3:PutObject s3:DeleteObject s3:DeleteObjectVersion \
 --resource-arns "arn:aws:s3:::$BUCKET/$KEY" "arn:aws:s3:::$BUCKET/$KEY.tflock" \
 --query 'EvaluationResults[].{Action:EvalActionName,Resource:EvalResourceName,Decision:EvalDecision}'
```

For roles with a path, use the exact ARN returned by get-role instead. Expected for state: Get/Put allowed, DeleteObject/DeleteObjectVersion explicitDeny. For lock: Get/Put/DeleteObject allowed, DeleteObjectVersion explicitDeny. Simulate bucket administration separately using the bucket ARN. Simulator results are not proof of all effective permissions or live authorization; some policy types and conditions are not fully represented. Never grant extra privileges just to make a simulation pass.

## 10. Isolated concurrency exercise (instructor supervised)

Do not use the application state key. Use a separate directory outside the application root, a dedicated training key `module1/lab4a/gate09-demo/terraform.tfstate`, and an instructor-approved temporary role/session with ListBucket and Get/Put on that demo state plus Get/Put/Delete on its lock. Deny state deletion and version deletion as above. The application policy alone does not authorize this exercise. If no separate permission is available, use the sequence diagram and skip the live exercise. Never broaden the application policy to the entire bucket.

The demo uses Terraform's built-in `terraform_data` resource, not an AWS resource. A local sleep provisioner exists solely to hold the lock for observation; provisioners are not our normal application deployment design.

From the verified application shell:

```bash
DEMO=$(mktemp -d "${TMPDIR:-/tmp}/seir-gate09.XXXXXXXX")
export DEMO
python3 - <<'PY'
import hcl2, json, os
from pathlib import Path
with open('backend.hcl') as f: b=hcl2.load(f)
b['key']='module1/lab4a/gate09-demo/terraform.tfstate'
p=Path(os.environ['DEMO'])/'backend.hcl'
p.write_text('\n'.join(f'{k} = {json.dumps(v)}' for k,v in b.items())+'\n')
p.chmod(0o600)
PY
cat > "$DEMO/main.tf" <<'HCL'
terraform {
  required_version = ">= 1.10, < 2.0"
  backend "s3" {}
}
variable "revision" {
  type = number
  default = 1
}
resource "terraform_data" "lock_demo" {
  input = var.revision
  provisioner "local-exec" {
    command = "sleep 60"
  }
}
HCL
printf 'Demo directory: %s\n' "$DEMO"
```

Use Bash on Linux/macOS/WSL/CloudShell. Confirm the demo key has never been used (instructor checks object versions, including delete markers). If previously used, stop; do not reuse or erase it. Verify approved demo identity and account in both terminals. Do not use environment overrides or nondefault workspaces.

Terminal A (in the printed demo directory):

```bash
terraform init -backend-config=backend.hcl
terraform validate
terraform plan -out=demo.tfplan
terraform show demo.tfplan
```

Review that the plan creates exactly one terraform_data resource, no AWS infrastructure. With instructor approval, run `terraform apply demo.tfplan`. Saved-plan apply does not prompt again. During the 60-second sleep, Terminal B (same directory, already initialized) runs:

```bash
terraform plan -lock-timeout=5s
```

Expected: lock acquisition error. Do not use `-lock=false`. If Terminal A finishes before B starts, the second plan may succeed; that is not a locking failure. Record the observation, do not manufacture a stale lock. After A completes, repeat B's plan; it should succeed with no changes. Never interrupt A merely to create a stale lock.

## 11. Versioning demonstration

In the demo directory, after A completes:

```bash
terraform plan -var='revision=2' -out=revision2.tfplan
terraform show revision2.tfplan
```

After approval, `terraform apply revision2.tfplan`. The change updates the terraform_data input. The demo state should now have multiple versions. Using an authorized audit identity with `s3:ListBucketVersions` (not required by ordinary Terraform), inspect metadata only:

```bash
aws s3api list-object-versions --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT" \
 --prefix module1/lab4a/gate09-demo/terraform.tfstate \
 --query '{Versions:Versions[].{Key:Key,Version:VersionId,Latest:IsLatest,Time:LastModified},Markers:DeleteMarkers[].{Key:Key,Latest:IsLatest}}'
```

A state object version is a historical snapshot of Terraform's record, not a snapshot of AWS infrastructure. A delete marker hides the current object but does not erase older versions. Version IDs are not Terraform serial numbers. Do not delete or restore any versions. Retain the demo state and remove temporary demo role access through the instructor when finished. No application state is changed. Demo saved plans remain sensitive; keep them in the protected temporary directory and follow approved retention procedures.

## 12. Encryption, ownership and transport

SSE-S3 encrypts objects at rest using S3-managed keys. SSE-KMS adds key policy and KMS permissions, cost and operational dependencies; it is not required for this lab. TLS protects transport; Gate 08 denies insecure transport. BucketOwnerEnforced disables ACLs; Block Public Access protects against public grants but does not replace least privilege. Verify settings, do not modify them. A legitimate PutObject can overwrite state even when deletion is denied: versioning and audit are essential complementary controls.

## 13. CloudTrail and accountability

S3 object-level operations are data events; ordinary CloudTrail Event history does not show them by default. An instructor may configure an existing approved trail or event data store to capture S3 data events for this bucket, including read/write operations as required. Do not replace existing event selectors or create a new trail without approval. Audit records may incur charges and require protected storage. Record principal, operation, resource, timestamp and outcome; correlate with Jira change approval. CloudTrail is not a lock and is not immediate prevention.

## 14. Incident response: missing state or stale lock

1. Stop applies, destroys, imports and direct S3 modifications. Notify the owner.
2. Verify account, role, region, bucket, key, workspace and approved Git revision.
3. For lock errors, identify the reported lock ID, operation, owner and creation time. Contact the owner and check active CI/CD jobs. Age alone does not prove a lock is stale.
4. For missing state, inspect object metadata, version history and audit records with an approved recovery identity. Compare actual resources and approved configuration.
5. Preserve evidence securely. State lineage and serial help identify related snapshots; do not manually edit either.
6. Obtain an approved recovery procedure and exclusive change window. Only an authorized recovery operator may restore a version or use force-unlock after proving no active writer remains. Never restore an old lock object.
7. Validate a new plan against actual infrastructure before resuming. Document the incident and recovery.

No universal restore or force-unlock command is provided. A stale state restoration can cause destructive or duplicate changes. Versioning is not Object Lock; do not enable retention indiscriminately on the live lock key because it can interfere with lifecycle and recovery requirements.

## 15. Troubleshooting

| Symptom | Response |
|---|---|
| AccessDenied on lock | Verify exact lock ARN, Get/Put/Delete permissions and effective denies |
| AccessDenied on state | Verify account, key, Get/Put and approved role; never grant admin |
| Lock already held | Wait or contact owner; no bypass |
| No state object | Normal only for verified fresh backend; otherwise incident |
| Many historical lock versions | Expected with versioning; not proof of active lock |
| No CloudTrail object events | Verify data-event selectors and delivery |
| Unexpected backend change | Stop; no automatic migration or reconfigure |

## 16. Sith infrastructure policy

**Your ability to overwrite state does not authorize you to overwrite state.** Never delete state, delete versions, suspend versioning, disable locking, bypass TLS or weaken IAM to fix a failed deployment. Never run a deletion test against actual state. Unauthorized manipulation is a critical infrastructure incident and may result in immediate termination under employer policy. Chewbacca does not accept a lock error as a change ticket.

## 17. Assessment and instructor answers

| Question | Expected answer |
|---|---|
| Why lock state? | Coordinate cooperating Terraform writers. |
| Does locking stop direct S3 writes? | No. |
| Why permit DeleteObject on the lock? | Normal lock release. |
| Why deny it on state? | Protect persistent state from ordinary deletion. |
| Can PutObject still damage state? | Yes; protect writers and retain versions. |
| Does versioning restore AWS resources? | No. |
| Is a historical lock version active? | Not necessarily; inspect current object and operation. |
| What wins, allow or explicit deny? | Explicit deny. |
| Does SSE-S3 prevent deletion? | No. |
| Why separate recovery identity? | Restrict exceptional operations. |
| Are S3 object events in default Event history? | No; configure data events. |
| Is a simulator result definitive? | No; review effective controls and limitations. |
| What if a lock is old? | Investigate active writers; age is insufficient. |
| Why separate demo key? | Avoid contaminating application state. |
| Does application destroy remove backend? | No; independent lifecycle. |

## 18. Completion checklist

- [ ] Gate 08 controls and default workspace verified.
- [ ] Runtime policy generated and reviewed; role attachment approved or marked pending.
- [ ] State and lock permissions distinguished; no destructive permission tests.
- [ ] Isolated concurrency and versioning exercise completed or instructor-approved simulation documented.
- [ ] Audit requirements and recovery process explained.
- [ ] Application state untouched; no VPC or EC2 deployment.
- [ ] Submit gate09_answers.md and sanitized evidence; no state contents, credentials or saved plans.

## 19. References

- [Terraform S3 backend and permissions](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform state locking](https://developer.hashicorp.com/terraform/language/state/locking)
- [S3 versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)
- [IAM policy evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [IAM policy simulator](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html)
- [CloudTrail data events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html)

**Next: Gate 10 — VPC and Dynamic Subnet Creation.**
