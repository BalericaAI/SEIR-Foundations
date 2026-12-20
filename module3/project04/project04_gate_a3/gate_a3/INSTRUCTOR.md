# Instructor notes — Gate A3

This is a security-control and telemetry lab, not a full SOC or compliance engine. Review logs for secrets and DB rows before approving deployment.

## Instructor verification
- Run full `pytest -q` with requirements installed and local SELECT-only PostgreSQL principal; also run an actual database-backed read.
- Show that an anonymous request to private banking route yields 403, and the caller cannot force an arbitrary correlation ID into the audit log.
- Verify allowed service-token request propagates the UUID.
- Break the bank adapter or return HTTP 503 and demonstrate safe error and `DEPENDENCY_UNAVAILABLE` audit.
- Reuse a gateway MCP tool to attempt a transfer; ensure no such tool exists.
- Validate `.env` remains excluded from version control; CloudWatch exports and incident artifacts contain no secrets or financial PII.

## Limitations/next hardening
- The static internal service token is a classroom transitional credential, not OIDC, OPA or workload identity.
- Authentication is not authorization to a specific account; Gate B must enforce user/tool/resource-scoped policies.
- A3 does not deploy AWS infrastructure. For ECS ensure appropriate private ingress/egress and never route adapter via legacy public ALB.
- Logging currently uses standard Python logging; ensure your runner configures structured logs to stderr for stdio MCP protocol integrity.
- Review FastAPI exception handlers and standard access logs as part of real deployment hardening.
