# SEIR Foundations — Module 3 / Project 04 / Gate B1
## OAuth/OIDC identity architecture and trust boundaries

**Jira:** M3-4 (Gate B epic); M3-11 (B1 story)  
**Status:** Proposed architecture; not yet deployed or integration-tested.  
**Baseline:** Gate A4 private ECS/Fargate MCP gateway (port 8000), protected Banking Read Adapter (port 8765), existing Lab 03 banking service, and synthetic PostgreSQL on RDS. Gate A4 has private Cloud Map routing and a shared bootstrap service credential, which Gate B must replace. The existing Lab 03 public HTTP ALB and unauthenticated account endpoint are legacy lab surfaces and must not be treated as secured by B1.

## 1. Architectural decisions

- **Option A remains mandatory:** MCP gateway -> protected Banking FastAPI adapter -> PostgreSQL RDS. No direct database route or database credentials in the MCP gateway.
- **MCP is an OAuth protected resource**, not an OAuth authorization server. Use a standards-capable IdP/authorization server, and publish MCP Protected Resource Metadata (RFC 9728), with authorization-server discovery.
- **Client authentication is not permission.** MCP gateway validates tokens, and the OPA authorization decision (in B2) evaluates subject, tenant, tool, account resource, purpose and scopes. The gateway enforces the result, default deny.
- **No token passthrough.** An MCP user access token issued for the gateway must not be forwarded to the Banking Read Adapter. Gateway authenticates to adapter with a separate audience-bound workload token or equivalent independently verified service identity; pass delegated actor context only through a tamper-resistant, explicitly trusted mechanism. Do not accept arbitrary actor headers as proof.
- **Workflow standard:** CrewAI coordinates agents; LangGraph alone owns durable incident workflow state; Pydantic v2 strict contracts at boundaries. Neither framework is required to validate inbound MCP client identity.
- **Transport:** HTTPS for MCP clients and TLS for internal service links; evaluate ECS Service Connect TLS with AWS Private CA for internal links in B3. Private subnets and security groups alone are not transport encryption.
- **Authentication must occur for every HTTP request**, including Streamable HTTP sessions, not just once per session.

## 2. Logical trust-boundary view

```mermaid
flowchart TB
    C[Authorized MCP Client]
    AS[OIDC / OAuth Authorization Server]
    EDGE[HTTPS MCP entry / private ingress]
    GW[MCP Gateway - OAuth Resource Server]
    PDP[OPA Policy Decision Point - B2]
    BANK[Banking Read Adapter - workload-authenticated]
    RDS[(RDS PostgreSQL - SELECT-only identity)]
    AUDIT[CloudWatch / audit sink]
    C -->|Authorization Code + PKCE or service grant| AS
    C -->|Bearer access token with MCP audience| EDGE
    EDGE --> GW
    GW -->|validate signature issuer audience expiry scopes| GW
    GW -->|typed authorization input| PDP
    PDP -->|allow or deny| GW
    GW -->|new service identity, never client token| BANK
    BANK -->|SELECT only| RDS
    GW --> AUDIT
    BANK --> AUDIT
```

## 3. Identity planes

| Plane | Credential | Verifies | Never permitted |
|---|---|---|---|
| Human/interactive MCP client | OAuth access token, authorization-code + PKCE | Issuer, signature, `aud`, `exp`, `nbf`, scopes, subject | Substituting an ID token for access token; sending access token to banking API |
| Automated MCP client | Audience-bound client credential or workload identity according to IdP capabilities | Workload identity, allowed scopes, resource | Impersonating end-user or skipping policy |
| MCP gateway -> Banking adapter | Distinct workload token/mTLS identity | Gateway service identity, service audience | Blindly trusting `X-Actor` headers or raw client bearer token |
| Banking adapter -> RDS | DB SELECT-only account for investigative reads | PostgreSQL grants, fixed allowlisted SQL | INSERT, UPDATE, DELETE, arbitrary SQL |
| AWS task execution | Dedicated ECS IAM execution/task roles | ECR/secrets/logs permissions | Wildcard IAM permissions; DB credentials on MCP task |

## 4. Minimum Pydantic contracts

- `AuthenticatedPrincipal`: `subject`, `issuer`, `audience`, `scopes`, `client_id`, `tenant_id` (if supported), `token_id_hash` (never raw JWT).
- `ToolAuthorizationRequest`: `correlation_id: UUID`, `principal`, `tool_name` enum, `resource_account_id`, `purpose`, `timestamp`, `request_schema_version`.
- `PolicyDecision`: `decision_id: UUID`, `allow: bool`, `reason_code` enum, `policy_version`, `correlation_id`.
- `AuditEvent`: `timestamp`, `correlation_id`, `subject_hash`, `client_id`, `tool`, `resource_hash`, `decision`, `policy_version`, `outcome`, `duration_ms`.

