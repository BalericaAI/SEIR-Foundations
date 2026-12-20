# Instructor guide — Gate A2

Architecture review: retain Option A. Run isolated private banking read adapter, NOT the original public `/v1/accounts/{id}`. Stdio MCP server is client-launched locally. For students who demand an HTTP endpoint, defer to A4, when an authenticated TLS ingress exists.

Suggested evaluation: (25%) contracts, (25%) tool allowlist and isolation, (20%) backend read-role and private authentication, (15%) paging correctness, (15%) tests and evidence.

Evidence: pytest output, MCP tool list screenshot, a valid synthetic account read, transactions listing (may be empty), 403 for no service token, invalid request rejection, database grants inspection, no changes to ledger.

Negative tests must not mutate financial records. A database outage returns sanitized errors, and gateway never falls back to existing public ALB. Test service token comparisons, account-bound signed cursor and inaccessible transfer API.

Caveats: lab's old RDS principal is a master role, and previous banking API is not user-authenticated; do not copy either into this new gateway. The signing key and service token must be distinct. Real OAuth/OIDC per-account entitlements and OPA belong to Gate B. Source packages do not claim successful live AWS deployment.
