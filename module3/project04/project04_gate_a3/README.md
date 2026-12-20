# SEIR Foundations — M3 Project 04 Gate A3

## Correlated audit telemetry, safe denials and the MCP banking trust boundary

Gate A3 **extends** Gate A2: the MCP stdio gateway calls only fixed private GET banking routes, and the bank read adapter queries PostgreSQL with a SELECT-only principal. No new tool permissions, no public network listener, no money movement.

### What is new

- `contracts/audit.py`: strict Pydantic audit event contract (`extra=forbid`) with allowlisted reason codes. No account number, raw request, bank payload, token, query string, or exception text is allowed in the audit schema.
- `gateway/backend.py`: unique UUID correlation ID for every request, forwarded to the bank adapter, validated inputs, safe dependency errors, redirect rejection, and structured allow/deny/error audit outcomes.
- `bank_read/app.py`: middleware validates the incoming UUID (only propagates when service token is valid), returns an `X-Correlation-ID` response header and audits the request outcome without its body. The service token is a *bootstrap classroom identity*, not per-user authorization.
- `tests/test_a3_audit.py`: contract, correlation, tamper, authorization and privacy tests.

### Development setup

```bash
cd gate_a3
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

Configure `.env` from `.env.example`, following Gate A2 documentation. Do not commit `.env`. Create and validate the DB SELECT-only role before beginning integration. Start the **private** banking adapter on loopback only for local exercises, and the MCP client over stdio. Run both with stdout reserved for protocol messages and audit logs routed to stderr through logging configuration in your runner.

### Audit examples

All emitted audit JSON events have these typed fields: `schema_version`, `event_id`, `timestamp`, `correlation_id`, `component`, `operation`, `outcome`, `reason_code`, `status_code`, `duration_ms`. A rejected tool input produces `INVALID_INPUT`; an upstream 403 produces `UNAUTHORIZED`; a database outage produces `DEPENDENCY_UNAVAILABLE`. Neither raw response bodies nor bearer tokens are logged.

**Security boundaries:**
- A3 does not replace Gate B OAuth/OIDC or OPA; token verification and user authorization are still outstanding.
- A3 does not give the MCP gateway PostgreSQL credentials or the ability to POST transfers.
- Do not mount the private bank read adapter on the legacy classroom HTTP ALB.
- A3 is validated locally. AWS private network deployment is Gate A4.
- Application logs can be forwarded to CloudWatch after adding appropriate stdout/stderr logging configuration to the ECS tasks.

### Gate A3 Definition of Done

1. Pydantic rejects unknown audit fields.
2. The gateway sends the same UUID that the bank read adapter returns.
3. Only an authenticated service header can supply a trusted correlation ID.
4. Backend 403/404/5xx failures are returned as safe errors without internal payloads.
5. Invalid tool inputs fail before HTTP calls.
6. Audit logs do not include tokens, raw account data, SQL, or URL query strings.
7. SELECT-only bank role and no financial write MCP tool are verified.
8. Instructor records results of full integration tests and any deviations.

### Next: Gate A4

Deploy the gateway and protected banking read adapter privately on ECS Fargate; implement HTTPS access and gate network exposure on completed Gate B identity/authorization controls.
