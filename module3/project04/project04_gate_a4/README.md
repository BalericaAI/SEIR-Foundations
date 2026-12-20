# SEIR Foundations — Module 3 / Project 04 / Gate A4

## Private ECS Fargate deployment and security validation

**Jira:** M3-3 (Gate A epic); A4 implementation story created separately. **Baseline:** Gate A3 contract/audit code; Lab 03 Gate 02 VPC + RDS + ECS must already exist and database schema must already be migrated.

> **Lab safety:** synthetic accounts ONLY. This is a private, instructor-controlled proof of deployment, **NOT** a production-grade remotely accessible MCP system. Authentication of individual MCP clients, OPA, HTTPS/mTLS between ECS services, rotation and client authorization are reserved for Gate B. No public endpoint is added here. Gate A4 uses an **explicitly opt-in plaintext HTTP hop inside the VPC between gateway and bank read adapter**; this is a training compromise, not Zero Trust or transport encryption. Never send real financial data or secrets over this hop. A shared bootstrap service token is transmitted on the internal HTTP request and must be regarded as exposed if VPC traffic is compromised. Upgrade to TLS and OIDC/OPA before allowing general clients. The legacy Lab03 public HTTP ALB remains independently accessible to its configured /32 IP; its write endpoints are outside the new gateway and not hardened by A4.

## Deployment pattern

```text
[One-off ECS Smoke Task] -- private TCP 8000 --> [MCP Gateway ECS Service]
     SmokeSG ingress allowlist                   | MCPServer v2 Streamable HTTP
                                                 | private HTTP + shared token (GATE A ONLY)
                                                 v
                                            [Bank Read ECS Service]
                                                 | psycopg sslmode=require
                                                 v
                                       [Existing RDS PostgreSQL]

Private DNS: mcp.seir.internal / bank-read.seir.internal
Two standalone ECS services, one task each; separate task/exec roles and SGs.
No new ALB, VPC, NAT, RDS, or public IP.
Additional one-off role provision task + permission verification task.
CloudWatch Log Groups (14-day service, 7-day ops).
```

Existing Lab03 application task/COBOL ledger is **unchanged**. The gateway has no RDS credential, DB driver import, raw SQL interface or write tool. Bank adapter uses fixed GET routes and a separately provisioned `seir_bank_reader` database role with SELECT on `accounts` and `transfers` only. It uses an existing schema, rather than reseeding anything.

## Prerequisites

- An AWS sandbox account with permissions for ECS, ECR, IAM/PassRole, VPC SG rules, CloudFormation, Cloud Map/Route 53 private hosted zones, Secrets Manager, CloudWatch, EC2 describe and STS.
- Existing Lab03 CloudFormation stack default `seir-m3-lab03-gate02` with its RDS/schema and ECS cluster. Its stack outputs must include `ClusterName`, `PrivateSubnetA`, `PrivateSubnetB`, `DatabaseEndpoint` and `DbSecretArn`; its resource `DatabaseSecurityGroup` must exist.
- Docker with Linux AMD64 build; AWS CLI v2; Bash; Python 3.11+ locally for tests.
- Existing Lab03 NAT gateway/route available for Fargate image pulls, logs, and secret injection.
- Cloud Map private DNS namespace `seir.internal` not already present for this VPC. If it exists, adapt the template before deployment rather than creating a duplicate.
- AWS budget alarm recommended. A4 adds two small always-on Fargate tasks, Cloud Map private DNS, Secrets Manager, ECR, and logs. There is no new RDS or ALB.

## Deploy

From this `project04_gate_a4` folder:

```bash
python -m pytest -q
bash -n scripts/*.sh

export AWS_REGION=us-east-1
export BASE_STACK=seir-m3-lab03-gate02
export A4_STACK=seir-m3-project04-a4
export CONFIRM_ACCOUNT_ID="YOUR_12_DIGIT_AWS_ACCOUNT"
export ACK_A4_PRIVATE_ONLY=yes
export ACK_SYNTHETIC_ONLY=yes
aws sts get-caller-identity
bash scripts/deploy.sh
```

