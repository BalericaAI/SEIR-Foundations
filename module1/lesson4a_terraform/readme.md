# SEIR Foundations — Module 1
## Special Lab 4A: Terraform Foundations

**Prerequisite:** Completion of Lab 4 — Cloud Network Automation Scripting (the Bash VPC lab).  
**Region:** us-east-1 | **Minimum Terraform version:** 1.10 | **AWS account:** personal authorized training account only.  
**Estimated total time:** 25–35 hours across 16 gates.

---

## Purpose

In Lab 4 you built the Balerica Bank network using AWS CLI and Bash — specifying every operation in order, capturing IDs, and managing dependencies yourself. This lab re-implements the same network using Terraform's declarative model, adds a fully secured remote state backend, deploys the Balerica Bank EC2 instance from your personal AMI, and teaches you to validate, govern, and safely tear down the deployment.

By the end of Gate 16 you will be able to build, change, validate, detect drift, and decommission a Terraform-managed AWS environment using reviewed saved plans and remote state under version control.

---

## Prerequisites

Before starting Gate 01:

- Lab 4 (Bash VPC) complete — you understand the Balerica Bank network architecture and have created the VPC at least once manually.
- A working Balerica Bank EC2 instance (or the ability to restore one) — Gate 04 will capture it as a personal AMI.
- An authorized personal AWS training account in us-east-1.
- Basic familiarity with IP addressing and CIDR notation. See `../lesson4_vpc/RFC_1918_Explanation.md` and the Lab 4 homework for a refresher.
- Git installed and a personal student repository or branch assigned by the instructor.
- Run the following script: 


**For Windows users:** You should run Git Bash as an administrator. 

Run this command: 
```bash
curl https://raw.githubusercontent.com/aaron-dm-mcdonald/class8-notes/refs/heads/main/terraform/terraform-basics/assets/check.sh | bash
```

If you get a revocation error, run this instead:
```bash
curl --ssl-no-revoke https://raw.githubusercontent.com/aaron-dm-mcdonald/class8-notes/refs/heads/main/terraform/terraform-basics/assets/check.sh | bash
```

### What the script does

The script checks the following: 
- AWS CLI installed, configured and authenticated 
- Terraform binary is installed and up to date
- TheoWAF folder present at `~/Documents/TheoWAF/class8/SEIR_Foundations/AWS/Terraform`
- Creates a .gitignore file

It will create the TheoWAF folder structure if needed and will download a .gitignore file configured for Terraform projects.

---

## Repository layout

This lab lives at `module1/lesson4a_terraform/` in the course repository. Gates are individual Markdown files:

```
module1/lesson4a_terraform/
├── readme.md          ← you are here
├── gate01.md – gate16.md
```

Your working Terraform project will be created inside your personal course repository at `module1/lesson4a_terraform/` as you progress through the gates. Do not create the project directory until Gate 05 instructs you to.

---

## Gate Index

| Gate | Title | Duration | AWS resources created |
|---:|---|---|---|
| 01 | Declarative versus Imperative Programming | 45–60 min | None |
| 02 | Terraform Architecture and Providers | 60–75 min | None |
| 03 | Terraform Installation and AWS Authentication | 60–90 min | None (read-only smoke test) |
| 04 | Personal Balerica Bank AMI Preparation | 75–120 min + imaging | AMI + EBS snapshots |
| 05 | Terraform Project Structure and HCL | 60–90 min | None |
| 06 | Variables, Types, Validation and Locals | 75–90 min | None |
| 07 | Terraform State and Professional Conduct | 90 min | None |
| 08 | S3 Remote Backend Bootstrap | 75–100 min | S3 bucket (backend only) |
| 09 | State Locking, Versioning and Security | 90–120 min | Demo state object (temporary) |
| 10 | VPC and Dynamic Subnet Creation | 75–90 min | 1 VPC + 9 subnets |
| 11 | Internet Gateway and Route Tables | 75–90 min | 1 IGW + 3 route tables + 9 associations + 1 route |
| 12 | Security Groups and EC2 Deployment | 90 min | 1 EC2 + 1 SG + 3 rules |
| 13 | Terraform Commands and Execution Plans | 90–120 min | Tag change only (no new resources) |
| 14 | Balerica Bank Application Validation | 90–120 min | None |
| 15 | Git, Configuration Management and Drift | 90–120 min | Tag change only |
| 16 | Controlled Teardown and State Preservation | 90–120 min | Destroys all 29 managed resources |

**Cumulative managed resource count after Gate 16:** 0 (all destroyed). The S3 backend bucket, your personal AMI, its EBS snapshots, and your original Bash-created VPC are **not** managed by this Terraform project and are **not** destroyed in Gate 16.

---

## How to navigate the gates

1. **Work in order.** Each gate lists its prerequisites explicitly. Gates 01–06 are conceptual and produce no AWS resources; complete them before touching Gate 07 or later.
2. **One working directory, throughout.** Gate 05 creates the project at `module1/lesson4a_terraform/`. All subsequent gates add files to or run commands in that same directory. Do not create a fresh directory per gate.
3. **Read the full gate before running any commands.** Each gate includes a preflight checklist, learning objectives, instructor answer keys, and a completion checklist. The completion checklist is the exit criterion for that gate.
4. **Never apply a plan you have not reviewed.** Every gate that changes AWS infrastructure requires a saved plan (`-out=FILE`), human review, and instructor approval before `terraform apply`.
5. **Submit per-gate answers.** Each gate asks for a `gateNN_answers.md` file in your student repository. Do not include credentials, state, saved plans or private configuration in any submission.

---

## What you will build

A complete Terraform-managed deployment of the Balerica Bank application:

| Component | Detail |
|---|---|
| VPC | `10.20.0.0/16`, DNS enabled, non-default |
| Subnets | 9 × /24 across 3 AZs (public, private 1, private 2 tiers) |
| Internet Gateway | Attached to custom VPC |
| Route tables | Public (default route to IGW) + 2 private (local only) |
| Security group | TCP 22 + TCP 8000 from your authorized /32 only |
| EC2 instance | t3.micro, your personal AMI, IMDSv2 required, encrypted root |
| Remote state | Versioned, encrypted S3 bucket with native state locking |

---

## Cost awareness

Gates 01–09 incur no or minimal charges (S3 storage and requests only from Gate 08 onward). Gates 10–15 run a live EC2 instance with a public IPv4 address in a custom VPC — these have hourly charges. Gate 16 destroys all application resources. The S3 backend bucket incurs storage charges; retain it per the instructor's retention policy for later labs.

**Do not leave the EC2 instance running after Gate 16 without authorization.**

---

## Sith warning

This lab repeatedly emphasizes one rule: **do not delete or manipulate Terraform state, provider lock files, or authoritative HCL without explicit authorization.** A broken deployment is a support ticket. Unauthorized state deletion is an infrastructure incident. The distinction matters at work.

Chewbacca is watching.
