# SEIR Foundations — Module 1 | Special Lab 4A
# Gate 15 — Git, Configuration Management and Drift

**Duration:** 90–120 minutes | **Prerequisites:** Gates 01–14 | **Region:** us-east-1

## 1. Mission

Maintain the Balerica Bank infrastructure as an auditable system. Git records approved configuration; S3 records Terraform state; AWS hosts the actual infrastructure. None is a substitute for the others. Detect and reconcile drift without deleting state, replacing EC2 or modifying banking data.

## 2. Four sources of evidence

| Source | Purpose |
|---|---|
| Git | Approved configuration history |
| Working tree | Proposed configuration changes |
| S3 backend | Resource identities and recorded attributes |
| AWS APIs | Actual infrastructure attributes |

Drift is an out-of-band difference between managed infrastructure and its recorded or desired configuration. An intentional HCL edit is a proposed change, not necessarily drift. A normal plan may include both. A refresh-only plan describes changes to recorded state and outputs, not corrective infrastructure changes. Not every AWS attribute or external resource is managed or detectable by Terraform.

## 3. Preflight

Use the existing `module1/lesson4a_terraform` directory and Bash-compatible shell. Do not create a new backend. Confirm the account against `expected_account_id` in your private tfvars, the backend against Gate 08, and the default workspace. Use the same authorized credentials as Gate 12. Stop if anything differs.

```bash
pwd
aws sts get-caller-identity
terraform workspace show
terraform validate
terraform state list
terraform output -raw instance_id
git status --short
```

Expect 29 managed resource instances plus data source entries. Gate 13 tag rollback and Gate 14 application validation must be complete. Never assume a resource count alone proves identity. Verify the instance belongs to your own lab VPC.

```bash
REGION=us-east-1
INSTANCE_ID=$(terraform output -raw instance_id)
aws ec2 describe-instances --region "$REGION" --instance-ids "$INSTANCE_ID" \
  --query 'Reservations[].Instances[].{ID:InstanceId,VPC:VpcId,State:State.Name,Tags:Tags}'
```

## 4. Git hygiene

Commit approved HCL, scripts, documentation, `terraform.tfvars.example`, `.gitignore` and `.terraform.lock.hcl`. The provider lock file is not the S3 state lock.

Preserve the Gate 05 ignore rules; append these if absent:

```gitignore
*.tfplan.json
*.tfstate.json
*.tfbackend
*.key
.venv/
__pycache__/
```

Existing rules must include `.terraform/`, `*.tfstate`, `*.tfstate.*`, `*.tfplan`, `*.tfvars`, `*.tfvars.json`, `backend.hcl`, `.env`, `*.pem`, crash logs, and exceptions for the example tfvars and dependency lock file. Never commit real state, saved plans, credentials, private keys, database exports or unreviewed validation evidence. Keep personal inputs in approved private storage. Ignore rules are not encryption and do not untrack files already committed.

```bash
git check-ignore terraform.tfvars backend.hcl gate15-reconcile.tfplan terraform.tfstate
git ls-files -- terraform.tfvars backend.hcl '*.tfstate' '*.tfstate.*' '*.tfplan' '*.pem' '.env'
git status --short --ignored
```

The second command should return nothing for this lab directory. Inspect the repository for additional sensitive files; these checks are not a comprehensive secret scanner. If sensitive files were tracked, stop, report and follow approved remediation; removing them in a new commit does not remove historical copies. Do not rewrite shared history without authorization.

## 5. Approved Git baseline

Use your assigned private student repository or branch, not the instructor's main branch. Review existing changes before branching. If no repository exists, ask the instructor for the assigned repository; do not initialize a nested repository blindly.

```bash
git status --short
git branch --show-current
git switch -c lab4a-gate15
```

If the branch exists, inspect it and use `git switch lab4a-gate15` only when appropriate. Stage only reviewed files that exist:

```bash
git add -- versions.tf provider.tf backend.tf variables.tf locals.tf vpc.tf subnets.tf routing.tf security_groups.tf ec2.tf outputs.tf terraform.tfvars.example .gitignore .terraform.lock.hcl
git diff --cached --stat
git diff --cached
git status --short
```

