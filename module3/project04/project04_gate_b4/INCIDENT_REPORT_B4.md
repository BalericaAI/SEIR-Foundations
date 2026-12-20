# Gate B4 — Security Validation Report

- Student:
- Date (UTC):
- Git commit / policy revision:
- AWS account alias and Region (no secrets):
- B3 ECS cluster and service identifiers:
- Synthetic scope / test authorization:

## Evidence summary

| Test ID | Input category (no token/data) | Expected | Observed | Correlation ID | Pass/Fail |
|---|---|---|---|---|---|
| JWT-01 | wrong audience | 401 | | | |
| OPA-01 | out-of-scope account | 403 | | | |
| OPA-02 | policy unavailable | 503 | | | |
| NET-01 | legacy A4 bypass | runningCount=0 | | | |
| TLS-01 | invalid hostname or CA | rejected | | | |
| AUD-01 | correlated event | matched IDs | | | |

## Findings and remediation

Finding ID, severity, source, affected control, sanitized evidence hash, proposed remediation, owner, retest result.

## Declarations

- No real customer/account data or financial ledger writes used.
- No secrets, tokens, private keys or account balances included in submitted evidence.
- OPA CLI, live IdP integration, AWS network and TLS results separately distinguished from local mocks.
- Reviewer approval / date:
