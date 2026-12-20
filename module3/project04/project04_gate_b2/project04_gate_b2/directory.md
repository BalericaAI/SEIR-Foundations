# Gate B2 directory

```text
project04_gate_b2/
  README.md                   Student guide and limits
  INSTRUCTOR.md               Instructor verification scenarios
  architecture_b1_reference.md  Previous B1 design
  requirements.txt            JWT, Pydantic, HTTP and test dependencies
  b2/
    contracts.py              Strict principal / tool request / policy models
    identity.py               RS256 JWT access token verifier with fixed JWKS origin
    policy.py                 OPA remote policy adapter (fail closed)
    proxy.py                  Authenticated MCP HTTP proxy (loopback upstream)
    serve.py                  Loopback-only local entrypoint
  policies/
    banking.rego              Policy code (allowlist, scopes, roles, accounts)
    banking_test.rego         OPA unit tests
  scripts/start_private_mcp.py  Local MCP upstream bound to 127.0.0.1
  tests/test_b2.py            JWT, account-scope, policy-outage and proxy tests
```
