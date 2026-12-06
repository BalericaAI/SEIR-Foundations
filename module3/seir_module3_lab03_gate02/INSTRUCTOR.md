# Instructor notes — Module 3 Lab 03 Gate 02

## Teaching goals

The goal is **data-plane persistence vs compute-plane replaceability**. Contrast the Gate 01 Postgres container + named volume with RDS. Students should recognize account transaction atomicity, key replay protection and concurrent lock ordering. None of these properties substitutes for application authorization, auditing, access control or actual accounting-grade ledger controls.

## Safety review before approving a deployment

- AWS sandbox identity, correct region, allowed IP `/32`, controlled budget, ability to delete the stack.
- RDS single AZ, no backups, no final snapshot, disabled deletion protection. **Synthetic data only**.
- AWS service account master credentials are used inside ECS in this teaching example; later gates should establish a separate limited DML role and migration privilege separation.
- Secrets are injected once at ECS task launch; changing the secret requires a service task refresh. The password is not logged.
- CIDR-limited HTTP is unencrypted. Never treat allowlisting as authentication or TLS.
- One NAT gateway reduces costs but is not a multi-AZ outbound networking architecture.
- `/ready` probes COBOL and not DB; `/db/ready` probes PostgreSQL. The ALB can mark a task healthy while the DB is down. Students must identify this as a deliberate observability gap for Gate 03.

## Lab grading (100 points)

| Criterion | Points |
|---|---:|
| VPC, private RDS, DB SG proof | 20 |
| Secrets Manager and IAM execution-vs-task role explanation | 15 |
| Immutable ECR image and two-task ECS service | 15 |
| Separate successful schema migration | 15 |
| API transfer atomicity and idempotent replay | 15 |
| Persistence after ECS task replacement | 10 |
| Cleanup, incident observations and cost awareness | 10 |

## Known limitations / future Gate 03 topics

- Dev environment is disposable and not resilient RDS design. Upgrade to Multi-AZ, PITR, snapshots and tested recovery policies for durability teaching.
- No authentication or authorization for account and transfer endpoints.
- Readiness is COBOL-only; a separate DB readiness endpoint is included.
- No database connection pooling or advanced observability/tracing.
- No schema migration versioning tool. Initial `CREATE TABLE IF NOT EXISTS` is not a general-purpose upgrade strategy.
- No agent writes; agentic transaction analysis must begin with read-only telemetry.

Do not mark live AWS validation as completed until the instructor executes and documents it. Jira and GitHub are deliberately **not** updated by this package.
