# Instructor Guide — Gate D3

## Objective

Students demonstrate correct separation of authentication, authorization, agent analysis, durable workflow, and signed evidence across an approved synthetic banking incident. The offline lab is runnable without cloud dependencies; live acceptance is intentionally separate.

## Delivery plan (suggested 2 sessions)

- **Session A (75 min):** Revisit B3 scope policy and D2 provenance; run 66-test suite, run `python -m adversarial.cli`, inspect seven receipts and hash-chain records, deliberately tamper a record, verify rejection. Identify where the apparent HTTP 403 and ECS observation are simulated.
- **Session B (90 min, only after prerequisites):** Instructor performs real signed CloudWatch collection, IdP scoped denial and allowed control read, actual LangGraph multi-task recovery, and records independent controls. If services are not yet instrumented, Session B becomes an architecture integration workshop and must remain **NOT VERIFIED**.

## Rubric (100 points)

| Area | Points | Passing evidence |
| --- | ---: | --- |
| JWT authentication versus entitlement | 15 | Real token issuer/audience/scope and unauthorized-account denial explained |
| OPA + MCP fail-closed enforcement | 15 | Valid 1001 read vs denied 9999, OPA outage blocked, no forwarding |
| Pydantic and specialist report boundary | 15 | Strict input rejection, evidence refs tied to correlation IDs, no financial tool actions |
| LangGraph ECS restart | 20 | Three distinct ECS task IDs, checkpoint ID, no repeated analysis, human review identity proof |
| Six-source signed provenance | 15 | Public key registry provenance, seven source signatures, receipt-to-manifest coverage |
| Tamper and completeness handling | 10 | Modified digest fails, missing/quarantined logs called incomplete |
| Documentation and governance | 10 | Safe test authorization, no production targeting, ledger before/after evidence |

**Score live-only items as pending** when infrastructure or real IdP unavailable. Offline-only completion cannot receive a production integration certification.

## Instructor test controls

- Set AWS budget guardrails (C4 creates separate RDS) and clean up test tasks after the exercise.
- Confirm legacy A4 unauthenticated service is off and CloudFormation drift is reconciled.
- Confirm student roles cannot retrieve source signing private keys or bank DB credentials.
- Reserve test account 9999 as non-entitled, not a real customer's record.
- Record actual timestamps and monitor clock skew before claiming a strict trace ordering.
- Do not place raw JWT, balances or secrets in submitted evidence.

## Common failure modes

1. **Student says 'signature verified = AWS authentic'.** Correct: fixture signatures only prove the ephemeral fixture keys signed their own events; live origin needs trusted key enrollment and emitter controls.
2. **Student thinks OPA denial proves MCP blocking.** Require both events and bank adapter non-receipt evidence.
3. **Student claims ECS recovery from the synthetic event.** Require three real task IDs and a saved checkpoint.
4. **Student uses local JSONL with `transport=fixture` to pass live acceptance.** Checker rejects this.
5. **Student marks missing logs as successful no-activity.** Incomplete collection cannot prove absence.
6. **Student reports arbitrary `--reviewer instructor` as proof of identity.** Require verifiable IdP/role identity and audit linkage.

## Instructor sign-off template

```text
Gate D3 execution mode: OFFLINE ONLY / LIVE AWS
Instructor-owned account authorized: YES / NO
Real JWT+OPA tests: PASS / FAIL / NOT VERIFIED
MCP direct bypass closure: PASS / FAIL / NOT VERIFIED
Signed source attestation: PASS / FAIL / NOT VERIFIED
CloudWatch bounded collection: PASS / FAIL / NOT VERIFIED
LangGraph three-task recovery: PASS / FAIL / NOT VERIFIED
Reviewer authentication: PASS / FAIL / NOT VERIFIED
Financial ledger unchanged: PASS / FAIL / NOT VERIFIED
Incident ID:
Correlation ID:
Evidence manifest final SHA256:
Outstanding limitations:
```
