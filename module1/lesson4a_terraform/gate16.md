# SEIR Foundations — Module 1 | Special Lab 4A
# Gate 16 — Controlled Teardown and State Preservation

**Duration:** 90–120 minutes. **Prerequisite:** Gates 01–15 complete. **Environment:** dedicated student AWS account, us-east-1, default Terraform workspace. Bash, AWS CLI, Python 3 and Terraform 1.10+.

> FINAL SITH EXAMINATION: Destroy the authorized infrastructure. Preserve the ability to reconstruct it. The state file is not a disposable artifact.

## 1. Mission

Students will decommission the Terraform-managed Balerica Bank deployment using a reviewed saved destruction plan, independently verify AWS deletion, and preserve the S3 backend, state history, AMI and Git configuration. No new Terraform resources or student variables are required.

## 2. Scope and authorization

| Managed component | Count | Action |
|---|---:|---|
| EC2 | 1 | Destroy |
| Security group and rules | 4 | Destroy |
| Route associations | 9 | Destroy |
| Default Internet route | 1 | Destroy |
| Custom route tables | 3 | Destroy |
| Internet Gateway | 1 | Destroy |
| Subnets | 9 | Destroy |
| VPC | 1 | Destroy |
| Total | 29 | Destroy |

Preserve the S3 bucket, state object and all historical versions, personal AMI and its snapshots, existing key pair, Git history, HCL, private tfvars and backend configuration, Gate 09 demo state, and original Bash-created VPC. The AWS-created default security group, main route table and default network ACL disappear with the Terraform VPC; they are not separate managed addresses. The EC2 root volume is configured for deletion on termination. Any additional volumes require separate inventory and authorization.

## 3. Data retention and change request

Change ID: G16-TEARDOWN-01. Obtain instructor approval for the exact account, region, VPC and instance IDs, deletion of synthetic banking data, and maintenance window. Stop payment generators and other clients. Record the final Gate 14 reconciliation. If application data must survive, obtain approval for a consistent SQLite backup (SQLite backup API or quiesced application), protect it in approved private storage, and test restoration before teardown. An AMI from Gate 04 does not contain subsequent Gate 14 transactions. A Terraform state version is not a database backup. If any retention requirement is unresolved, stop.

## 4. Identity and backend preflight

Run from the existing initialized Lab 4A root. Use the same approved deployment identity and variable inputs as Gate 15. Do not run bootstrap again. Compare STS account to expected_account_id in terraform.tfvars; inspect backend.hcl privately and verify the initialized backend is the exact approved S3 bucket/key, us-east-1, encryption and lockfile enabled. If backend identity is uncertain, stop and ask the instructor; do not use reconfigure or migrate-state as a shortcut. Check that no TF_VAR, TF_CLI_ARGS, workspace, AWS profile or endpoint overrides alter the intended target. Do not print credentials.

```bash
aws sts get-caller-identity --region us-east-1
terraform workspace show
terraform version
terraform fmt -check
terraform validate
git status --short
terraform state list
```

Expect default workspace and 29 managed addresses plus possible data-source entries. Review all configuration changes against the approved Git baseline. Confirm no concurrent pipelines or operators. If initialization is genuinely required, use only the existing reviewed backend.hcl with ordinary `terraform init -backend-config=backend.hcl`.

## 5. Establish convergence

```bash
terraform plan -input=false -lock-timeout=30s -detailed-exitcode
```

Exit 0 is required. Exit 1 means error; exit 2 means changes. Investigate using Gate 15 before proceeding. Never conceal drift with refresh disabled or ignore_changes.

## 6. Capture protected evidence

Use a private directory outside the Git repository. In the same Bash session, set ACCOUNT and BUCKET from reviewed tfvars/backend.hcl; do not guess. These are temporary shell arguments, not new configuration files. Verify them against STS and the instructor's approved record. Set AMI_ID and KEY_NAME from the reviewed tfvars. Capture the original Bash VPC ID from its separate lab records if it still exists; never select by name alone.