After reviewing the staged changes, commit if there are changes:

```bash
git commit -m "Establish Balerica Lab 4A infrastructure baseline"
git rev-parse HEAD
```

If nothing needs committing, record the existing approved commit. Do not push until the instructor approves the destination and contents. Do not use `git add .`, `git reset --hard`, `git clean -fdx`, or force push as troubleshooting shortcuts.

## 6. Establish convergence

```bash
terraform plan -input=false -lock-timeout=30s -detailed-exitcode
```

Exit 0 = no changes; 1 = error; 2 = proposed changes. Capture the exit code immediately with `echo $?` in an interactive shell. Stop unless exit 0. Investigate existing drift separately. Do not apply a plan merely to obtain a clean baseline.

## 7. Controlled drift change request

**G15-DRIFT-01** — instructor approval required before any AWS mutation.

- Scope: only `aws_instance.balerica_bank` in the student's account.
- Change: add temporary tag `Gate15Drift=clickops-demo` outside Terraform.
- Expected impact: metadata only; no service restart or data changes.
- Preconditions: tag absent, no external automation triggered by this tag, no concurrent deployment, approved baseline.
- Recovery: normal Terraform plan removes the tag; apply only after inspection and approval.

Never simulate drift by opening SSH, changing routes, deleting resources, stopping the instance or modifying the ledger. In a shared or production account, use a separately approved sandbox instead.

## 8. Simulate ClickOps

In EC2 Console, select the exact instance ID, verify region and VPC, open Tags, add `Gate15Drift` with value `clickops-demo`, and save. Alternatively, use the following CLI method (not both):

```bash
aws ec2 describe-tags --region "$REGION" \
  --filters "Name=resource-id,Values=$INSTANCE_ID" 'Name=key,Values=Gate15Drift'
```

If any matching tag exists, stop. After instructor approval:

```bash
aws ec2 create-tags --region "$REGION" --resources "$INSTANCE_ID" \
  --tags Key=Gate15Drift,Value=clickops-demo
aws ec2 describe-tags --region "$REGION" \
  --filters "Name=resource-id,Values=$INSTANCE_ID" 'Name=key,Values=Gate15Drift'
git diff -- ec2.tf
```

HCL remains unchanged. The actual EC2 tag differs from the approved configuration. Allow time for AWS API consistency before planning.

## 9. Detect drift without applying

```bash
terraform plan -refresh-only -input=false -lock-timeout=30s
terraform plan -input=false -lock-timeout=30s -out=gate15-reconcile.tfplan
terraform show gate15-reconcile.tfplan
```

The refresh-only preview may report the added tag as an external change. The normal plan should propose removing it from the instance in place. Do not apply the refresh-only plan: that would update recorded state without correcting the AWS tag. It does not change HCL or make an unauthorized change authorized. Do not use `terraform refresh` as a routine diagnostic; it writes refreshed state. Do not use `-refresh=false` to conceal drift.

## 10. Automated plan guard

Save as `check_gate15_plan.py`. This narrow guard accepts only the expected tag removal. It does not authorize execution. It reads plan JSON in memory; never publish raw plan JSON. Provider-computed changes may cause conservative rejection. Review all plan output manually, including output changes and drift.

