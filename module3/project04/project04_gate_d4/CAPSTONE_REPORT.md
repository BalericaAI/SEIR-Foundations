# Final technical assessment — SEIR Project 04

## Executive summary
This synthetic banking security project couples OAuth/OIDC identity, MCP constrained tools, OPA per-account policy, CrewAI investigative specialists, LangGraph incident checkpoints, and evidence verification. The offline D3 scenario models a scoped agent requesting synthetic account 9999 while authorized for account 1001. **Offline simulation only:** live AWS validation remains pending.

## Scope and boundaries
Banking ledger is authoritative and write-restricted; analysis never directly writes to PostgreSQL. Workflow checkpoints use a separately permissioned database. The authorization gateway must not be bypassable; the prior A4 MCP listener must be retired before operational signoff.

## Scenario
- Identity: `agent.ledger-observer`
- Intended allowed account: `1001`; attempted unauthorized account: `9999`
- Requested tool: `get_account_summary`
- Modeled outcome: deny 403; financial actions: none

## Observations / findings
1. [LOCAL — VERIFIED] Offline evidence manifest hash verifies and signatures are checked against ephemeral demo keys.
2. [NOT LIVE VERIFIED] Actual IdP token issuance and OPA enforcement.
3. [NOT LIVE VERIFIED] End-to-end MCP/B3/C4 source signing and correlation.
4. [NOT LIVE VERIFIED] Genuine LangGraph PostgreSQL checkpoint recovery across ECS tasks.
5. [NOT LIVE VERIFIED] No ledger mutation in an actual AWS test.

## Control coverage
Eight illustrative objectives are detailed in `CONTROL_MATRIX.md`. A local, synthetic trace is not a normative NIST, CIS or OWASP compliance determination.

## Residual risks
Shared classroom bootstrap secret, unsupervised legacy endpoints, missing real source signing, human review identity binding, incomplete cloud integration, and untested failure/recovery paths are blockers to any strong production-grade claim.

## Recommended next actions
Complete B3 and C4 real deployment acceptance, instrument D2 signed event emitters, collect a real authorized deny/allow trace, test inter-task checkpoint recovery, and review database permissions and ledger reconciliation. Anchor final chain digest independently before declaring provenance credible.

## Reviewer signoff
- Reviewer principal: PENDING
- Assessment date: PENDING
- Evidence references: PENDING
- Final verdict: **NOT LIVE VERIFIED**
