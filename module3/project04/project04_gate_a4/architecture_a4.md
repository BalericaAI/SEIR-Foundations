# Project 04 Gate A4 — ECS/Fargate deployment architecture

**Status:** Deployment-ready design package, pending live AWS validation. **Jira:** M3-10, parent Epic M3-3. **Pattern:** Option A — MCP -> protected Banking FastAPI read adapter -> RDS.

## Traffic and trust boundaries

```mermaid
flowchart TB
  Student[Student / Instructor]
  Smoke[One-off Fargate MCP client\nSmokeSG]
  MCP[MCP Gateway Fargate service\nMcpSG / 8000]
  Read[Private Banking FastAPI\nBankSG / 8765]
  RDS[(Existing private PostgreSQL RDS\nDB SG / 5432)]
  Secrets[Secrets Manager]
  Logs[CloudWatch Logs]
  Student -->|Starts via AWS IAM| Smoke
  Smoke -->|Private Cloud Map DNS / MCP HTTP| MCP
  MCP -->|Private HTTP, bootstrap token| Read
  Read -->|TLS to RDS, SELECT-only| RDS
  Secrets -.->|ECS execution role injection| MCP
  Secrets -.->|ECS execution role injection| Read
  MCP --> Logs
  Read --> Logs
```

The existing Lab03 CloudFormation stack, its ECS banking service, and its classroom HTTP ALB are **not modified**. New Gate A4 stack uses existing VPC, two private subnets, cluster, DB endpoint and DB security group. Two new ECS services (one desired task each), separate Cloud Map DNS `mcp.seir.internal` and `bank-read.seir.internal`, no public IP or new load balancer. Separate one-off tasks initialize reader permissions, verify grants, and exercise MCP over private networking.

### Network edges (strict allowlist)

| Source | Destination | Port | Purpose |
|---|---|---:|---|
| SmokeSG | McpSG | TCP 8000 | One-off private MCP tool test |
| McpSG | BankSG | TCP 8765 | Fixed read API calls |
| BankSG | Existing RDS SG | TCP 5432 | PostgreSQL TLS only |
| ECS task egress | NAT/Secrets/ECR/CloudWatch | TCP 443 | Image pull, secret injection, log delivery |

### Identity and authorization scope

**Gate A4:** no per-user authorization, no OIDC, no OPA. Fargate security groups and dedicated service tokens are temporary bootstrap controls. The MCP gateway never gets database secrets, and cannot call transfer endpoints through its fixed-path adapter. `seir_bank_reader` has SELECT on `accounts` and `transfers` only. A4 does **not** retroactively secure the legacy Lab03 public ALB (which has transfer routes). No public MCP clients, confidential data, or real financial operations.

**Gate B:** implement transport TLS/mTLS, OIDC issuer/audience validation, OPA/RBAC/ABAC policies and per-subject authorization. Remove internal plaintext HTTP exception; do not expose gateway publicly until these gates have verified controls. Authoritative business data stays in PostgreSQL. CrewAI and LangGraph (later Gate C) remain outside A4.

### Secrets and task roles

- `SharedToken`: read by gateway and bank adapter execution roles; forwarded on private HTTP. Static classroom secret, not an end-user identity.
- `ReaderSecret`: read by bank adapter and one-off verifier/provisioner. DB login is not available to gateway.
- `CursorSecret`: bank adapter uses signed account-bound pagination.
- Existing Lab03 DB master secret: only one-off provision task execution role; never running services.
- Task roles have no broad application AWS permissions; execution roles handle ECR, Secrets Manager and logs.

### Failure model

- DB unavailable: protected read adapter returns sanitized 503; Gateway emits `DEPENDENCY_UNAVAILABLE`; no automatic write/retry of transfers.
- Auth token incorrect: adapter denies 403; gateway records deny; no secret content in logs.
- Gateway / bank task replaced: Cloud Map A record eventually updates; smoke must tolerate short DNS convergence.
- Provision task fails: leave RDS untouched and inspect stopped task logs; do not rerun provisioning blindly while incident is active.
- Stack creation fails: isolate A4 rollback and generated ECR repositories; **never** run destructive commands on the base stack.

### Data contracts and audit

Pydantic v2 request and response models and `AuditEvent` inherited from Gate A3. Correlation UUID passed via `X-Correlation-ID`. Both gateway and bank read adapter record typed events: component, operation, outcome, reason code, status, duration and correlation ID. No raw banking response body, SQL, token, URL query or account details in audit schema.

### Acceptance evidence

CloudFormation create complete; task definition image digests; desired/running counts; SG ingress/egress; RDS private status; one-off read role exit 0 and denial of unauthorized permissions; MCP tool discovery exactly two tools; both tool calls work for synthetic account 1001; CloudWatch correlated audit records; source IP never public; no changes to RDS state or existing legacy services.