Model config at trust boundaries: `ConfigDict(strict=True, extra='forbid')`. Validate token claims cryptographically *before* constructing the principal; Pydantic is not a replacement for JWT signature verification.

## 5. Tool access policy goals

| Role | Account summary | Transaction history | Integrity check | Transfer / SQL |
|---|---|---|---|---|
| Ledger observer | Approved account(s) | Approved account(s) | Maybe | Deny |
| Fraud investigator | Approved account(s) | Approved account(s) | Allow | Deny |
| Compliance reviewer | Redacted | Redacted | Allow | Deny |
| Unknown / no credential | Deny | Deny | Deny | Deny |

Account/resource-level authorization must be enforced in the banking read adapter as defense in depth. A simple service-wide shared token cannot authorize access to individual accounts. For B1, access to all tools should remain disabled if claims or account mapping are not established.

## 6. Threats and controls

| Threat | Required control and evidence |
|---|---|
| Valid JWT with wrong audience | Reject 401; decision and issuer logged without token |
| Expired or not-yet-valid token | Reject 401, with bounded clock skew |
| Forged JWT or `alg=none` | Reject 401; pin allowed algorithms and trusted JWKS issuer |
| Claimed role via tool text or user prompt | Ignore; derive identity and privileges from cryptographically validated claims + policy |
| Valid principal accessing another account | Deny 403 via resource-level policy, also enforced downstream |
| Token passed to downstream service | Prohibit; test that gateway->bank Authorization never equals client bearer |
| OPA unavailable or undefined response | Deny; audit the policy outage; fail closed |
| Policy decision tampering | Separate policy service/identity, authenticated private connections and versioned bundles |
| Replay or duplicate call | Verify authorization on every call; rate limit and correlate; read operations remain non-mutating |
| Request/response log leaks | Redact JWTs, credentials, full banking payloads; emit minimal structured audit |
| Existing Lab03 public HTTP endpoints | Inventory legacy surface; do not rely on gateway protection to secure it. Plan independent lockdown/HTTPS work without breaking training exercise |

## 7. Four delivery gates

### B1 — Architecture and identity contracts (this deliverable)
- Select instructor-managed IdP (do not hardcode provider); identify distinct audience/resource identifiers for MCP gateway and bank adapter.
- Define discovery metadata, token validation rules, roles and scopes, model contracts, threat model, and negative-test inventory.
- Document migration from A4 bootstrap secret, no public enablement.

### B2 — OIDC verifier, OPA/Rego policy and enforcement
- Implement issuer-bound JWKS validation, allowed JWT algorithms, expiry/audience/scope checks and protected resource metadata.
- Implement OPA decision adapter with default-deny policies and tests, plus resource-level authorization.
- Remove A4 shared secret from *user access*. Replace gateway->bank authentication with a separate audience-bound service identity.

### B3 — ECS deployment and TLS
- Deploy hardened gateway + policy service with versioned bundles and Secrets Manager/KMS.
- Add HTTPS external ingress only after B2 identity tests pass; internal TLS via Service Connect/Private CA or another supported authenticated TLS path.
- Verify SG restrictions, IAM separation, CloudWatch logging, alarms and rollback.

### B4 — Adversarial identity and policy tests
- Wrong issuer/audience, bad signature, expired token, account scope violation, unknown tool, malformed Pydantic contract, policy outage, token passthrough and prompt role spoofing.
- Collect correlated deny/allow evidence and final security review.

## 8. Gate B1 definition of done

- [ ] Identity and trust-boundary diagram reviewed.
- [ ] IdP integration and *separate* resource audiences selected.
- [ ] Access token verification rules and discovery endpoints specified.
- [ ] Gateway-to-bank identity is distinct; token passthrough explicitly forbidden.
- [ ] Account-level authorization is specified at both gateway and adapter.
- [ ] Pydantic contracts and audit fields approved.
- [ ] Known A4 shortcomings documented and no unsupported production-security claims.
- [ ] B2 negative test matrix ready.

## 9. Source references (checked December 2026)
- MCP authorization (2026-07-28): https://modelcontextprotocol.org/specification/2026-07-28/basic/authorization
- MCP authorization security considerations: https://modelcontextprotocol.org/specification/2026-07-28/basic/authorization/security-considerations
- OPA named-policy decision API: https://www.openpolicyagent.org/docs/rest-api
- ECS Service Connect TLS: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-connect-tls.html

**Important:** This architecture document does not certify the A4 AWS deployment or B1 identity integration as implemented.