```bash
umask 077
EVIDENCE=$(mktemp -d "$HOME/gate16-evidence.XXXXXXXX")
KEY=module1/lab4a/terraform.tfstate
REGION=us-east-1
terraform output -json > "$EVIDENCE/outputs-before.json"
terraform state list > "$EVIDENCE/addresses-before.txt"
VPC_ID=$(terraform output -raw vpc_id)
INSTANCE_ID=$(terraform output -raw instance_id)
SG_ID=$(terraform output -raw security_group_id)
IGW_ID=$(terraform output -raw internet_gateway_id)
aws ec2 describe-instances --region "$REGION" --instance-ids "$INSTANCE_ID" > "$EVIDENCE/instance-before.json"
aws ec2 describe-vpcs --region "$REGION" --vpc-ids "$VPC_ID" > "$EVIDENCE/vpc-before.json"
aws ec2 describe-network-interfaces --region "$REGION" --filters "Name=vpc-id,Values=$VPC_ID" > "$EVIDENCE/enis-before.json"
aws ec2 describe-volumes --region "$REGION" --filters "Name=attachment.instance-id,Values=$INSTANCE_ID" > "$EVIDENCE/volumes-before.json"
aws s3api head-object --region "$REGION" --bucket "$BUCKET" --key "$KEY" --expected-bucket-owner "$ACCOUNT" > "$EVIDENCE/state-before.json"
```

Check each command succeeded; stop on any error. Verify instance VPC and AMI, VPC IsDefault=false, exact account and region, expected volume deletion flags, and no unexpected ENIs, endpoints, load balancers, NAT, databases, instances or dependencies in the VPC. Inspect the AWS VPC resource map and relevant service inventories. Do not delete unmanaged dependencies. Capture exact IDs for all nine subnets and three route tables from outputs. Record the root volume ID and AMI snapshot IDs. Evidence contains infrastructure identifiers: keep private, do not commit. Do not export raw state unless an authorized recovery process requires it.

## 7. Verify backend protection

Using an authorized audit identity (separate from the deployment identity if necessary):

```bash
aws s3api get-bucket-versioning --region "$REGION" --bucket "$BUCKET" --expected-bucket-owner "$ACCOUNT"
aws s3api list-object-versions --region "$REGION" --bucket "$BUCKET" --prefix "$KEY" --expected-bucket-owner "$ACCOUNT" > "$EVIDENCE/versions-before.json"
```

Expect versioning Enabled and a current non-delete-marker version for the exact state key. Filter exact Key, not merely prefix (lock objects share the prefix). Audit identity needs ListBucketVersions and relevant read permissions; do not broaden the deployment role. Verify AMI available, its snapshots present, key pair present, and original Bash VPC present if applicable. Preserve evidence of their exact IDs. Return to the approved deployment identity before planning.

## 8. Destruction dependency graph

```mermaid
graph TD
 A[EC2] --> B[Security group rules and group]
 A --> C[Public routing dependencies]
 C --> D[Route associations and default route]
 D --> E[Custom route tables and IGW]
 D --> F[Subnets]
 B --> G[VPC]
 E --> G
 F --> G
```

Arrows show illustrative teardown prerequisites, not a guaranteed serial schedule. Terraform reverses dependencies and can execute independent deletions concurrently. The backend and data-source AMI/key pair are outside this managed graph.

## 9. Generate the destruction plan

```bash
terraform plan -destroy -input=false -lock-timeout=30s -out="$EVIDENCE/gate16-destroy.tfplan"
terraform show "$EVIDENCE/gate16-destroy.tfplan"
```

Expected: **0 to add, 0 to change, 29 to destroy.** Outputs will be removed. Data-source reads are not infrastructure deletions. Inspect every resource address and physical ID. A saved plan may contain sensitive values; keep it private. Do not use -target, -lock=false, -auto-approve or a direct destroy command in this exercise.

## 10. Automated destruction plan guard

Save as `check_gate16_plan.py` in the lab root. This read-only checker invokes Terraform to inspect the saved plan, requires the exact expected address set and checks key physical identities against the preflight outputs. It does not grant approval or replace human inspection.

