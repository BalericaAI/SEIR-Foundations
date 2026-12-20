# Project 04 Gate B3 — ECS Identity and TLS Architecture

## ADR B3-001: Keep authenticated proxy on the only externally reachable task port

**Decision:** Deploy B2 proxy and MCP as two processes within a single Fargate container, sharing localhost; deploy OPA as a separate **sidecar container in the same ECS task**, listening `127.0.0.1:8181`. Only the JWT proxy binds `0.0.0.0:8000`. `GatewaySG` allows port 8000 from a dedicated private test client SG, nowhere else. The MCP process listens only on `127.0.0.1:8001`; no SG rule exists for this port.

**Reason:** Creating two separate reachable ECS services for the proxy and unprotected MCP server would expose a bypass path. Combining them in one task is appropriate even though their code is logically separate. OPA outage fails closed.

## ADR B3-002: HTTPS for both network hops; no public endpoints

**Decision:** Use private DNS (`mcp-auth.seir-b3.internal`, `bank.seir-b3.internal`) and short-lived classroom CA, injecting keys via AWS Secrets Manager. Client validates MCP proxy TLS SAN/chain, gateway validates Bank TLS SAN/chain using a pinned lab CA. The MCP proxy-to-MCP and proxy-to-OPA traffic stays on loopback within one ECS task. TLS termination at Uvicorn in these educational services is not intended as a production traffic management design.

**Alternative:** AWS ECS Service Connect TLS with AWS Private CA for managed rotation and additional fleet capabilities. Separate the enterprise managed-PKI track from this minimal reproducible Gate B3 classroom implementation.

## ADR B3-003: Preserve the ledger and database permissions

**Decision:** Create a new bank-read ECS service using the A4 provisioned `seir_bank_reader` principal. It connects to existing Lab 03 RDS via port 5432 and has no SQL write privileges. The gateway has no DB password and security group rules preclude direct access.

## ADR B3-004: Token validation is necessary but insufficient

**Decision:** Require an RS256 JWT from the configured HTTPS issuer, signed audience, scope and account entitlement claims. Pydantic validates the tool arguments and principal structure. OPA evaluates tool/role/scope/account/purpose. Access is denied on unknown tool, malformed token, missing entitlements, undefined OPA response or OPA outage. No client bearer token is passed to bank read adapter. Service-to-service shared secret remains an acknowledged interim weakness.

## ADR B3-005: Explicit retirement of the original A4 MCP service

**Decision:** Do not assert the non-bypassable B3 identity boundary until old unauthenticated A4 MCP ECS service has `runningCount=0`. Use an explicit guarded cutover script only after positive and negative B3 validation. A4 stack `DesiredCount=1` becomes drifted; future deployment automation must reconcile this before A4 changes.

## Service inventory

| Workload | ECS placement | Inbound | Egress | Credentials |
|---|---|---|---|---|
| Auth proxy + localhost MCP + localhost OPA | One ECS task, proxy container + OPA sidecar | ClientSG to 8000, TLS | BankSG to 8765 HTTPS; HTTPS IdP JWKS | Client JWT verified, separate Bank bootstrap token, lab CA |
| Bank read adapter | One private ECS task | GatewaySG to 8765 HTTPS | RDS :5432 | SELECT-only DB password, bootstrap token, signed cursor key, TLS leaf |
| Private negative smoke | On-demand ECS task | None | GatewaySG :8000 HTTPS | Lab CA only; never bank token |
| Existing A4 MCP | Original ECS service | Legacy smoke rules | Legacy bank adapter | Must scale to zero |

## Sequence

1. ECS private client sends HTTPS MCP request + dedicated audience-bound bearer token.
2. Proxy verifies JWT signature and claims via pinned HTTPS issuer JWKS.
3. Pydantic validates tool identity and bounded arguments.
4. Proxy asks localhost OPA sidecar for an explicit allow decision.
5. Approved request is forwarded to localhost MCP runtime; client bearer is *not* propagated.
6. MCP tool uses separate bootstrap credential over CA-verified HTTPS to read adapter.
7. Adapter executes parameterized SELECT against RDS with read-only principal.
8. Proxy, MCP and Bank emit safe correlation events to CloudWatch Logs.

## Explicitly out of scope

Public MCP endpoint, OAuth interactive authorization flow, auto certificate rotation, mTLS, arbitrary agent write tools, CrewAI specialist coordination and LangGraph lifecycle, which will be developed in subsequent gates and projects.
