# SEIR Foundations — Module 1
## Special Lab 4A | Gate 07 — Terraform State and Professional Conduct

**Estimated duration:** 90 minutes  
**Prerequisites:** Gates 01–06  
**Deployment:** None. Offline exercises only.  
**Next gate:** S3 remote backend bootstrap.

## 1. Learning objectives

By the end of this gate, students must explain state, resource identity, drift, remote backends, locking, sensitive data, configuration protection, change authorization and incident response. Students must distinguish inspection commands from state-changing commands and explain why deleting state is not a recovery strategy.

## 2. The three realities of Terraform

| Reality | Location | Purpose |
|---|---|---|
| Desired infrastructure | HCL configuration | Describes what should exist |
| Recorded infrastructure | Terraform state | Associates resource addresses with remote objects and records attributes |
| Actual infrastructure | AWS | Contains the running infrastructure |

State is not merely a cache. It is an operational record required for Terraform to manage existing objects reliably. State is not a complete inventory of AWS, a database backup or a replacement for source control.

```mermaid
flowchart TD
    A[Approved HCL configuration] --> B[Terraform Core]
    B <--> C[Protected S3 state]
    B <--> D[AWS provider]
    D <--> E[Actual AWS infrastructure]
```

Terraform normally reads managed remote objects during planning, compares their observed attributes with configuration, and proposes actions. Providers and lifecycle rules influence the result. Terraform does not automatically reconcile every resource in an AWS account.

## 3. Resource identity

Consider this instructional excerpt, not a file to add to the project yet:

```hcl
resource "aws_vpc" "balerica" {
  cidr_block = local.vpc_cidr
  tags = { Name = "balerica-vpc" }
}
```

| Identifier | Example |
|---|---|
| Terraform resource address | `aws_vpc.balerica` |
| AWS object ID | `vpc-0123456789abcdef0` (fictional) |
| AWS Name tag | `balerica-vpc` |

The Name tag is not a unique identity. Two VPCs may have identical Name tags. Terraform does not adopt an existing VPC merely because its name matches the HCL.

## 4. What state contains

The following is a simplified teaching representation, not a valid state file to upload or edit:

```json
{
  "version": 4,
  "serial": 12,
  "lineage": "illustrative-state-lineage",
  "resources": [
    {
      "mode": "managed",
      "type": "aws_vpc",
      "name": "balerica",
      "instances": [{"attributes": {"id": "vpc-0123456789abcdef0", "cidr_block": "10.20.0.0/16"}}]
    }
  ]
}
```

- Version: internal state format version, not the Terraform CLI version.
- Serial: revision counter within a state history.
- Lineage: identifier distinguishing independent state histories.
- Resources: recorded managed resources and potentially data source results, provider associations and attributes.

Real state includes additional metadata. Its internal JSON format is not a stable application interface. Never construct or edit state JSON manually as a routine operation.

## 5. Balerica Bank state ownership

Our future state will track the custom VPC, nine subnets, internet gateway, route tables, route associations, security group and EC2 instance. Exact addresses will be established in Gates 10–12.

The personal AMI is an independently managed image referenced through a data source. Reading its information does not transfer lifecycle ownership. The S3 backend bucket is bootstrapped separately and is not part of the application stack's managed resources.

The application SQLite database is not backed up by Terraform state. Destroying an EC2 instance can destroy its root volume and local application data, depending on volume settings. Preserve application data separately when required.

## 6. What happens when state disappears?

Imagine the Balerica VPC and EC2 instance exist in AWS, but the state mapping is lost. The AWS resources continue running. Terraform may propose creating replacement objects because it no longer has their recorded identities. Creation might succeed, fail due to conflicts or quotas, or generate additional costs. Existing infrastructure may become unmanaged.

```mermaid
flowchart LR
    A[State mapping lost] --> B[Existing AWS objects remain]
    A --> C[Terraform lacks recorded identity]
    C --> D[Possible duplicate creation or errors]
    B --> E[Operational incident]
    D --> E
```

Deleting state does not reset AWS. Do not apply a plan against unexpectedly empty state. Stop and escalate.

## 7. What happens when HCL disappears?