```python
import json
import re
import subprocess
import sys
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(plan, outputs):
    def value(name):
        return outputs[name]['value']

    expected = {
        'aws_vpc.balerica': value('vpc_id'),
        'aws_internet_gateway.balerica': value('internet_gateway_id'),
        'aws_instance.balerica_bank': value('instance_id'),
        'aws_security_group.balerica_app': value('security_group_id'),
        'aws_route.public_internet': None,
        'aws_vpc_security_group_ingress_rule.ssh': None,
        'aws_vpc_security_group_ingress_rule.application': None,
        'aws_vpc_security_group_egress_rule.ipv4': None,
    }
    for tier in ('public', 'private1', 'private2'):
        table = value(f'{tier}_route_table_id')
        expected[f'aws_route_table.{tier}'] = table
        subnets = value(f'{tier}_subnet_ids')
        require(len(subnets) == 3, f'{tier}: expected three subnets')
        for az, subnet in subnets.items():
            require(re.fullmatch(r'us-east-1[a-f]', az), 'Unexpected AZ')
            suffix = json.dumps(az)
            expected[f'aws_subnet.{tier}[{suffix}]'] = subnet
            expected[f'aws_route_table_association.{tier}[{suffix}]'] = None
    require(len(expected) == 29, 'Expected 29 managed addresses')
    require(not plan.get('errored', False), 'Plan contains errors')
    require(plan.get('complete', True), 'Plan is incomplete')
    require(plan.get('applyable', True), 'Plan is not applyable')
    require(not plan.get('resource_drift'), 'Unexpected drift; investigate')
    require(not plan.get('deferred_changes'), 'Deferred changes present')
    seen = set()
    for resource in plan.get('resource_changes', []):
        address = resource['address']
        change = resource['change']
        actions = change['actions']
        if resource['mode'] == 'data':
            require(actions in (['read'], ['no-op'], ['delete']),
                    'Unexpected data-source action')
            continue
        require(resource['mode'] == 'managed', 'Unexpected resource mode')
        require(address in expected and address not in seen,
                f'Unexpected or duplicate address: {address}')
        require(actions == ['delete'], f'Not delete-only: {address}')
        before = change['before']
        require(isinstance(before, dict) and change['after'] is None,
                f'Unexpected change values: {address}')
        if expected[address] is not None:
            require(before.get('id') == expected[address],
                    f'Physical ID mismatch: {address}')
        for tier in ('public', 'private1', 'private2'):
            prefix = f'aws_route_table_association.{tier}['
            if address.startswith(prefix):
                az = json.loads(address[len(prefix):-1])
                require(before.get('subnet_id') == value(f'{tier}_subnet_ids')[az],
                        f'Association subnet mismatch: {address}')
                require(before.get('route_table_id') == value(f'{tier}_route_table_id'),
                        f'Association table mismatch: {address}')
        if address == 'aws_route.public_internet':
            require(before.get('route_table_id') == value('public_route_table_id')
                    and before.get('gateway_id') == value('internet_gateway_id')
                    and before.get('destination_cidr_block') == '0.0.0.0/0',
                    'Default route mismatch')
        if address.startswith('aws_vpc_security_group_'):
            require(before.get('security_group_id') == value('security_group_id'),
                    'Security group rule mismatch')
        seen.add(address)
    require(seen == set(expected), 'Missing expected managed resources')
    print('PASS: 29 exact managed addresses, delete-only; human approval required')


if __name__ == '__main__':
    try:
        if len(sys.argv) != 3:
            raise ValueError('Usage: check_gate16_plan.py PLAN OUTPUTS_JSON')
        result = subprocess.run(['terraform', 'show', '-json', sys.argv[1]],
                                check=True, capture_output=True, text=True)
        check(json.loads(result.stdout), json.loads(Path(sys.argv[2]).read_text()))
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        sys.exit(1)
```

```bash
python3 check_gate16_plan.py "$EVIDENCE/gate16-destroy.tfplan" "$EVIDENCE/outputs-before.json"
sha256sum "$EVIDENCE/gate16-destroy.tfplan" # macOS: shasum -a 256
```

Record the digest with the approved change record. A guard failure means stop, not weaken the guard. This is a lab-specific checker, not a comprehensive policy engine. It cannot establish account ownership, data retention, absence of unmanaged dependencies, or future changes after planning.

## 11. Human approval checkpoint

