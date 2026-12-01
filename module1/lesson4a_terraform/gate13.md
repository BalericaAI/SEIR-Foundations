# SEIR Foundations — Module 1
## Special Lab 4A — Gate 13: Terraform Commands and Execution Plans

**Duration:** 90–120 minutes | **Prerequisites:** Gates 01–12 completed | **Environment:** Personal authorized AWS lab, Bash, Terraform 1.10+, AWS CLI

## 1. Mission

You have deployed Balerica Bank. Now learn to operate it. A successful apply is the beginning of infrastructure ownership, not the end. You will inspect the existing 29 managed resources, establish a baseline, perform an approved tag-only change, reverse it through configuration, and preview replacement and destruction without executing either.

Objectives:

- Distinguish initialization, inspection, planning, execution and recovery commands.
- Interpret resource addresses, plan symbols, unknown values and exit codes.
- Generate, review and apply a saved plan under change control.
- Understand state refresh, drift, replacement and destruction.
- Preserve remote state, source configuration and application data.

**Scope:** No new AWS resources are intended. No replacement, destroy, import or state surgery is authorized. Only the temporary tag change and its reversal may be applied. The Gate 12 instance uses disposable synthetic SQLite data, but replacement would still lose changes on its root volume.

## 2. Command reference

| Command | Meaning | Operational consequence |
|---|---|---|
| `terraform version` | Show CLI version | Inspection |
| `terraform init -backend-config=backend.hcl` | Initialize backend and dependencies | Writes local metadata; may access remote backend |
| `terraform init -upgrade` | Reconsider dependency selections | Controlled dependency change; not routine |
| `terraform fmt` | Format HCL | Changes local files |
| `terraform fmt -check` | Check formatting | Inspection |
| `terraform validate` | Check configuration consistency | Does not verify all real inputs or AWS resources |
| `terraform providers` | Show provider requirements | Inspection |
| `terraform workspace show` | Identify current workspace | Inspection |
| `terraform console` | Evaluate expressions | May read state and acquire a lock |
| `terraform output` | Read recorded outputs | Sensitive inspection |
| `terraform state list` | List recorded addresses | Sensitive inspection |
| `terraform state show ADDRESS` | Inspect a recorded resource | Sensitive inspection |
| `terraform show` | Display state | Sensitive inspection |
| `terraform plan` | Refresh and calculate proposed changes | API reads and state locking; no planned resource changes executed |
| `terraform plan -out=FILE` | Save an executable plan | Sensitive local artifact |
| `terraform show FILE` | Review saved plan | Sensitive inspection |
| `terraform apply FILE` | Execute saved plan | Changes infrastructure/state without another approval prompt |
| `terraform plan -refresh-only` | Preview state reconciliation | Planning only |
| `terraform apply -refresh-only` | Reconcile recorded state and outputs | Controlled state change; not used here |
| `terraform plan -replace=ADDRESS` | Preview forced replacement | Planning only unless applied |
| `terraform plan -destroy` | Preview teardown | Planning only unless applied |
| `terraform destroy` | Destroy managed infrastructure | Destructive execution; prohibited in Gate 13 |
| `terraform import ADDRESS ID` | Associate existing object with state | Controlled state change |
| `terraform state mv/rm/push` | Modify state mappings or contents | Restricted recovery/change operations |
| `terraform force-unlock LOCK_ID` | Release a confirmed abandoned lock | Exceptional authorized recovery |

Do not execute every command in this table. It is a reference, not a script. Never use `-lock=false`, `-auto-approve`, `-refresh=false` or routine `-target` to make a troublesome plan disappear.

## 3. Preflight — establish the correct context

From the existing `lesson4a_terraform` directory:

```bash
pwd
terraform version
aws sts get-caller-identity
terraform workspace show
terraform providers
git status --short
terraform fmt -check
terraform validate
```

Compare the STS account with `expected_account_id` in `terraform.tfvars`. Confirm the region is us-east-1, the backend is the Gate 08 bucket and key, and the workspace is `default`. Confirm the approved deployment identity from Gate 09. Inspect `backend.hcl` locally; never post it with credentials. If initialization is required, use the original approved backend configuration, not `-reconfigure` or `-migrate-state` as troubleshooting shortcuts.

Check for unexpected CLI arguments, variable overrides and local changes. In Bash, list only matching environment variable names, not their values:

```bash
compgen -e | grep -E '^(TF_CLI_ARGS|TF_VAR_|TF_WORKSPACE|TF_DATA_DIR)' || true
```

Investigate unexpected overrides before proceeding. Do not unset organizational configuration blindly. Stop if another operator is changing this environment.

## 4. Inspect the existing deployment

```bash
terraform state list
terraform state show 'aws_instance.balerica_bank'
terraform state show 'aws_subnet.public["us-east-1a"]'
terraform output
terraform output -raw instance_id
terraform output -raw application_url
```

