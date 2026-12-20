# Gate D2 — Authenticated Collection Architecture

## Boundaries

1. **Producer:** six logical independent sources: JWT proxy, OPA policy wrapper, MCP tool gateway, CrewAI analysis boundary, LangGraph transition boundary and AWS metadata observer. Signing keys are segregated per emitting source. A signed envelope is canonical Pydantic `RawEvent` JSON plus Ed25519 signature and key ID.
2. **CloudWatch transport:** an IAM-authorized boto3 `filter_log_events` call reads only operator-configured log groups and a <=24h explicit time range. IAM authenticates **the query**, not the emitter.
3. **Collector:** trusts only pinned `(key_id, source, Ed25519 public key)` mappings from an independently managed public-key file. It never trusts the submitted `source_verified` flag. It rejects invalid, unsigned, unknown-source, duplicate or tampered records.
4. **D1 evidence store:** groups accepted events by incident/correlation and builds canonical SHA-256 chains. A manifest doesn't prove *all* logs arrived or prevent complete-manifest replacement.
5. **Quarantine:** digest-only rejection manifest with a configured-source and locator; no raw potentially secret-bearing log messages.

## Trust threat model

| Threat | Current control | Residual risk |
|---|---|---|
| Attacker forges `source_verified=true` | Reject unless collector sets it after Ed25519 verification | Malicious/stolen signing key |
| OPA log injected into MCP stream | Trust registry source binding plus configured log-group source | Compromised application using legitimate key |
| Replay of same event | Duplicate ID rejected within run | Cross-run replay without durable deduplication state |
| CloudWatch transport MITM | AWS TLS+SigV4 SDK authorization | Group writers may still inject unsigned lines |
| CloudWatch events missing | Reject collector pagination cap overflow | CloudWatch delivery/completeness not independently attested |
| Changed payload | Canonical signed-field verification | Key compromised; re-signing possible |
| Evidence chain replaced | Hash check only | D4 needs independent signed anchor and immutable retention |
| Sensitive log content | Strict fields and quarantine digest only | Summary redaction is best effort, not data-loss prevention |

## Important B3/C4 integration gaps

B3 JWT proxy currently logs an unsigned JSON structure with `component`, `correlation_id`, `subject_present`, `method`, `outcome`, `reason_code`, `duration_ms`. It lacks an `incident_id`, D2 signature and an authenticated subject reference. Existing A3 gateway audit events and C4 workflow CLI output similarly lack the D2 cryptographic envelope. **Do not parse those logs as source-authenticated without modifying their emitters and designing secure incident ID propagation.** An authenticated observer may sign a derived event, but then the signer's provenance is the observer, not the original service event.

For the 'AWS' source, a classroom observer may sign *its own observation* of ECS task state. Its signature **does not** equate to an AWS-signed CloudTrail or ECS event. Treat actual CloudTrail/S3 digest verification as a separate, explicit control.