Instructor reviews identity, physical IDs, 29 deletions, data retention, protected resources and plan digest. Record approver, UTC time, change ID and exact digest. Do not run the next command without approval. Verify the digest again immediately before applying. Recheck identity and workspace. If the plan becomes stale, the environment changes or approval expires, generate and review a new plan. No other operator should modify the environment between plan and apply.

## 12. Execute the approved plan

```bash
terraform apply -input=false -lock-timeout=30s "$EVIDENCE/gate16-destroy.tfplan"
```

Saved-plan apply does not ask for a second approval. Expected successful summary: `Apply complete! Resources: 0 added, 0 changed, 29 destroyed.` If interrupted or partially failed, preserve state and logs, investigate the actual AWS inventory, and generate a new approved destruction plan for the remaining resources. Do not blindly replay the old plan. Do not force-unlock a live operation.

## 13. Verify Terraform state

```bash
terraform state list
terraform output -json
```

Expect no managed addresses and an empty output object. Data-source records, if any, are not managed infrastructure. An error reading state is NOT proof that it is empty. Confirm the remote object still exists and has a current version. Do not delete the empty state.

## 14. Independent AWS verification

Use captured IDs, not resource names or post-destroy outputs. AWS deletion is eventually consistent. Check the instance is terminated (or no longer returned after retention), root volume no longer exists, and exact VPC, SG, IGW, subnets and route tables are gone. For example:

```bash
aws ec2 describe-instances --region "$REGION" --filters "Name=instance-id,Values=$INSTANCE_ID" --query 'Reservations[].Instances[].[InstanceId,State.Name]'
aws ec2 describe-vpcs --region "$REGION" --filters "Name=vpc-id,Values=$VPC_ID" --query 'Vpcs[].VpcId'
aws ec2 describe-subnets --region "$REGION" --filters "Name=vpc-id,Values=$VPC_ID" --query 'Subnets[].SubnetId'
aws ec2 describe-route-tables --region "$REGION" --filters "Name=vpc-id,Values=$VPC_ID" --query 'RouteTables[].RouteTableId'
aws ec2 describe-security-groups --region "$REGION" --filters "Name=group-id,Values=$SG_ID" --query 'SecurityGroups[].GroupId'
aws ec2 describe-internet-gateways --region "$REGION" --filters "Name=internet-gateway-id,Values=$IGW_ID" --query 'InternetGateways[].InternetGatewayId'
```

All network queries should return empty arrays; instance query may return terminated. Repeat with the captured exact subnet and route table IDs if necessary. Verify root volume using `describe-volumes --filters Name=volume-id,Values=...` with the captured ID; expect no result. Check for residual ENIs and unexpected billable resources. AccessDenied, network errors and wrong-region queries are not deletion evidence. Investigate unexpected survivors without deleting them manually.

## 15. Verify preservation

```bash
aws s3api head-object --region "$REGION" --bucket "$BUCKET" --key "$KEY" --expected-bucket-owner "$ACCOUNT" > "$EVIDENCE/state-after.json"
aws ec2 describe-images --region "$REGION" --owners self --image-ids "$AMI_ID"
aws ec2 describe-key-pairs --region "$REGION" --key-names "$KEY_NAME"
git status --short
```

With the authorized audit identity, repeat bucket versioning and list-object-versions commands from section 7 into versions-after.json. Compare exact state-key version IDs: the pre-teardown current version must remain present, the new current version must be readable, and versioning must remain Enabled. A normal lockfile release can remove the current lock object; this is not deletion of the state object. Verify original AMI snapshot IDs and original Bash VPC if applicable. Preserve Gate 09 demo state. Do not restore an old state version to make resources reappear. Verify HCL and Git history remain intact.

## 16. The final convergence paradox

```bash
terraform plan -destroy -input=false -lock-timeout=30s -detailed-exitcode
```

Expect exit 0: nothing remains to destroy. Then, for demonstration only:

```bash
terraform plan -input=false -lock-timeout=30s -detailed-exitcode
```

Expect exit 2 and 29 additions under the original configuration, assuming the AMI, key pair, inputs and permissions remain valid. This is correct: HCL still declares the desired infrastructure. **Do not apply this normal plan.** The lab is decommissioned, not converged toward the original deployment. Disable any scheduled deployment pipeline for this environment with authorization. A future rebuild requires a fresh approved plan; it creates new physical IDs and restores only the AMI's captured application data, not later transactions.