`deploy.sh` refuses existing A4 stack/repository names; it does not overwrite the Lab03 baseline. It creates dedicated immutable ECR repositories, builds images, pushes them, selects image digests, validates the CloudFormation template and deploys a **new** A4 stack with external references to the existing Lab03 VPC/RDS. Review resource creation; failed stack deployment may leave dedicated ECR repositories and a failed stack. Do not blindly delete Lab03.

**Database role provisioning is deliberately separate from ECS service start.** Tasks may initially log 503 until the role is provisioned:

```bash
export ACK_PROVISION_READER=yes
bash scripts/provision.sh
```

This runs an **inbound-closed one-off ECS task** that receives the existing RDS admin credential and the newly generated read-only credential through ECS Secrets Manager injection, creates or rotates `seir_bank_reader`, grants only SELECT, then terminates. An independent one-off task checks the privileges and exits. Neither credential is logged. Re-running is expected to reset the reader password to the current A4 secret.

**Verify** the two services, permission checks, and MCP tool calls using a one-off smoke task. The smoke task is the only security group allowed to connect to TCP 8000 on the gateway:

```bash
bash scripts/verify.sh
```

Expected logs in CloudWatch: `READ_ROLE_PROVISIONED`, `READ_ROLE_LEAST_PRIVILEGE_OK`, `A4_PRIVATE_MCP_SMOKE_OK`. Inspect the two service log groups for correlated JSON audit records and ensure no raw transfer data or tokens appear.

## Gate A4 acceptance criteria

1. CloudFormation stack created without replacing Lab03 infrastructure; ECR images pinned by digest.
2. RDS remains private; BankSG is sole new ingress principal on RDS TCP/5432.
3. Gateway's SG accepts inbound TCP/8000 **only from smoke SG**; BankSG accepts inbound 8765 only from gateway SG.
4. No internet-facing ALB/public IP exists for Gate A4 and no inbound Internet Gateway route is assigned to task ENIs.
5. Distinct IAM roles and Secrets Manager access: gateway obtains only shared token; bank obtains reader, cursor and shared token; one-off provision task gets admin/reader secret.
6. Database reader is SELECT-only; no INSERT/UPDATE/DELETE, including on transfers; no access to ledger entries.
7. MCP client lists exactly two read-only tools and gets a successful synthetic account and history response.
8. CloudWatch records correlated typed allow/deny/error events with no secrets or full banking payloads.
9. Task replacement leaves RDS account balances unchanged and DB role still read-only.
10. Student records CloudFormation stack outputs, ECS task results, relevant logs and any test failures. **CloudFormation YAML parsing and local tests alone do not prove deployment**.

## Cleanup (A4 only)

```bash
export ACK_DELETE_A4=yes
export ACK_READER_ROLE_PERSISTS=yes
bash scripts/cleanup.sh
```

This deletes only the A4 CloudFormation stack and its two dedicated ECR repositories. **The existing Lab03 RDS, legacy banking stack, schema and ledger remain untouched.** The DB role `seir_bank_reader` remains in RDS: if retiring permanently, disable/revoke it with an instructor-controlled DBA workflow. Review Cloud Map and Secrets Manager deletion statuses as well. Do not delete the base Lab03 stack unless separately authorized.

## Failure guide

- **MCP task `ResourceInitializationError`:** NAT, task execution role or token secret permissions.
- **Bank read task unable to query RDS:** provision task not complete; DB SG ingress; read-role password mismatch; RDS endpoint, DB schema; check CloudWatch.
- **Smoke cannot discover `mcp.seir.internal`:** Cloud Map A record registration, VPC DNS, service running, task SG egress; inspect ECS service events.
- **Smoke returns 403:** check generated token injection into both services; avoid logging secret values.
- **Smoke returns 503:** bank read DB credential, role creation, database health and RDS endpoint. The bank read service itself can start without DB availability.
- **ECS services stuck creating:** inspect service events and CloudFormation stack events; avoid retrying role creation or deleting RDS until root cause is known.
- **A4 stack rollback:** inspect events. Its new SG ingress on the RDS security group should roll back; base DB stays.

## Next gate

**Project 04 Gate B** adds real client authentication/authorization (OIDC, OPA), TLS/mTLS, and hardened policy boundaries. Do **not** widen MCP ingress beyond SmokeSG in Gate A4.