```python
import json
import subprocess
import sys

ADDRESS = "aws_instance.balerica_bank"
TAG = "Gate15Drift"
VALUE = "clickops-demo"


def check(plan):
    if str(plan.get("format_version", "")).split(".")[0] != "1":
        raise ValueError("unsupported plan format")
    if plan.get("errored") or plan.get("complete") is False or plan.get("applyable") is False:
        raise ValueError("plan not ready for apply")
    changes = [r for r in plan.get("resource_changes", [])
               if r.get("mode") == "managed" and r["change"]["actions"] != ["no-op"]]
    if len(changes) != 1 or changes[0]["address"] != ADDRESS:
        raise ValueError("unexpected managed resource scope")
    c = changes[0]["change"]
    if c["actions"] != ["update"]:
        raise ValueError("expected in-place update only")
    before, after = c["before"], c["after"]
    if not before.get("id") or before["id"] != after.get("id"):
        raise ValueError("instance identity changed")
    for key in ("tags", "tags_all"):
        old, new = before.get(key), after.get(key)
        if not isinstance(old, dict) or not isinstance(new, dict):
            raise ValueError("missing tag maps")
        expected = dict(old)
        if expected.pop(TAG, None) != VALUE or expected != new:
            raise ValueError("unexpected tag change: " + key)
    omit = {"tags", "tags_all"}
    if {k:v for k,v in before.items() if k not in omit} != {k:v for k,v in after.items() if k not in omit}:
        raise ValueError("non-tag attributes changed")
    def unknown(v):
        if isinstance(v, dict):
            return any(unknown(x) for x in v.values())
        if isinstance(v, list):
            return any(unknown(x) for x in v)
        return v is True
    if unknown(c.get("after_unknown", {})):
        raise ValueError("unknown planned values require manual investigation")
    for r in plan.get("resource_drift", []):
        if r.get("address") != ADDRESS:
            raise ValueError("additional drift detected")
        d = r["change"]
        if d.get("actions") != ["update"]:
            raise ValueError("unexpected drift action")
        b, a = d["before"], d["after"]
        for key in ("tags", "tags_all"):
            expected = dict(b.get(key) or {})
            if TAG in expected:
                raise ValueError("tag already existed in baseline")
            expected[TAG] = VALUE
            if expected != a.get(key):
                raise ValueError("unexpected drift tags")
        if {k:v for k,v in b.items() if k not in omit} != {k:v for k,v in a.items() if k not in omit}:
            raise ValueError("unexpected non-tag drift")
    for output in plan.get("output_changes", {}).values():
        if output.get("actions") != ["no-op"]:
            raise ValueError("unexpected output change")


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: check_gate15_plan.py PLANFILE")
        result = subprocess.run(["terraform", "show", "-json", sys.argv[1]],
                                capture_output=True, text=True, check=True)
        check(json.loads(result.stdout))
        print("PASS: expected tag removal only; human approval required")
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        print("FAIL: plan rejected; investigate securely", type(exc).__name__)
        sys.exit(1)
```

```bash
python3 check_gate15_plan.py gate15-reconcile.tfplan
```

If rejected, stop. Do not weaken the checker to make the plan pass. Inspect the plan and consult the instructor. This is a classroom guard, not a complete production policy engine; it cannot establish whether the plan is still current or approved.

## 11. Reconcile through Terraform

Confirm no intervening changes, the same identity and approved plan. If stale or circumstances changed, regenerate and review. Only after instructor approval:

```bash
terraform apply -lock-timeout=30s gate15-reconcile.tfplan
```

Saved plans execute without a second confirmation prompt. Expected: 0 add, 1 change, 0 destroy. Never use a saved plan from another account or workspace.

## 12. Independent verification

```bash
AFTER_ID=$(terraform output -raw instance_id)
test "$AFTER_ID" = "$INSTANCE_ID" && echo 'PASS: instance identity unchanged'
aws ec2 describe-tags --region "$REGION" \
  --filters "Name=resource-id,Values=$AFTER_ID" 'Name=key,Values=Gate15Drift'
APP_URL=$(terraform output -raw application_url)
python3 check_gate14.py "$APP_URL"
terraform plan -input=false -lock-timeout=30s -detailed-exitcode
```

Expect no matching tag, unchanged instance ID, successful read-only HTTP checks, and plan exit 0. Stop on any failed check. No payment is necessary. Preserve remote state and approved HCL. Saved plans remain sensitive; dispose of obsolete plan artifacts according to course policy, not state files.

## 13. Accept or reject drift?

| Situation | Authorized response |
|---|---|
| Unapproved tag | Reconcile to approved HCL |
| Approved emergency change | Review and update HCL through Git, then plan |
| Resource deleted externally | Incident investigation; assess data loss before recreation |
| Resource created outside Terraform | Inventory and approved import or separate ownership decision |
| Unexpected replacement | Stop; assess downtime and data persistence |
| Missing state or lock conflict | Gate 07/09 incident procedure |

An approved emergency change may be incorporated into HCL after review. A refresh-only apply can record observed changes when explicitly authorized, but it cannot replace configuration review. Import associates an existing object with a Terraform address; it is not automatic discovery or blanket approval.