## 17. Troubleshooting and incident response

| Symptom | Required response |
|---|---|
| Unexpected resource in plan | Stop and verify scope/state/configuration |
| DependencyViolation | Identify remaining dependencies and their owners; escalate |
| AccessDenied | Request scoped authorized permission; never attach AdministratorAccess |
| State lock conflict | Identify active operator; wait or escalate |
| Stale saved plan | Replan, review and reapprove |
| Missing state object | Stop; preserve evidence and follow Gate 07 |
| Partial destroy | Inventory remaining resources and plan again |
| Unexpected volume remains | Investigate retention and ownership before action |
| Normal plan proposes recreation | Expected; do not apply |

## 18. Sith commandments

- Thou shalt not delete the S3 state bucket to celebrate a successful teardown.
- Thou shalt not delete HCL, tfvars, backend configuration or Git history to make a plan empty.
- Thou shalt not use state rm to pretend that an AWS resource was destroyed.
- Thou shalt not restore old state to resurrect a deleted EC2 instance.
- Thou shalt not delete the personal AMI, snapshots or original Bash VPC as collateral damage.
- Thou shalt not mistake an API error for proof of deletion.
- Thou shalt not execute a destruction plan without approval.

Unauthorized state or configuration destruction is a serious infrastructure incident and may result in immediate termination under employer policy. Technical capability is not operational authority. Chewbacca demands evidence, not excuses.

## 19. Final assessment — instructor answers

1. Why 29 deletions? The managed resources created in Gates 10–12 total 29.
2. Why not delete S3? It is an independently managed backend and historical record.
3. Does deleting state delete AWS? No; it loses management mappings.
4. Does deleting HCL safely decommission AWS? No; it can propose deletion or break configuration.
5. Why save the plan? To inspect and approve a specific proposed operation.
6. Does saved-plan apply prompt again? No.
7. Why capture outputs first? Destruction removes them; exact IDs support independent verification.
8. Why preserve AMI snapshots? The source image is needed for future reconstruction.
9. Does AMI preserve later payments? No; only captured image data.
10. Why does normal plan propose creation afterward? The desired HCL remains intact.
11. Why does destroy plan return zero afterward? No managed infrastructure remains to delete.
12. Is a terminated instance immediately absent from AWS API? Not necessarily.
13. Does state versioning restore a database? No.
14. What if destruction partially fails? Preserve evidence, investigate, replan and obtain approval.
15. Can an automated guard authorize deletion? No; approval is a separate governance decision.

## 20. Deliverables and graduation checklist

- [ ] Approved scope and data retention decision recorded.
- [ ] Identity, backend, workspace and baseline verified.
- [ ] Protected pre-teardown evidence captured.
- [ ] Exact 29-delete plan reviewed, checker passed, digest approved.
- [ ] Approved saved plan applied successfully.
- [ ] AWS deletion independently verified by exact IDs.
- [ ] Remote state readable, previous versions retained, versioning enabled.
- [ ] AMI, snapshots, key pair, Bash VPC (if present), demo state and Git/HCL preserved.
- [ ] Destroy plan exit 0; normal recreation plan exit 2, not applied.
- [ ] Evidence sanitized for instructor submission; sensitive originals retained only in approved private storage.
- [ ] No unauthorized residual resources or unresolved incidents.

Submit the change record, sanitized plan summary, checker result, before/after inventory, state version metadata and final Git status. Do not submit raw state, binary plans, credentials or database exports. S3 storage and AMI snapshots may still incur charges; preserve them for later labs under the instructor's retention policy. Gate 16 does not authorize backend retirement.

**Graduation:** All 16 gates complete. The student can build, validate, govern, decommission and reconstruct a Terraform-managed application environment. Next: Lab 5 — Aurora PostgreSQL migration. Rebuild the approved application network first if needed.

## 21. Official references

- https://developer.hashicorp.com/terraform/cli/commands/plan
- https://developer.hashicorp.com/terraform/cli/commands/apply
- https://developer.hashicorp.com/terraform/internals/json-format
- https://developer.hashicorp.com/terraform/language/backend/s3
- https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html
- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html
