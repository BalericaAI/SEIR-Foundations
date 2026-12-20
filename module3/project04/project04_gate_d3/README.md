# SEIR Foundations — Project 04 / Gate D3

## Controlled adversarial investigation and end-to-end evidence

**Scope:** Synthetic financial data only. Instructor-owned lab accounts only. No brute force, Internet targeting, transaction writes, production identity providers, or unapproved scans.

**This package ships TWO distinctly different verification paths.**

1. **Offline executable proof** (`adversarial/`, D1/D2 evidence engine): a deterministic Pydantic-modeled unauthorized account request from a valid-but-underprivileged agent; simulation of JWT success, OPA deny, MCP block, CrewAI findings, LangGraph review/rejection, and ECS observation; **seven** signed synthetic events with per-source ephemeral Ed25519 keys; D2 source receipts and D1 hash-chain verification. It DOES NOT connect to real JWT, MCP, OPA, CrewAI, LangGraph or ECS. The `403` is a *simulated* expected status, not an HTTP response.
2. **Real environment acceptance**: instructor performs a real private HTTPS MCP tool call with an IdP-issued JWT, watches policy deny, runs CrewAI and LangGraph workflow with PostgreSQL checkpoints across distinct ECS tasks, captures signed CloudWatch events from instrumented services through an IAM-authorized D2 collector, and assesses the trace with `scripts/check_live_evidence.py`. *These integrations are prerequisites, not implemented by this bundle.*

### Learning objectives
- Explain why successful authentication is not authorization.
- Exercise an out-of-scope account read (`agent.ledger-observer`, account 9999; authorized only for account 1001).
- Verify deny evidence from OPA AND blocked forwarding at MCP.
- Produce correlated incident evidence from all six defined source types.
- Distinguish cryptographic source attestation from IAM log-reading permissions.
- Demonstrate persisted LangGraph checkpoints, human approval and safe ECS recovery **when live integration is available**.
- Reject modified evidence manifests, missing receipts and cross-incident data.

## Offline execution (works without AWS or model API)

```bash
cd project04_gate_d3
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m adversarial.cli --input fixtures/d3-request.json --output evidence_output/my-d3-report.json
```

The CLI REFUSES to overwrite an existing report. Choose a new path for each run. Inspect `scenario`, `evidence.manifests`, `receipts`, and `warnings`. **Ephemeral fixture keys are intentionally not persisted**, so this is a classroom demo, not an external proof of producer identity. Seven events originate from six *types* of source; LangGraph contributes two events.

Example expected output:

```text
SYNTHETIC DENY 403; source-signatures=7; manifest-verified=true
```

The scenario starts `TOKEN_ACCEPTED` and ends `REVIEW_REJECTED`. It intentionally does **not** perform a real checkpoint restart; the `TASK_OBSERVED` phase is an illustrative event, not an AWS execution record.

## Instructor-run live acceptance (requires separately deployed, integrated system)

**Preconditions — STOP if any are missing:**
1. B3 is deployed with a genuine trusted IdP, private gateway listener, validated TLS chain, verified OPA policy and no accessible old A4 unauthenticated path.
2. D2 signing emitters are independently provisioned into each participating service with *distinct protected signing keys*. The D2 public key registry is maintained outside the untrusted log stream. The existing unsigned B3/C4 logs alone do not pass.
3. C4 LangGraph PostgreSQL checkpointer has completed migrations, real CrewAI or deterministic bounded specialists are available, and an authorized instructor can start/inspect/resume the same incident across different ECS tasks. B3-to-C4 MCP evidence ingestion is **not already wired** and must be integrated for the full claim.
4. A synthetic ledger account 1001 exists; test identity is entitled to 1001 and **not** 9999. Only the read tool is requested. No write tool is deployed.
5. The instructor has identified relevant CloudWatch log groups, read-only IAM permissions and explicit written authorization to test this AWS account.

**Live manual test sequence:**
- Record a fresh incident UUID and correlation UUID; propagate both through actual emitter telemetry. Record AWS account, region, deployment digest and time window outside the signed event data. Never log the bearer token.
- With a real issuer-issued JWT, call the private MCP gateway over *verified* HTTPS to read synthetic account 9999. Capture the HTTP/JSON-RPC outcome as observed, not guessed. Expect policy denial. Verify the bank adapter received **no** corresponding SELECT request.
- Test account 1001 separately to confirm valid scoped access and prevent a broken global-deny configuration from falsely passing security review.
- Feed the denied attempt into the real C4 incident lifecycle. Start an ECS task; pause HIGH severity for human review; replace the ECS process; inspect with a new task; use a separately authorized reviewer identity to resume with an explicit rationale; verify there was no extra specialist action and no financial mutation.
- Collect actual signed CloudWatch events within a bounded 24-hour window using IAM. Check the D2 receipts, manifest chain and required source coverage. If events remain unsigned, classify as incomplete/unverified; do not synthesize replacement events.
- Verify A4 legacy MCP running task count is 0, private security group path is correct, B3 JWKS and OPA are in use, TLS verification is enabled and checkpoint RDS is separate from financial ledger.

### Read-only CloudWatch collection (D2 collector)

Create `live-trust.json` offline from the actual enrolled public keys and log group names (DO NOT include private keys). Format:

```json
{
  "keys": [
    {"source":"jwt","key_id":"jwt.prod.2026-12","public_key_b64":"BASE64_32_BYTE_PUBLIC_KEY"}
  ],
  "log_groups": [
    {"source":"jwt","log_group":"/aws/ecs/your-b3-auth-group","stream_prefix":""}
  ]
}
```

Repeat actual registry entries for the six source categories and their configured log groups. CloudWatch collection accepts at most six source log groups and requires a bounded time window:

```bash
python -m collectors.cli --config live-trust.json --cloudwatch \
  --start-ms START_UNIX_MILLISECONDS --end-ms END_UNIX_MILLISECONDS \
  --output evidence_output/d3-cloudwatch.json

python scripts/check_live_evidence.py \
  --collection evidence_output/d3-cloudwatch.json \
  --incident-id INCIDENT_UUID --correlation-id CORRELATION_UUID \
  --output evidence_output/d3-live-assessment.json
```

The checker **rejects local fixture receipts**, missing source events, missing denials, bad hashes, missing receipts, inconsistent incident IDs, or unexpected quarantine. A PASS means *this limited evidence-format checklist passed*; it is NOT a claim of real IdP, TLS, SG, reviewer authentication, or recovered checkpoint. Those require instructor-verified independent artifacts.

### Negative tests
- Change one manifest event: SHA-256 verifier should reject it.
- Remove OPA-denied event: policy evidence incomplete.
- Replace JWT with ID token or wrong audience: reject at resource server (live).
- Stop OPA process: fail closed (live).
- Attempt old unauthenticated A4 endpoint: deny/no listener (live).
- Restart ECS incident task; inspect/resume: original checkpoint persists and analysis not replayed (live).
- Revoke account entitlement: access previously allowed should now deny (live).

## Submission
Submit offline JSON report; pytest output; separately obtained signed live collection (when implemented); checksum/digest of artifacts; network/TLS/OPA/JWKS evidence; pre/post bank ledger integrity comparison; three ECS task IDs; workflow checkpoint IDs; reviewer identity evidence; exception list. **Mark incomplete rather than inventing evidence.**

See `INSTRUCTOR.md`, `architecture.md`, and `directory.md`. This material is instructional and not a production penetration-testing authorization.