## 14. Git change management

Use a branch, focused diff, pull request, independent review, approved plan, controlled apply and verification. Record the commit SHA, account, workspace, plan summary, reviewer and result. Do not attach raw state or plan JSON to Jira. In CI, separate plan and apply permissions and protect the deployment environment. Bind approval to the reviewed commit and plan artifact; regenerate when stale. Serialize operations per backend key.

## 15. Drift monitoring and CloudTrail

A scheduled `terraform plan -detailed-exitcode` can detect differences without applying them. Exit 2 should generate a review event, not automatically authorize remediation. Exit 1 is an operational error. Normal plans can lock state and read APIs. Run under an approved identity and avoid concurrent deployments.

Optional audit exercise (requires CloudTrail lookup permissions):

```bash
aws cloudtrail lookup-events --region "$REGION" \
  --lookup-attributes AttributeKey=ResourceName,AttributeValue="$INSTANCE_ID" \
  --max-results 20 --query 'Events[].{Time:EventTime,Name:EventName,Actor:Username}'
```

Look for CreateTags and the later tag removal event. Event delivery can lag; absence from this query is not proof that no change occurred. Review event details securely. S3 object-level auditing requires separately configured data events as discussed in Gate 09.

## 16. Incident response

Stop mutations; preserve evidence; verify identity, region, workspace, backend and Git commit; identify the affected resources; notify the owner; assess application impact; obtain approved recovery; verify convergence and document the incident. Never conceal unauthorized changes by editing state or deleting Git history.

## 17. Sith commandments

- Thou shalt not use ClickOps to secretly change Terraform-managed infrastructure.
- Thou shalt not commit state, credentials or saved plans.
- Thou shalt not confuse a refresh-only apply with infrastructure remediation.
- Thou shalt not use `ignore_changes` to hide an incident.
- Thou shalt not auto-apply every drift alert.
- Thou shalt not erase authoritative HCL or state to silence an error.

Unauthorized deletion or manipulation may result in immediate termination under employer policy. Chewbacca expects a change record, not a confession after the outage.

## 18. Assessment and instructor answers

1. What does Git preserve? **Approved configuration history.**
2. Is Git a state backend? **No.**
3. Is the provider lock file committed? **Yes.**
4. Is the S3 lock object committed? **No.**
5. Does gitignore remove tracked secrets? **No.**
6. What is drift? **An out-of-band difference in managed infrastructure.**
7. Does refresh-only apply fix AWS? **No; it updates state/outputs.**
8. What does normal plan exit 2 mean? **Successful plan with differences.**
9. Should a drift alert auto-apply? **Not without an approved policy and scope.**
10. Why use a tag? **Low-impact metadata change in an isolated lab.**
11. Why verify the instance ID? **To detect unintended replacement.**
12. Can Terraform detect every external resource? **No.**
13. How do we accept approved drift? **Review and update configuration, plan and approve reconciliation.**
14. Why protect plan JSON? **It may expose sensitive values.**
15. What happens if state disappears? **Stop and follow incident response, not a blind apply.**

## 19. Deliverables and completion checklist

- [ ] Approved Git baseline and commit SHA recorded.
- [ ] Ignore rules and tracked-file checks reviewed.
- [ ] Initial plan exit 0.
- [ ] Approved synthetic tag drift introduced and observed.
- [ ] Refresh-only preview and normal plan compared.
- [ ] Plan guard passed and human approval recorded.
- [ ] Tag removed through Terraform; EC2 identity unchanged.
- [ ] Gate 14 read-only checks passed.
- [ ] Final plan exit 0; state preserved.
- [ ] Sanitized evidence submitted; no sensitive files committed.

## 20. References

- https://developer.hashicorp.com/terraform/cli/commands/plan
- https://developer.hashicorp.com/terraform/internals/json-format
- https://developer.hashicorp.com/terraform/language/backend/s3
- https://git-scm.com/docs/gitignore
- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/Using_Tags.html

**Next:** Gate 16 — Controlled teardown and state preservation. Do not destroy the environment until that gate is authorized.