If a managed resource block is removed from otherwise valid configuration, Terraform may propose destroying its corresponding object. If the removal leaves invalid references, validation or planning may fail instead. Deleting a local checkout does not itself delete AWS infrastructure, but losing authoritative configuration threatens reproducibility and recovery.

Preserve the authoritative repository, approved revision, dependency lock file and deployment records. An authorized, recoverable disposable checkout may be removed under organizational policy; this is not permission to erase authoritative HCL or uncommitted work.

## 8. Drift and reconciliation

Drift occurs when actual infrastructure differs from its expected configuration or recorded attributes. Example: an operator changes an EC2 security group in the AWS console without updating HCL.

A normal plan may propose restoring the configured settings. A refresh-only plan proposes updating recorded state and outputs to reflect observed remote changes, without proposing ordinary infrastructure modifications. Applying a refresh-only plan writes state; it does not make the HCL match the new reality.

Do not automatically accept drift. Determine whether the change was approved, whether it is an incident, and which configuration is authorized. Review the plan and obtain approval before reconciliation.

## 9. Local versus remote state

| Property | Local backend | S3 backend |
|---|---|---|
| Storage | Local state file | S3 object |
| Collaboration | Limited | Shared controlled access |
| Locking | Local filesystem mechanisms | Native S3 lockfile when enabled |
| Recovery | Depends on local backups | Version history when enabled |
| Security | Host filesystem controls | IAM, bucket policy, encryption and auditing |

Our project uses Terraform 1.10+ and native S3 locking. Gate 08 will create the backend separately; Gate 09 will establish and verify its protections. No state object should be assumed to exist before Terraform first writes state.

## 10. S3 architecture preview

```mermaid
flowchart TD
    A[Authorized engineer] --> B[Terraform CLI]
    B --> C[AWS provider]
    C --> D[Balerica VPC and EC2]
    B --> E[Separately managed S3 backend]
    E --> F[State object]
    E --> G[Temporary lock object]
    E --> H[Version history]
```

Proposed state key: `module1/lab4a/terraform.tfstate`. The corresponding lock object ends in `.tflock`. This fixed key assumes separate student accounts or otherwise isolated backend buckets. A shared account requires unique state namespaces and appropriate IAM boundaries before deployment.

Backend authentication is separate from provider configuration. The provider account guard does not protect the backend automatically. Verify both identities and backend location. Backend configuration cannot directly reference ordinary Terraform input variables; Gate 08 will generate backend configuration from approved inputs.

## 11. Locking is not authorization

A state lock coordinates cooperating Terraform operations. It does not prevent someone with direct S3 permissions from modifying objects or someone with AWS permissions from changing infrastructure manually.

Do not bypass a lock because a deployment is slow. Identify the lock holder, operation and status. An authorized recovery operator may release a confirmed stale lock only after verifying that no active writer remains and obtaining approval.

| File | Purpose |
|---|---|
| `.terraform.lock.hcl` | Provider versions and checksums; commit to Git |
| `terraform.tfstate.tflock` | S3 state operation lock; temporary backend object |

Deleting the first does not release the second.

## 12. State is sensitive

State and saved plans may contain credentials, private addresses, resource metadata or application secrets. Marking an output `sensitive = true` redacts ordinary display; it does not guarantee removal from state or saved plans.

Never commit state, plans, credentials or private keys. Never paste raw state into Slack, Jira, AI chat or public troubleshooting forums. Share only approved, redacted evidence. Protect state backups with the same controls as active state.

S3 controls will include encryption, Block Public Access, versioning, least privilege, TLS and appropriate auditing. Versioning is a recovery aid, not a substitute for authorization. Ordinary deployment identities should not have permission to delete state objects or their historical versions. Native locking requires narrowly scoped deletion permission for the lock object.

## 13. Command classification

These commands are reference material. Do not execute them against the Balerica project in this gate: its backend has not been initialized.