Replace the example AZ key if your configured AZs differ. Single quotes protect the embedded double quotes from Bash. State inspection reports recorded information, not necessarily live AWS truth. State may contain secrets even if outputs are marked sensitive. Never upload raw state, JSON plans, private keys or credentials to Jira, Slack, GitHub or AI tools.

Expected managed resource inventory:

| Gate | Resources | Count |
|---|---|---:|
| 10 | VPC and nine subnets | 10 |
| 11 | IGW, three route tables, one route, nine associations | 14 |
| 12 | SG, three standalone rules, EC2 | 5 |
| Total | Managed resources | 29 |

Data sources may also appear in `state list`; do not count them as managed AWS resources. AWS-created default objects and EBS volumes represented inside the EC2 resource are not separate managed addresses in this lab.

Independent verification:

```bash
INSTANCE_ID=$(terraform output -raw instance_id)
aws ec2 describe-instances --region us-east-1 --instance-ids "$INSTANCE_ID" \
  --query 'Reservations[].Instances[].{ID:InstanceId,VPC:VpcId,Subnet:SubnetId,State:State.Name,AMI:ImageId}'
```

Compare with the Gate 12 outputs and personal AMI ID.

## 5. Anatomy of an execution plan

Terraform evaluates configuration, prior state and provider observations to calculate proposed actions. A plan is not a guarantee of success: permissions, quotas, concurrent external changes and API errors may still affect apply.

| Symbol | Meaning |
|---|---|
| `+` | Create |
| `~` | Update in place |
| `-` | Destroy |
| `-/+` | Destroy then create replacement |
| `+/-` | Create then destroy replacement |
| `<=` | Read data source during apply |
| `(known after apply)` | Value not yet known at planning time |

A replacement counts as both an addition and a destruction in the summary. Read the resource address and changed attributes, not just the summary. A one-resource change can still be a production outage. Sensitive redaction is not encryption; JSON representations may expose sensitive values.

## 6. Establish a no-change baseline

```bash
terraform plan -input=false -lock-timeout=30s -detailed-exitcode
PLAN_RC=$?
printf 'Plan exit code: %s\n' "$PLAN_RC"
```

Run interactively in a shell without `set -e`, or capture the exit code using an `if` statement. Exit codes with `-detailed-exitcode`: 0 = successful empty diff; 1 = error; 2 = successful nonempty diff. Only proceed if the baseline is 0. If 2, investigate the differences with your instructor; do not apply an unexpected plan. If 1, resolve the error without deleting state.

## 7. Controlled change request — EC2 tag only

Example ticket: G13-CHANGE-01 (fictional classroom identifier).

- Scope: `aws_instance.balerica_bank` only.
- Change: add `TrainingGate = "13"` to its tags.
- Expected effect: one in-place update; no reboot, replacement, network change or application data modification intended.
- Rollback: remove the added tag from configuration, generate a new plan and apply after approval.
- Evidence: before/after instance ID, tag value and plan summary.

The instructor, acting as configuration owner, authorizes this temporary HCL change. Student-specific inputs remain exclusively in `terraform.tfvars`. Do not add a tag to `local.common_tags`: that would affect multiple resources.

In `ec2.tf`, modify only the existing EC2 tags block:

```hcl
  tags = merge(local.common_tags, {
    Name         = "${var.project_name}-bank"
    TrainingGate = "13"
  })
```

Do not replace the rest of `ec2.tf`. Review the diff against your approved baseline (if tracked in Git):

```bash
terraform fmt ec2.tf
terraform validate
git diff -- ec2.tf
```

If the file is not yet tracked, compare it with the approved Gate 12 copy. Never discard unrelated work.

## 8. Generate and review a saved plan

```bash
umask 077
terraform plan -input=false -lock-timeout=30s -out=gate13-tag.tfplan
terraform show gate13-tag.tfplan
```

Expected illustrative summary:

```text
~ aws_instance.balerica_bank
    tags: add TrainingGate = "13"
Plan: 0 to add, 1 to change, 0 to destroy.
```

The provider may also display `tags_all`. Inspect all changes. If any unrelated resource, replacement, destruction or unexpected attribute change appears, stop. Do not apply. Plan files contain configuration, input values and sensitive information; keep them local and protected. Gate 05 ignores `*.tfplan`. Verify that rule is effective before generating plans. A saved plan is not a portable script to email to colleagues.

## 9. Optional machine-readable plan checker

Create `check_gate13_plan.py`. It reads a plan via Terraform, does not write AWS or state, and checks that the only managed change is an in-place EC2 tag update. It deliberately does not print raw JSON. This is an additional guard, not an approval system.

