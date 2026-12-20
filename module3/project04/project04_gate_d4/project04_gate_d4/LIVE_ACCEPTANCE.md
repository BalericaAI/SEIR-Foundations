# Live acceptance register — instructor verification only

Status values: **PENDING**, **OBSERVED**, **FAILED**, **NOT_APPLICABLE** with rationale. The included D3 fixture is PENDING across the board for these live checks.

| Required proof | Status | Independent observation to preserve |
|---|---|---|
| B3 IdP auth | PENDING | Issuer, audience, JWKS thumbprint, redacted accept/deny trace |
| OPA and MCP denial | PENDING | OPA input/output policy version, MCP response, account 1001 allow and 9999 deny |
| MCP original path retired | PENDING | A4 ECS runningCount=0, SG ingress inspected, bypass test denied |
| Source instrumentation | PENDING | Per-component protected signing key, enrolled public-key registry and rotation policy |
| AWS CloudWatch trace | PENDING | IAM read event receipt, log group, stream, event timestamp, account/region |
| Transport TLS | PENDING | Valid trust chain and hostname verification on all required network hops |
| CrewAI findings | PENDING | Pydantic report with real evidence IDs; no unapproved tools |
| LangGraph ECS recovery | PENDING | Task IDs 1/2/3; same thread ID, checkpoint ID, no duplicate analysis |
| Human review identity | PENDING | Actual authenticated reviewer principal, authorization, rationale, timestamp |
| Ledger unchanged | PENDING | Before/after synthetic account ledger integrity reconciliation |
| Financial privilege boundaries | PENDING | PostgreSQL grants and security-group reachability validation |
| Independent evidence anchor | PENDING | Separately retained manifest digest, durable evidence retention controls |

## Signoff requirements
Reviewer signs only after reviewing artifacts outside this report, with tested provenance. The report builder is deliberately incapable of upgrading an artifact to automatic compliance PASS. If key preconditions B3/C4 signing or integration are absent, document a **BLOCKER** and do not manufacture replacement logs. Real AWS deployment was not performed when this package was authored.
