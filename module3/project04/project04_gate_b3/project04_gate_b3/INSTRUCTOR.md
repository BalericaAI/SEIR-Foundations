# Instructor Notes — Project 04 Gate B3

## Goal and demonstration

Explain the difference between *private networking*, *authentication*, *authorization*, and *workload identity*. The bank's SELECT-only DB principal does not protect account-level access; the JWT proxy and OPA policy must additionally constrain accounts and tools. Demonstrate all three layers independently.

## Previous gates: what B3 inherits

- A4: private MCP and bank read adapter, Cloud Map, Secrets Manager, RDS reader login. A4 authenticates requests between gateway and read adapter with a shared bootstrap token; the MCP listener itself has no user authorization.
- B2: RS256 JWT verifier, strict Pydantic `Principal`/`ToolRequest`, OPA policy and a fail-closed JSON-RPC proxy. Prior Python unit tests do not equal a real IdP integration.
- B3: proxy and loopback-only MCP share a Fargate task, OPA is a second container in that task, HTTPS-terminating banking adapter is separate Fargate task. No public DNS/ALB. The dedicated `ClientSG` only permits access to proxy:8000.

## Instructor checks

1. CloudFormation stack status and resources; two ECS services RUNNING.
2. Check `GatewaySG` has ingress only from `ClientSG:8000`, and **zero** rule for `:8001`, `:8181`, `:5432`.
3. Check `BankSG` has ingress only from `GatewaySG:8765` and `DatabaseSecurityGroup` has new ingress from `BankSG:5432`.
4. Validate CA and server SAN via client TLS verification; ensure *no* `verify=False` in code.
5. Verify JWT issuer/JWKS/audience and ensure IdP emits signed scopes, roles and permitted account IDs. An opaque access token requires a different validation method.
6. Collect evidence of OPA allow/deny, and fail-closed OPA-unavailable test in isolated classroom deployment.
7. Confirm bank reader role permits SELECT only; direct RDS networking from gateway is denied.
8. Run negative smoke and real IdP positive MCP tool call. Be explicit: automated smoke tests **do not** demonstrate authorization allow path.
9. Disable A4 legacy MCP and record CloudFormation drift; rerun `verify.sh`.

## Controlled fault injection

During a scheduled class exercise only, stop OPA container/task or point a *test instance* at an unavailable policy endpoint. The proxy should deny with 503 and should never fall back to allow. Do not disrupt active classrooms without coordination.

## Reproducible student evidence

Require `architecture.md`, task/service/SG metadata with redacted account IDs, one real permitted invocation, forbidden account invocation, invalid token attempt, OPA outage trace, TLS verification, and legacy listener retirement proof.

## Limitations and next phase

- The 7-day classroom CA is not automated rotation. Provision a supported managed PKI (e.g. Service Connect + AWS Private CA) for extended deployments; AWS's default Service Connect TLS rotation is not five-minute certificates.
- A4's bootstrap service token remains in use between gateway and read adapter. Replace with authenticated workload identity in the hardening track.
- No public MCP OAuth discovery/consent flow; to support remote clients, add a secure IdP-aware HTTPS edge and correct protected-resource metadata. Keep this private until then.
- No live AWS/Docker test was run while constructing the package; AWS CloudFormation validation, runtime SDK compatibility, and IdP interop remain pending.