```python
import json
import subprocess
import sys

if len(sys.argv) != 3 or sys.argv[2] not in {"add", "remove"}:
    sys.exit("Usage: python3 check_gate13_plan.py PLAN add|remove")

try:
    result = subprocess.run(
        ["terraform", "show", "-json", sys.argv[1]],
        check=True, capture_output=True, text=True,
    )
    plan = json.loads(result.stdout)
except (OSError, subprocess.CalledProcessError, ValueError):
    sys.exit("FAIL: unable to read saved plan; inspect locally")

if plan.get("errored") or plan.get("applyable") is False:
    sys.exit("FAIL: plan is not applyable")

if plan.get("resource_drift"):
    sys.exit("FAIL: drift reported; investigate before approval")

changes = [r for r in plan.get("resource_changes", [])
           if r.get("mode") == "managed"
           and r["change"]["actions"] != ["no-op"]]
if len(changes) != 1:
    sys.exit("FAIL: expected exactly one managed change")
r = changes[0]
c = r["change"]
if r["address"] != "aws_instance.balerica_bank" or c["actions"] != ["update"]:
    sys.exit("FAIL: expected in-place Balerica EC2 update")
before, after = c.get("before"), c.get("after")
if not isinstance(before, dict) or not isinstance(after, dict):
    sys.exit("FAIL: missing before/after values")
for key in set(before) | set(after):
    if key not in {"tags", "tags_all"} and before.get(key) != after.get(key):
        sys.exit("FAIL: unexpected non-tag attribute change")

def any_unknown(value):
    if isinstance(value, dict):
        return any(any_unknown(v) for v in value.values())
    if isinstance(value, list):
        return any(any_unknown(v) for v in value)
    return value is True

if any_unknown(c.get("after_unknown", {})):
    sys.exit("FAIL: unknown planned values require manual review")

for field in ("tags", "tags_all"):
    old = dict(before.get(field) or {})
    new = dict(after.get(field) or {})
    expected = dict(old)
    if sys.argv[2] == "add":
        if "TrainingGate" in old:
            sys.exit("FAIL: tag already exists")
        expected["TrainingGate"] = "13"
    else:
        if old.get("TrainingGate") != "13":
            sys.exit("FAIL: expected training tag absent or different")
        expected.pop("TrainingGate")
    if new != expected:
        sys.exit("FAIL: unexpected tag differences")

print("PASS: expected EC2 tag-only change; human approval still required")
```

```bash
python3 check_gate13_plan.py gate13-tag.tfplan add
```

This intentionally conservative checker may reject legitimate provider-computed differences. A failure means investigate; never weaken the checker just to pass. It does not verify all plan metadata, data source effects, permissions or external changes. Human review remains mandatory.

## 10. Apply only the approved plan

Record the current instance ID. After instructor approval:

```bash
BEFORE_ID=$(terraform output -raw instance_id)
terraform apply -lock-timeout=30s gate13-tag.tfplan
AFTER_ID=$(terraform output -raw instance_id)
test "$BEFORE_ID" = "$AFTER_ID" && echo 'PASS: instance identity unchanged'
aws ec2 describe-tags --region us-east-1 \
  --filters "Name=resource-id,Values=$AFTER_ID" 'Name=key,Values=TrainingGate' \
  --query 'Tags[].{Key:Key,Value:Value}'
APP_URL=$(terraform output -raw application_url)
curl --fail --show-error --max-time 15 "$APP_URL/status"
terraform plan -lock-timeout=30s
```

Expected: same instance ID, TrainingGate=13, successful status endpoint and no changes on the next plan. Saved-plan apply does not ask for a second approval. If apply fails, stop and inspect state and AWS; partial changes may have occurred. If the plan becomes stale, regenerate and obtain new approval. Do not rerun blindly.

## 11. Roll back through configuration

Remove only `TrainingGate = "13"` from the EC2 tags block. Preserve the Name tag and all other configuration.

```bash
terraform fmt ec2.tf
terraform validate
terraform plan -input=false -lock-timeout=30s -out=gate13-rollback.tfplan
terraform show gate13-rollback.tfplan
python3 check_gate13_plan.py gate13-rollback.tfplan remove
```

Expected: 0 add, 1 change, 0 destroy. After fresh approval:

```bash
terraform apply -lock-timeout=30s gate13-rollback.tfplan
terraform plan -lock-timeout=30s
aws ec2 describe-tags --region us-east-1 \
  --filters "Name=resource-id,Values=$AFTER_ID" 'Name=key,Values=TrainingGate'
```

Expected: no matching training tag and no remaining changes. This is a new forward operation that reverses a configuration change. It is not a restoration of an old state version. Keep approved configuration history.

## 12. Replacement preview — DO NOT APPLY

```bash
terraform plan -input=false -lock-timeout=30s \
  -replace=aws_instance.balerica_bank
```

