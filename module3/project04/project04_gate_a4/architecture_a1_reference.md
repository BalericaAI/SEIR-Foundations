# SEIR Foundations — Module 3 / Project 04 / Gate A1
## Secure Banking MCP Gateway — Architecture and Trust Boundaries

**Status:** Architecture/design specification; not a claim of deployment or validation  
**Jira:** [M3-3](https://theowaf.atlassian.net/browse/M3-3) (Gate A epic), [M3-7](https://theowaf.atlassian.net/browse/M3-7) (Gate A1 story)  
**Reference baseline:** [`module3/seir_module3_lab03_gate04`](https://github.com/BalericaAI/SEIR-Foundations/tree/main/module3/seir_module3_lab03_gate04)  
**Proposed destination:** `module3/project04_secure_mcp/gate_a1/architecture.md`  
**Date:** 2026-12-20

---

## 1. Executive intent

Introduce an MCP boundary in front of **read-only, explicitly authorized** banking capabilities while retaining the existing FastAPI/GnuCOBOL service as business/API owner and RDS PostgreSQL as the authoritative financial ledger.

**Approved integration path (Option A):**

```text
Authorized MCP client
  -> controlled HTTPS entry / private access
  -> MCP Gateway on ECS Fargate
  -> validated MCP tool arguments (Pydantic v2)
  -> identity + authorization enforcement
  -> private read-only Banking FastAPI routes
  -> PostgreSQL RDS (accessed by banking service only)
```

Never expose unrestricted SQL, account-balance updates, or money-transfer tools to the MCP layer. The gateway does not receive RDS credentials. An agent instruction is not permission to invoke a tool.

### Governing framework boundaries (applies to all later projects)

- **CrewAI** coordinates specialist agents and bounded delegation; not part of the Gate A1 deployed minimum.
- **LangGraph** owns durable investigation/incident lifecycle, checkpoints, and recovery in Gate C; it is **not** the ledger's business data store.
- **Pydantic v2** validates requests, responses, identities, audit envelopes, and later workflow/evidence events. Use strict/forbid-extra models at sensitive boundaries.
- **OPA/Rego** is the authorization policy engine introduced in Gate B. A1 must specify its policy decision point and fail-closed behavior, without pretending it is deployed.
- **MCP** exposes constrained tools; authorization enforcement remains the server's responsibility.

## 2. Verified existing baseline vs. required changes

| Area | Verified in repository | Project 04 delta |
|---|---|---|
| Banking API | `app/main.py` exposes COBOL-backed `/ready`, `/v1/interest`, `/v1/loan-payment`, `/v1/transfer/validate`; includes ledger router. | Preserve calculations; introduce independently authorized read-only internal API. |
| Ledger API | `app/ledger.py` exposes `GET /v1/accounts/{account_id}`, `POST /v1/transfers`, `GET /db/ready`. Existing account GET lacks application authentication. | Do **not** treat existing `GET /v1/accounts/...` as safe for public MCP access; add protected internal routes or harden the existing service with explicit auth and network isolation. |
| Storage | Private RDS PostgreSQL in Gate 02 CloudFormation; `accounts`, `transfers`, `ledger_entries`. | RDS stays behind banking service; no gateway DB connection. |
| Networking | Existing Lab 03 Gate 02 template creates internet-facing ALB with restricted **HTTP** port 80, private ECS tasks, and private RDS. | Use separate HTTPS ingress for MCP if externally reachable; isolate MCP and banking private paths; do not re-expose unprotected banking API. |
| IAM/secrets | ECS execution role loads DB secret for banking service. | Separate MCP gateway ECS task/execution roles, no database secret in MCP task. |
| Agent monitoring | Gate 04 local LangGraph workflow exists, deterministic; AWS monitoring deployment not validated. | Reuse finding/evidence interfaces later; don't silently assume running AWS agents. |

**Never point the MCP gateway directly at the prior public ALB as a security shortcut.** The current demo banking API includes financial write operations and was not designed for internet-accessible agentic integrations.

## 3. Logical component diagram

```mermaid
flowchart TB
    USER[Authorized MCP client / classroom test harness]
    EDGE[Private access or HTTPS authenticated edge]
    MCP[MCP Gateway ECS Service\nStreamable HTTP + FastMCP]
    VALID[Pydantic input/output contracts]
    AUTH[Identity and policy enforcement\nGate A bootstrap -> Gate B OIDC + OPA]
    API[Banking FastAPI ECS Service\nProtected read-only adapter]
    RDS[(Private RDS PostgreSQL\nAuthoritative financial ledger)]
    COBOL[GnuCOBOL calculation binary]
    LOG[CloudWatch structured audit logs]
    SM[Secrets Manager / ECS task roles]
    USER --> EDGE --> MCP
    MCP --> VALID --> AUTH
    AUTH -->|allowed private read| API
    API --> RDS
    API --> COBOL
    MCP --> LOG
    API --> LOG
    SM -.scoped credentials.-> MCP
    SM -.DB credentials ONLY.-> API
```

**Diagram meaning:** the policy adapter is a design seam. An A1 diagram is not evidence OPA or OAuth is operating. Gate A2's first test harness may use a private authenticated test client; no anonymous/public MCP endpoint is permitted.

### Gate A topology (first deployment)

```text
AWS Region / sandbox AWS account
└── Existing Lab 03 VPC 10.83.0.0/16 (verify actual outputs; no assumed IDs)
    ├── Public subnets: legacy demo ALB — do not use for MCP exposure
    ├── Private subnet AZ-A
    │   ├── Bank ECS task A (existing)
    │   └── MCP ECS task A (new)
    ├── Private subnet AZ-B
    │   ├── Bank ECS task B (existing)
    │   └── MCP ECS task B (new)
    ├── Banking service internal endpoint / dedicated private target (NEW)
    ├── MCP service internal endpoint / authenticated access (NEW)
    └── RDS PostgreSQL, SG allows banking service SG only
```

**Implementation decision:** introduce a **private internal ALB/target group or properly configured Service Connect** for bank-to-gateway routing. If choosing Service Connect, ensure both source (MCP client task) and destination (banking task) are configured correctly; merely assigning DNS aliases without enabling the feature on services does not provide connectivity. Prefer a dedicated protected banking-read port/path or internal service endpoint. A pure network allowlist is insufficient by itself: internal authentication and least-privilege backend authorization are required.

## 4. Trust boundaries and access matrix

| Caller | Destination | Allowed | Security enforcement |
|---|---|---|---|
| Authenticated MCP client | MCP gateway | Tool discovery/invoke with permitted scopes | HTTPS/auth; per-client rate limiting; Gateway authorizer |
| Anonymous internet caller | MCP gateway | **None** | No public unauthenticated listener |
| MCP gateway | Banking read-only FastAPI adapter | Named GET/read operations only | Private network route + service identity + server-side permission checks |
| MCP gateway | RDS | **None** | No DB SG permission, DNS route is not a permission, no DB credentials |
| MCP gateway | Banking POST transfers | **None** | No tool; protected banking route inaccessible to MCP principal |
| Banking API | RDS | Existing application operations | DB credentials in bank task only; separate least-privilege roles planned |
| CrewAI / LangGraph agents | MCP gateway | Only when authorized | Same client/auth checks as any other caller |
| External caller | OPA/policy port | **None** | Private only, beginning Gate B |
| MCP gateway | CloudWatch Logs | Structured, redacted evidence | ECS logging + scoped IAM where needed |

**Fail closed:** any failed identity check, policy lookup, untrusted tool name, unavailable authorization provider, validation exception or backend privilege mismatch results in a denial or safe error, not fallback to implicit allow.

## 5. API and MCP contract catalog

### Phase 1: minimum two MCP tools (Gate A2)

1. `get_account_summary(account_id: PositiveInt)` — returns account ID, display name, currency, current balance string, observed timestamp, and correlation ID. Source: protected banking account-summary route.
2. `get_transaction_history(account_id: PositiveInt, limit: int=20, cursor?: str, from_time?: datetime, to_time?: datetime)` — returns bounded, ordered records and opaque pagination token. **Not currently implemented in Lab 03 API**; must add authenticated, indexed, deterministic read-only query to banking service.

### Phase 2: expansion after base controls

3. `inspect_ledger_integrity` — validates debit-credit conservation and exactly two entries for each posted transfer; read-only business API.
4. `get_security_findings` — reads a separate evidence/finding store or verified monitoring results, not guessed from static mock data.
5. `generate_compliance_evidence` — produces an evidence report from collected facts; no certification claims.

### Contract design requirements

- Pydantic v2 `BaseModel`, `ConfigDict(extra='forbid', strict=True)` on security-critical inputs; bounded `Field` constraints and enums.
- Do not accept a `sql`, `table`, `column`, `url`, `host`, or arbitrary HTTP path argument from MCP tools.
- Treat all tool output and retrieved banking records as **untrusted data** for any downstream LLM.
- Monetary values: decimal strings with exactly two fractional digits or integer cents; no floats.
- Include `schema_version`, `request_id`/`correlation_id`, timestamps and error codes in audited envelopes.
- Use parameterized SQL inside banking backend only. Explicit account scoping and per-caller ownership/entitlement checks must be designed even for synthetic classroom accounts.
- Request budget: bounded limit (e.g. 1–100), bounded lookback window, server-enforced timeouts (e.g. 3s internal request plus overall 5s budget), safe retries for idempotent reads only.
- Version API contract `v1` and specify behavior for schema evolution.

**Illustrative schema shapes (not executable service code):**

```python
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

class AccountSummaryInput(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    account_id: int = Field(gt=0)

class AccountSummaryOutput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    schema_version: str = '1.0'
    account_id: int
    balance: Decimal = Field(ge=0)
    currency: str
    observed_at: datetime
    correlation_id: str
```

## 6. Request sequence and enforcement

```mermaid
sequenceDiagram
    participant C as Authenticated MCP Client
    participant G as MCP Gateway
    participant P as Auth/Policy Adapter
    participant B as Private Banking Read API
    participant D as RDS
    participant L as Audit Log
    C->>G: tools/call + structured arguments
    G->>G: Validate Pydantic, bounds, tool allowlist
    G->>P: evaluate(actor,tool,resource,context)
    alt DENY / ERROR
        P-->>G: DENY
        G-->>C: Sanitized unauthorized/denied result
        G->>L: Audit denial + trace ID
    else ALLOW
        P-->>G: ALLOW + decision ID
        G->>B: authenticated private GET + trace ID
        B->>B: Independently verify service + user entitlement
        B->>D: Parameterized SELECT
        D-->>B: Row(s)
        B-->>G: Validated JSON response
        G-->>C: MCP structured tool output
        G->>L: Audit result + trace ID
    end
```

**Important:** MCP's request authorization is not sufficient if the banking backend trusts the caller's asserted account ID. The backend must independently validate the authenticated principal's permitted account scope. Do not trust an arbitrary `X-User-ID` or `X-Role` header provided by a client.

## 7. Authentication phase boundary

### Gate A1 (architecture): required constraints

- No deployment of anonymous MCP listening on public interfaces.
- Plan a private-only authenticated instructor test path for Gate A2/A3: e.g. identity-aware controlled proxy or a restricted client reachable over approved private connectivity, with explicit server-side authentication. **An IP allowlist alone is not full authentication.**
- Gate B implements proper OIDC/OAuth resource-server validation and OPA policy decisions; no public agent integration before Gate B.
- Protect transport with TLS at exposed trust boundaries; protect service-to-service traffic as appropriate to environment and use workload identity rather than shared privileged bearer tokens.

### Gate B (design seam)

- Validate token signature, issuer, audience, expiration, tool scopes; retrieve JWKS safely and cache by issuer; fail closed on unknown issuer/key.
- OPA input: identity, tool, action, resource, purpose, policy version, trace ID.
- OPA output: `allow`, reason code, obligations (if supported), policy version, decision ID.
- Do not expose OPA management/API endpoint publicly.
- Use independent service authorization between gateway and bank; never reuse a high-privilege banking credential to satisfy MCP calls.

## 8. Threat model

| Threat | Example | Mitigation / test |
|---|---|---|
| Unauthorized client | Anonymous tool invocation | Deny before tool discovery/data; test unauthenticated call. |
| Prompt injection/tool poisoning | Retrieved text tells agent to call transfer API | No mutation tool, treat response as data, reject forged tool calls. |
| IDOR/account enumeration | Caller requests someone else's synthetic account ID | Principal-to-account authorization in bank API; negative cross-account test. |
| Tool argument injection | Arbitrary SQL/URL in payload | Strict Pydantic + explicit schemas; 422/invalid-tool result. |
| Privilege escalation | Client claims to be administrator in arguments | Use verified identity only; policy deny. |
| Lateral movement | MCP task reaches RDS TCP/5432 | Separate SG and no DB secret; port connectivity blocked. |
| Token leakage | Logs capture OAuth bearer tokens | Redaction; never log raw headers/credentials; tests for secret patterns. |
| Replay/duplicate execution | Repeated request after timeout | Reads only; trace/dedup log; no write tools. |
| Over-query/DoS | Unbounded transaction history | Pagination/window bound, rate limits, budgets, timeouts. |
| Downstream outage | Bank API/RDS unreachable | Bounded retry, sanitized 503; no fallback to privileged route. |
| Misleading compliance claim | Agent labels self-assessment as PCI-certified | Evidence-based reporting and human review, no formal certification claim. |

## 9. ECS and networking choices

- Deploy MCP as **a separate ECS service and task definition**, typically two Fargate tasks across two private subnets/AZs; one primary Python container per task, leaving sidecars optional.
- Maintain existing bank ECS service and RDS; do not co-locate MCP in the banking task or attach its task role to bank's DB secret.
- Separate security groups: `mcp-sg`, `banking-sg`, `rds-sg`. MCP may reach only the protected banking read endpoint, applicable discovery/identity systems and logging/secret endpoints; banking service may reach RDS. RDS ingress must not include MCP SG.
- The existing stack uses a single NAT and HTTP ALB, a classroom compromise; add private endpoints for relevant AWS services where cost/complexity warrants. Do not reuse HTTP ALB for authenticated MCP transit.
- Decide between Service Connect and private internal ALB in Gate A4; document required service-redeploy steps and routing proof, and confirm no bypass of banking read-only authorization.
- ECS execution role: image pull/secrets injection/log driver. ECS task role: only application-specific APIs. Avoid wildcard IAM permissions.
- RDS remains authoritative ledger. A later LangGraph checkpoint database must have its own isolated schema/credentials or separate database—not the banking transaction tables.

## 10. Audit and observability

Emit structured JSON logs with: `timestamp_utc`, `schema_version`, `trace_id`, `request_id`, `actor_id` (pseudonymized), `tool`, `resource_class`, `authorization_decision`, `policy_decision_id`, `duration_ms`, `status_code`, `backend_request_id`. Use W3C trace context (`traceparent`) where instrumented; define one canonical trace ID propagated gateway-to-bank. CloudWatch metrics for requests, denials, validation failures, rate limits, timeouts, backend errors, p50/p95 latency. Redact tokens, DB passwords, account holder data, and full financial records from logs.

Every denied call must produce evidence that (a) denial occurred and (b) no privileged downstream banking action was performed. Detect backend authorization bypass independently with negative tests.

## 11. Deployment/transition plan

1. **A1:** Review architecture, trust boundaries, tool contracts, threat model, and decisions; update `architecture.md`.
2. **A2:** Implement two MCP read tools, strict Pydantic schemas, FastMCP test harness with protected local access. Extend banking API with protected transaction-history read endpoint; keep write routes inaccessible to the MCP principal.
3. **A3:** Implement authenticated banking adapter, propagate trace IDs, redact/audit events, timeout and retry controls; validate safe failure conditions.
4. **A4:** Add ECS task/service definitions, private connectivity, TLS/access paths, IAM/security groups, health checks, smoke and negative tests. Deploy only when minimum auth tests pass.
5. **Gate B:** Integrate OIDC/OAuth + OPA; test identity and tool-level authorization, then consider appropriately protected remote client access.
6. **Gate C:** Integrate CrewAI specialist coordination and LangGraph lifecycle/checkpoints with Pydantic event schemas; keep tool trust boundary unchanged.

## 12. Gate A1 definition of done

- [ ] Technical owner reviews this document and selects concrete internal networking option (Service Connect vs internal ALB).
- [ ] Both gateway and bank have distinct task roles, security groups, and endpoint plan.
- [ ] Diagram identifies where identity, authorization, data validation and bank entitlement checks occur.
- [ ] Two initial tool contracts and bounded data retrieval specified; new transaction-history bank endpoint explicitly tracked.
- [ ] Unauthenticated/unauthorized MCP use and direct RDS reachability are disallowed by design.
- [ ] Explicit upgrade path from bootstrap access controls to OIDC/OPA.
- [ ] Negative tests documented for malformed input, unauthorized accounts, forged identity, prompt injection and backend outage.
- [ ] Evidence plan captures IDs and policy decisions without secrets.
- [ ] No existing financial write endpoint changed or exposed by this architecture work.

## 13. Architecture decisions (ADRs)

**ADR-001 — Option A accepted:** MCP → protected Banking FastAPI → RDS. No direct MCP database access.  
**ADR-002 — Compute:** ECS Fargate services per responsibility; not one task containing all containers.  
**ADR-003 — Contracts:** Pydantic v2 at all accessible boundaries.  
**ADR-004 — Agent coordination/state:** CrewAI coordinates; LangGraph owns durable workflow lifecycle; business ledger stays in PostgreSQL.  
**ADR-005 — Access:** Default deny and no anonymous public MCP access during Gate A; OIDC+OPA Gate B.  
**ADR-006 — Tool model:** Narrow read-only allowlist; no arbitrary HTTP/SQL or transfers.  
**ADR-007 — Network routing:** *Open for A4*: private internal ALB vs correctly configured ECS Service Connect. Both require independent banking API authorization.  
**ADR-008 — Data scope:** synthetic classroom accounts only; no real payment data/production compliance claims.

## 14. Links and source of truth

- Existing `app/main.py`: https://github.com/BalericaAI/SEIR-Foundations/blob/main/module3/seir_module3_lab03_gate04/app/main.py
- Existing `app/ledger.py`: https://github.com/BalericaAI/SEIR-Foundations/blob/main/module3/seir_module3_lab03_gate04/app/ledger.py
- Existing `infra/gate02.yaml`: https://github.com/BalericaAI/SEIR-Foundations/blob/main/module3/seir_module3_lab03_gate04/infra/gate02.yaml
- Parent planning epic: https://theowaf.atlassian.net/browse/M3-3
- Gate A1 implementation story: https://theowaf.atlassian.net/browse/M3-7

**Implementation note:** This document is ready to commit after review, but no GitHub commit, AWS deployment, or production security validation is implied.
