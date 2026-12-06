# SEIR Foundations — Module 3 — Lab 03 — Gate 02

## Private Amazon RDS PostgreSQL + ECS/Fargate: persistent synthetic ledger

**Do Gate 01 first.** Gate 01 used a local PostgreSQL container. Gate 02 moves the same schema and synthetic financial transaction application into AWS. It creates its **own** disposable VPC and ECS cluster; it does not reuse or alter Lab 02's AWS resources. The full Gate 01 source, tests and local Compose file are included for comparison.

**Scope:** Classroom synthetic financial data, **not** a real banking system. This example uses HTTP with a single `/32` IP allowlist, a single NAT gateway, non-rotating password injection and a single-AZ RDS instance. No real financial data, customer information, personal information or credentials may be transmitted through this demonstration endpoint. HTTPS, identity authorization, a non-master database user, secret rotation, Multi-AZ, PITR, automated backups, and authorization controls are later hardening work.

## Learning objectives

1. Explain why an ECS task can be disposable while its RDS data persists.
2. Build an immutable GnuCOBOL + FastAPI image and store it in Amazon ECR.
3. Provision RDS PostgreSQL in private subnets, encrypted at rest, with public access disabled.
4. Restrict DB port `5432` to the ECS task security group; restrict API port `8080` to the ALB security group.
5. Explain ECS **execution role** (retrieve ECR image and inject a Secrets Manager secret) vs **task role** (application AWS access; deliberately has no policies here).
6. Bootstrap a synthetic account schema using a **one-off migration ECS task**.
7. Verify atomic debit/credit, idempotent replay, and balance conservation through the ALB.
8. Clean up explicitly, understanding that **RDS deletion destroys the synthetic ledger**.

## Architecture

```
Student public IP/32
       |
ALB: HTTP :80 /ready (2 public subnets in different AZs)
       |
ECS service desired=2 (2 private subnets, NO public IP)
       |                        |                      |
 FastAPI/GnuCOBOL         CloudWatch Logs           ECR (image via NAT)
       |
 RDS PostgreSQL :5432 (private-only; DB SG allows ECS task SG)
       |
 Private persistent storage, encrypted at rest

Secrets Manager --(ECS execution role injects DB_PASSWORD)--> tasks

One-off ECS migration task --> CREATE TABLE and seed-once synthetic accounts
```

NAT and ALB are billable hourly, as are RDS, Fargate, storage and logs. A single NAT gateway is a **cost-motivated learning compromise** and introduces an AZ failure dependency. RDS is **Single-AZ** in this lab. The database user is the RDS master user for the lab, **not** production least privilege.

## Directory structure

- `app/main.py`, `app/ledger.py`: unchanged public API contract plus RDS connection configuration.
- `app/migrate.py`: idempotent, one-off ECS migration entrypoint.
- `db/001_schema.sql`: accounts, transfers, journal entries, and synthetic seed accounts.
- `cobol/finance.cbl`: unchanged financial calculations.
- `infra/gate02.yaml`: CloudFormation VPC, subnets, NAT, ALB, ECS, RDS, IAM, Secrets Manager and logs.
- `scripts/deploy.sh`: account guardrails, ECR immutable image build/push and CloudFormation creation.
- `scripts/migrate.sh`: one-off ECS task with schema initialization and exit-code verification.
- `scripts/verify_aws.sh`: private RDS, task counts, ALB health and API transaction verification.
- `scripts/cleanup_aws.sh`: dedicated stack and ECR deletion, with explicit account and irreversible-deletion acknowledgments.
- `scripts/verify.sh`: existing Gate 01 integration smoke test.
- `compose.yaml`: previous local Compose environment (not part of AWS deployment).
- `tests/`: Gate 01 Python tests and Gate 02 connection-shape tests.

## Gate 00 — Prerequisites / costs

AWS CLI v2, Docker Engine or Docker Desktop (Linux AMD64 build enabled), Python 3, Bash, authenticated credentials with permission for CloudFormation, ECR, ECS, IAM/PassRole, RDS, VPC/EC2, ALB, CloudWatch Logs, Secrets Manager, and permissions to create the ECS service-linked role if necessary. Region must have >=2 AZs and allow the chosen RDS class (`db.t3.micro` default).

The script creates resources in the AWS account you select. **Use a dedicated student sandbox**; the lab is not production safe. CloudFormation manages RDS with `DeletionPolicy: Delete`, zero automated backup retention and no final snapshot on deletion. This is intentional only for synthetic data. RDS provisioning is slow; do not interpret a long initial deployment as an application hang.

Set budget alerts beforehand and verify the account you're using:

```bash
export AWS_REGION=us-east-1
export STACK_NAME=seir-m3-lab03-gate02
export ECR_REPO=seir-m3-lab03-gate02
export ALLOWED_CIDR='REPLACE_WITH_YOUR_PUBLIC_IPV4/32'
aws sts get-caller-identity
```

Never use `0.0.0.0/0` for the ALB; your actual public IP can change if your VPN changes. ALB is HTTP-only and allowlisted, **not encrypted**. Do not put secrets in URL query strings or API bodies.