No saved plan is created intentionally. Expected: the EC2 instance is proposed for replacement, generally 1 add and 1 destroy, with output changes possible. Review the actual plan. Replacement may lose the current public IP and all changes to SQLite on the root volume; the AMI is not a live backup of current application data. The Gate 12 AMI and key pair remain separate objects. Do not execute `terraform apply -replace=...`. Do not use deprecated `terraform taint` as a shortcut.

## 13. Destroy preview — DO NOT APPLY

```bash
terraform plan -destroy -input=false -lock-timeout=30s
```

Expected: 29 managed resource destructions if the lab is unchanged. Data sources do not represent independently managed objects to destroy. The backend bucket, personal AMI, source snapshots, existing key pair and previous Bash-created VPC are outside this configuration. Verify the actual scope. No destroy plan is saved or executed. Gate 16 handles authorized teardown.

## 14. Refresh-only and drift

```bash
terraform plan -refresh-only -input=false -lock-timeout=30s
```

Normal planning compares desired configuration with observed infrastructure. Refresh-only planning proposes updates to state and outputs to reflect observed changes without proposing infrastructure reconciliation. Applying refresh-only would change state, so do not do so in this gate. It does not change HCL or make an unauthorized console change acceptable. Gate 15 covers controlled drift exercises.

## 15. Troubleshooting decision table

| Symptom | Required response |
|---|---|
| Lock acquisition failure | Wait or contact lock owner; never bypass |
| Wrong account/workspace | Stop before changes; verify approved identity/backend |
| Unexpected destruction | Inspect configuration diff, inputs, addresses and state; escalate |
| Stale saved plan | Generate and review a new plan |
| AMI lookup failure | Verify exact ID, ownership, region and availability |
| AccessDenied | Identify missing authorized action; request narrowly scoped access |
| Partial apply | Preserve evidence, inspect AWS and state, replan under approval |
| No state or unexpected empty state | Stop; follow Gate 07 incident response |
| Application unreachable | Check public IP, /32, routes, SG and service; do not open ingress globally |

## 16. Professional conduct — Sith policy

A plan is not permission. IAM is not permission from the infrastructure owner. A saved plan is not a permanent authorization. Never delete authoritative HCL or state, bypass locks, or apply a plan you have not reviewed. Unauthorized actions may result in immediate termination under employer policy. Chewbacca will not accept "the AI told me to do it" as a change request.

## 17. Assessment and instructor answer key

1. Does `validate` prove the AMI exists? **No; provider lookup and AWS verification are needed.**
2. What does exit code 2 mean with detailed exit codes? **Successful plan with differences.**
3. Does plan normally execute proposed resource changes? **No.**
4. Why is a saved plan sensitive? **It can contain inputs, state and unredacted sensitive values.**
5. Does saved-plan apply prompt again? **No.**
6. What does `-/+` mean? **Destroy then recreate.**
7. Why use an AZ-keyed address? **Stable identity for each map instance.**
8. Does `state show` guarantee current AWS reality? **No; it shows recorded state.**
9. What does refresh-only apply change? **State and outputs, not intended infrastructure resources.**
10. Why not restore old state to undo a tag? **State is not infrastructure rollback; use a new approved configuration plan.**
11. Why not change common tags in this exercise? **It would broaden the change scope.**
12. What happens to current SQLite data on replacement? **Root-volume changes may be lost.**
13. What if another engineer holds the lock? **Wait or escalate; do not bypass.**
14. Does destroy preview delete the S3 backend? **No; it is outside the managed configuration.**
15. What if apply fails halfway? **Inspect actual resources and state, preserve evidence, and replan with approval.**

## 18. Deliverables and completion checklist

- [ ] Account, region, workspace and backend verified.
- [ ] Baseline no-change plan recorded.
- [ ] 29 managed resources understood; data sources distinguished.
- [ ] Approved tag-only plan reviewed and applied.
- [ ] Same EC2 identity and application status verified.
- [ ] Tag rollback approved and applied; final no-change plan confirmed.
- [ ] Replacement and destroy previews reviewed, never applied.
- [ ] Refresh-only preview reviewed, never applied.
- [ ] Assessment completed.
- [ ] Sanitized evidence submitted; no raw state, plans or credentials submitted.

Retain or securely dispose of local saved plan artifacts according to instructor policy. Never delete authoritative state or HCL as cleanup. Keep Balerica Bank running for Gate 14. The temporary tag must be absent at completion.

## 19. References

- https://developer.hashicorp.com/terraform/cli/commands/plan
- https://developer.hashicorp.com/terraform/cli/commands/apply
- https://developer.hashicorp.com/terraform/cli/commands/show
- https://developer.hashicorp.com/terraform/internals/json-format
- https://developer.hashicorp.com/terraform/cli/commands/state
- https://developer.hashicorp.com/terraform/language/backend/s3

**Next:** Gate 14 — Balerica Bank application validation.
