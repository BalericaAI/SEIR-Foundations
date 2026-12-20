# SEIR Foundations / Module 3 / Project 04 / Gate A2

## Scope: two MCP tools and a dedicated private banking read adapter

**Option A:** MCP client -> MCPServer (stdio) -> Pydantic v2 -> authenticated private FastAPI read adapter -> PostgreSQL.

This package is an **additive implementation**, not an edit/replacement of Lab 03's existing FastAPI or transfer service. Existing data must stay intact. There is **no network-exposed MCP server in Gate A2**. The stdio gateway is for local instructor-controlled MCP client testing only. The separate banking-read adapter is intended for private network deployment in Gate A4; do not attach it to the public Lab 03 ALB.

### Why a separate adapter instead of attaching to existing FastAPI?
Existing Lab 03 `GET /v1/accounts/...` has no application authentication and shares an ALB with the transfer endpoint. A new dedicated private FastAPI adapter with SELECT-only database credentials avoids accidentally expanding that public attack surface. It remains the banking service's read-only API, not a DB connection owned by MCP.

## Files
- `gateway/server.py`: MCP SDK v2 `MCPServer` with exactly two read-only tools and stdio transport.
- `gateway/backend.py`: fixed-path Banking API HTTP client with service token and TLS-or-loopback enforcement.
- `contracts/models.py`: Pydantic v2 request, response and evidence envelope contracts.
- `bank_read/app.py`: private HTTP banking read API with authenticated fixed GET endpoints.
- `bank_read/cursor.py`: HMAC-protected keyset paging cursor, scoped to account.
- `bank_read/sql/grant_readonly.sql`: provisioning template for an isolated SELECT-only database role.
- `tests/`: contract, gateway isolation and adapter-auth tests.

## Prerequisites
Python 3.11+, Lab 03 synthetic database initialized. Install from project root:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

For a real local synthetic ledger test, create a **non-master** database role via instructor-controlled SQL and assign its password through secure secret handling. Never grant write permissions. Copy `.env.example` to `.env`, fill secure values and explicitly export them. The initial example strings are not valid secrets.

Start *only the private banking adapter* on loopback for development:

```bash
uvicorn bank_read.app:app --host 127.0.0.1 --port 8765
```

Then, from a different terminal with the same configured environment variables, start the MCP server over stdio:

```bash
python -m gateway.server
```

`stdio` is a protocol transport, not a terminal menu. Use an MCP-compatible client/Inspector configured to launch `python -m gateway.server` and supply the environment variables via its secure environment configuration. Don't type MCP JSON by hand into this process. Tool discovery should return exactly `get_account_summary` and `get_transaction_history`.

For a quick HTTP read adapter smoke test (local only, synthetic account 1001):

```bash
curl -fsS -H "X-Internal-Service-Token: $BANK_READ_TOKEN" \
  http://127.0.0.1:8765/internal/v1/accounts/1001
```

### Limits and security
- No tools for transfer submission, mutations, arbitrary SQL, or URL fetch.
- MCP gateway contains no database credentials and never connects to TCP/5432.
- Read adapter uses a separate PostgreSQL role with SELECT only and fixed parameterized SQL.
- Bootstrap service token is **NOT** user-level authorization. The read adapter assumes only explicitly instructor-authorized synthetic account access. Do not use with real accounts, tenants, PII, or external users.
- For A4 use **private network** routes plus authenticated TLS and runtime secrets, or continue local-only. ECS task definitions, internal ALB/Service Connect, security groups, certificates and deployment steps are not delivered by A2.
- Gate B adds validated OAuth/OIDC user tokens, per-account authorization and OPA. Until then there is no public MCP access.
- No direct DB access from MCP; no sharing Lab 03 master account credentials.
- Audit correlation IDs are passed to the bank adapter; Gate A3 will expand audit schema and propagation.
- MCP SDK uses `MCPServer` in v2; legacy v1 calls it `FastMCP`. Pin SDK major version for reproducibility.

### Definition of done
1. Test suite passes in a suitably equipped environment.
2. MCP tool list contains only two permitted reads.
3. Requests with invalid identifiers, limits, extra fields or malformed cursors fail.
4. Missing/invalid backend service token gets 403; missing backend configuration fails closed.
5. MCP cannot mutate RDS or invoke banking transfer endpoints.
6. Independent DB role has SELECT-only grants; actual DB proof required before deployment.
7. Demonstrate account and history reads against synthetic seeded records, with no ledger mutation.

**Validation note:** Tests in this package use mocks and FastAPI TestClient; PostgreSQL integration and MCP client end-to-end tests require local environment installation and services. This is not an AWS deployment package.