## Gate 01 checkpoint: local tests and CloudFormation validation

```bash
python3 -m unittest discover -s tests -v
aws cloudformation validate-template --template-body file://infra/gate02.yaml --region "$AWS_REGION"
```

Run Gate 01 local Docker Compose tests separately (instructions in `compose.yaml` / Gate 01 README), then stop local Compose when done. Do not re-import the local database into AWS: Gate 02 initializes an independent synthetic dataset.

## Gate 02-A — Deploy infrastructure

```bash
# Read the cost section, confirm your real AWS account and validate local Gate 01 first
export CONFIRM_ACCOUNT_ID='YOUR_12_DIGIT_ACCOUNT_ID'
export GATE01_VALIDATED=yes
export ACK_COSTS=yes
bash scripts/deploy.sh
```

The script refuses existing stack/repository names rather than risking overwriting state, creates a dedicated immutable ECR repository, builds/pushes the AMD64 image, pins an image digest and creates the CloudFormation stack.

**On a failed CloudFormation deployment:** inspect stack events; if the stack reached `ROLLBACK_COMPLETE`, delete it explicitly before retrying. ECR creation happens before CloudFormation, so you may also need to remove the dedicated repository after inspecting its ownership tag. Do not run generic cleanup commands against other stacks.

## Gate 02-B — Initialize schema

App startup does **not** seed the database. Initialize it *once* with a dedicated task:

```bash
export ACK_MIGRATE=yes
bash scripts/migrate.sh
```

The migration task runs `python -m app.migrate`, checks that it is the synthetic lab environment, applies `db/001_schema.sql` and exits with status 0. It creates accounts `1001` and `1002` with starting balances `$1,000.00` and `$500.00`. Re-running the schema does not reset balances, but schema changes beyond this introductory exercise require a proper migration/versioning tool (e.g. Alembic).

## Gate 02-C — Validate persistence and traffic

```bash
bash scripts/verify_aws.sh
```

Expected results: **RDS PubliclyAccessible=False**, StorageEncrypted=True, ECS service desired 2/running 2, two healthy ALB target IPs, and successful read/write ledger API calls. The smoke test transfers $1.25 **in the synthetic database**, then replays the UUID and verifies no duplicate posting. Each new run of the smoke test creates another transfer, so balances will change. This is expected; it is also a good persistence demonstration.

Verify from console: ECS Tasks and Services, EC2 Target Groups, RDS Connectivity, Secrets Manager (metadata, **do not display password**), and CloudWatch log streams. Students should observe that the migration task is STOPPED with exit 0 and the service tasks remain RUNNING.

### Persistence exercise

1. Record balances for accounts 1001 and 1002 (and their sum).
2. Record the task ARNs serving the ECS service and the RDS DB instance identifier.
3. Stop **one** ECS service task with instructor approval, allowing service reconciliation to replace it.
4. Re-run account reads after two targets are healthy; balances must remain unchanged unless a new transfer was explicitly posted.
5. Explain why task replacement does not destroy an RDS database.

**Do not delete/replace the RDS instance for this exercise.** That is not a failover test.

### Failure analysis

- `CannotPullContainerError`: ECR permissions, NAT route, immutable digest, task execution role.
- `ResourceInitializationError`: Secrets Manager permission, NAT path, secret ARN syntax.
- `/ready` succeeds while `/db/ready` fails: COBOL works but RDS is unavailable; **ALB readiness intentionally checks COBOL only** at this gate.
- `503 database unavailable`: RDS status, DB SG inbound from task SG, username/password injection, app logs.
- `404 account not found`: migration task may not have successfully applied schema.
- `ALB unreachable`: current real IPv4 may not match allowlist.
- CloudFormation rollback: inspect Events; avoid forcing replacement of a DB containing data.

## Cleanup — only after exporting evidence

**Deletion is irreversible.** It removes the single-AZ RDS instance and all synthetic balances and transfers; there is no final snapshot or automated backup. Do not delete until your instructor confirms there is no data to retain.

```bash
export ACK_PERMANENT_DELETE=yes
export CONFIRM_ACCOUNT_ID='YOUR_12_DIGIT_ACCOUNT_ID'
bash scripts/cleanup_aws.sh
```

After cleanup, review CloudFormation, RDS, NAT Gateways, Elastic IPs, ALBs, ECS and ECR for leftover resources. The script only deletes its named stack and its tagged ECR repository.

## Student deliverables

1. AWS identity/account and region (redact confidential account identifiers in public reports).
2. ECR immutable image digest and successful stack resource list.
3. RDS metadata proving private access and encryption.
4. Security group proof: DB accepts only ECS task SG on 5432.
5. Migration task STOPPED with `exitCode=0` and `SCHEMA_MIGRATION_OK` log.
6. ECS service desired/running = 2 and two ALB healthy IP targets.
7. Transfer result, idempotent replay, balance conservation and task-replacement persistence proof.
8. Cleanup screenshot or explicit instructor-approved exception.

## Reference documentation

- AWS ECS secrets injection: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html
- CloudFormation RDS: https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-rds-dbinstance.html
- ECS / ALB: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/alb.html