| Command | Classification | Meaning |
|---|---|---|
| `terraform fmt -check` | Local inspection | Check formatting |
| `terraform validate` | Local configuration check | Validate initialized configuration |
| `terraform state list` | State inspection | List recorded addresses |
| `terraform state show ADDRESS` | Sensitive inspection | Display recorded attributes |
| `terraform state pull` | Sensitive inspection | Retrieve raw state |
| `terraform plan` | Planning | Read infrastructure, normally acquire lock, propose actions |
| `terraform plan -refresh-only` | Planning | Propose state reconciliation |
| `terraform apply` | Controlled change | Execute approved plan and write state |
| `terraform apply -refresh-only` | Controlled state change | Record observed changes |
| `terraform import` | Controlled state change | Associate an existing object with an address |
| `terraform destroy` | Destructive change | Destroy managed infrastructure in scope |
| `terraform state mv` | Restricted | Change recorded resource address |
| `terraform state rm` | Restricted | Remove mapping without deleting remote object |
| `terraform state push` | Restricted recovery | Write supplied state |
| `terraform force-unlock LOCK_ID` | Restricted recovery | Release a lock |

Inspection still requires authorized access. Planning is not entirely side-effect-free: it can call APIs, evaluate data sources, acquire locks and write a saved plan if requested. Never treat a plan file as public information.

## 14. Reading a plan

| Symbol | Meaning |
|---|---|
| `+` | Create |
| `~` | Update in place |
| `-` | Destroy |
| `-/+` | Destroy then create replacement |
| `+/-` | Create replacement then destroy old object |

Example (fictional):

```text
# aws_instance.balerica_bank must be replaced
-/+ resource "aws_instance" "balerica_bank" {
      ~ ami = "ami-OLD" -> "ami-NEW" # forces replacement
    }
Plan: 1 to add, 0 to change, 1 to destroy.
```

One addition and one destruction are not a harmless update. Replacement may interrupt service and lose local data. Inspect the complete plan, dependencies and approved scope. Never apply an unexpected replacement.

## 15. Mandatory professional conduct — The Sith commandments

1. Thou shalt not delete authoritative Terraform state without explicit authorization.
2. Thou shalt not manually manipulate state to make an error disappear.
3. Thou shalt not erase authoritative HCL or its approved history.
4. Thou shalt not bypass state locks or disable security controls.
5. Thou shalt not approve an unread plan.
6. Thou shalt not deploy into an unverified account, region or backend.
7. Thou shalt not commit or disclose secrets, state or saved plans.
8. Thou shalt not destroy resources outside approved scope.
9. Thou shalt not confuse IAM permissions with operational authority.
10. Thou shalt not blame Terraform, AWS or an AI assistant for an unauthorized command thou executed.

**Unauthorized deletion or manipulation of authoritative state or configuration is a critical infrastructure incident. Depending on employer policy and circumstances, it can result in immediate termination.** In this course, such actions against shared or protected infrastructure are prohibited.

An AI-generated command is not an approved change request. A successful API response is not proof that an action was authorized. Your frustration is not an emergency change procedure.

Chewbacca is watching.

## 16. Enterprise change workflow

```mermaid
flowchart TD
    A[Change request] --> B[Approved configuration revision]
    B --> C[Verify identity and backend]
    C --> D[Generate plan]
    D --> E{Expected scope and approved?}
    E -- No --> F[Stop and investigate]
    E -- Yes --> G[Authorized apply]
    G --> H[Verify service and record outcome]
```

A change record should identify owner, account, region, backend key, configuration revision, expected actions, impact, approval, recovery strategy and verification evidence. A saved plan must be protected, tied to the approved revision and regenerated/reviewed if circumstances change. A rollback is not necessarily a simple reverse apply; data and replacements require separate recovery planning.

## 17. Incident response runbook

If state is missing, unexpectedly empty, locked, inaccessible or inconsistent:

1. Stop all deployment attempts. Do not run apply, destroy, import or state mutation commands.
2. Notify the infrastructure owner or incident lead; coordinate suspension of automated writers.
3. Record the error, timestamp, authorized identity, region, backend bucket/key, workspace and configuration revision. Redact secrets.
4. Verify account and backend selection using approved read-only procedures. Check whether the apparent loss is actually a wrong workspace, wrong key or access failure.
5. Preserve current evidence and available state versions. Do not overwrite them.
6. Have the authorized recovery team inspect version history, state lineage, serial, configuration history and actual AWS objects.
7. Obtain an approved recovery plan. Recovery may involve restoring an appropriate S3 version or carefully importing objects, but neither is a universal fix.
8. Validate recovered mappings and review a fresh plan before allowing any writes to infrastructure.
9. Document root cause, impact, remediation and preventive controls.

Do not restore an arbitrary older state version simply because it exists. It may omit resources created later or contain obsolete identities. State recovery and application data recovery are separate activities.

## 18. Offline practical exercise — State detective

Work in a separate directory named `gate07-offline`. Do not copy real state into it. Create `state-model.json` (not `terraform.tfstate`) containing the following fictional model:

```json
{
  "recorded": {"aws_vpc.balerica": "vpc-DEMO1", "aws_instance.balerica_bank": "i-DEMO1"},
  "actual": {"vpc-DEMO1": "balerica-vpc", "i-DEMO1": "balerica-bank", "vpc-DEMO2": "balerica-vpc"}
}
```

Read the file with `cat state-model.json` or PowerShell `Get-Content state-model.json`. No Terraform commands are needed. Identify the managed VPC, the untracked VPC, and why the Name tag cannot distinguish ownership. On paper, simulate loss of the `recorded` mapping. Explain why the actual objects still exist. Do not create a real state file from this model.

## 19. Student assessment

Answer in `gate07_answers.md` using fictional identifiers only.

1. Define the three realities of Terraform.
2. Distinguish a resource address, AWS ID and Name tag.
3. Does deleting state delete EC2? Explain.
4. What may happen if a resource block is removed from valid HCL?
5. What is drift? Give a Balerica example.
6. Does a refresh-only apply change HCL?
7. Explain the difference between the two lock files.
8. Does `sensitive = true` remove values from state?
9. Does the AWS provider account guard automatically guard the S3 backend?
10. Why must state and AMI lifecycle be independent of application teardown?
11. Interpret the replacement plan in Section 14.
12. A colleague asks you to delete state to fix an error. What do you do?
13. In the offline model, which VPC is untracked?
14. Why is restoring yesterday's state not automatically safe?
15. Does administrator access authorize an unapproved change?

## 20. Instructor answer key

1. Desired HCL, recorded state, actual AWS objects.
2. Logical Terraform identity, remote object identity, mutable human-readable tag.
3. No; the mapping is lost while the instance can continue running.
4. Terraform may propose destruction; invalid references can instead cause errors.
5. Difference between expected/recorded attributes and actual infrastructure; e.g. an out-of-band security group edit.
6. No. It updates state/outputs to reflect observations.
7. Provider dependency lock versus temporary backend operation lock.
8. No. It mainly controls ordinary display.
9. No. Backend identity and configuration require separate verification.
10. Preserve operational records and reusable images independently of managed application resources.
11. One replacement, potentially downtime and local data loss; require review and approval.
12. Stop, preserve evidence, verify scope and escalate; no deletion or apply.
13. `vpc-DEMO2`; identical Name tags do not establish ownership.
14. It may have stale mappings or omit newer objects; compare history and actual infrastructure under approved recovery.
15. No. Technical permissions are distinct from operational authority.

## 21. Gate completion criteria

- [ ] Explain state without describing it as a disposable cache.
- [ ] Explain why missing state does not remove AWS infrastructure.
- [ ] Distinguish provider locking from state locking.
- [ ] Classify inspection, planning, controlled change and restricted recovery commands.
- [ ] Interpret replacement and destruction plans.
- [ ] Complete the offline exercise and all fifteen questions.
- [ ] Submit `gate07_answers.md` without real state, credentials or private infrastructure identifiers.
- [ ] Confirm no AWS deployment or real state mutation occurred.

Mandatory exit statement:

> I understand that Terraform state is a protected operational record. I will preserve authoritative configuration, verify the deployment scope, review plans and obtain authorization before infrastructure or state changes. If state is missing or inconsistent, I will stop and escalate rather than improvise destructive recovery.

## 22. Official reading

- [Terraform state](https://developer.hashicorp.com/terraform/language/state)
- [Purpose of state](https://developer.hashicorp.com/terraform/language/state/purpose)
- [Sensitive data in state](https://developer.hashicorp.com/terraform/language/state/sensitive-data)
- [State locking](https://developer.hashicorp.com/terraform/language/state/locking)
- [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [Dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock)

**Next: Gate 08 — S3 Remote Backend Bootstrap.**
