# SEIR Foundations — Module 3 / Project 04 / Gate D2

## Authenticated Source Collection & Evidence Provenance

**Educational purpose:** Connect Gate D1's strict evidence manifest and SHA-256 chain to authenticated signed event envelopes and an IAM-authenticated **read-only** CloudWatch collection path. D2 includes working Python collectors and tests. **It has not been deployed into AWS; the existing B3/C4 emitters do not yet produce D2 signed envelopes.** Source-authenticated live collection therefore requires deliberate service instrumentation first.

### What D2 means by "authenticated"

1. **Transport authentication** — a boto3 CloudWatch Logs API call is signed with AWS IAM credentials. That authenticates the *collector to AWS*, not who wrote each log entry.
2. **Emitter authentication** — an individual JWT, OPA, MCP, CrewAI, LangGraph, or AWS instrumentation service signs a canonical, strict Pydantic `RawEvent` using a service-specific **Ed25519 private key**. The D2 collector validates the signature against a separately provisioned, pinned public key whose record binds the `key_id` to exactly one `source`.
3. **Verified source claim** — only the collector sets `source_verified=true` after signature verification. The producer must send `source_verified=false`. A record with a forged claim, unknown key, wrong source, altered signature or malformed schema is quarantined; its body is never copied into a report.
4. **Integrity and correlation** — verified events are grouped by `(incident_id, correlation_id)` and assembled into D1 SHA-256 manifests; duplicates across a collection run are rejected.
5. **Provenance limits** — a valid source signature proves possession of a key pinned in **your registry**, not that a human identity, specific ECS task or official AWS control plane actually originated the record. Source-key enrollment, key compromise response, assured clock synchronization, complete-delivery evidence, independent digest anchoring and immutable storage are **out of scope** until D3/D4.

### System map

```text
JWT audit emitter ─┐
OPA decision emitter│
MCP gateway emitter │        Private source-specific keys
CrewAI report emitter├── signed JSON envelopes -> CloudWatch Logs
LangGraph emitter   │                                │
AWS observer emitter┘                                v
                             IAM-authenticated read-only D2 collector
                                         │
                       strict schema + pinned Ed25519 validation
                                         │
                 ┌───────────────────────┴──────────────────────┐
                 v                                              v
          verified event                                 quarantined digest
                 │                                        (no raw payload)
                 v
         D1 correlation + SHA-256 chain -> D2 manifest + receipts
```

### Quickstart: safe local tests

```bash
cd project04_gate_d2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python scripts/build_synthetic_evidence.py
```

Output: `evidence_output/d2-synthetic-collection.json`. It contains six **synthetic** source signatures verified against ephemeral in-process keys. No private keys are written to disk. A `true` `source_verified` field there means verified against the *synthetic key registry*, **not** authenticated production evidence.

### Optional classroom signed-envelope demo

```bash
python scripts/make_demo.py demo_output
python -m collectors.cli \
  --config demo_output/trust.demo.json \
  --input-jsonl demo_output/jwt.jsonl \
  --source jwt \
  --output evidence_output/d2-demo-jwt.json
```

The `make_demo.py` script creates a temporary independent key per layer and writes only their **public** keys and signed demonstration events to disk. Students should deliberately modify the signed event's summary or `source` and confirm collector exit code `2` with a quarantine entry.

### Connecting a *real* ECS service

**Preconditions:** B3 positive/negative JWT+OPA live tests, no bypassable A4 MCP listener, private encrypted connections, C4 checkpoint tests and secure private-key distribution. These prerequisites were not verified by the D2 package.

1. Add an explicitly scoped D2 event-emitter adapter to **each** service (JWT proxy, OPA decision wrapper, MCP gateway, CrewAI task wrapper, LangGraph state-transition wrapper, separate AWS observer). Existing B3 JSON logs are not signed envelopes and **must be quarantined**, not silently upgraded to source-verified.
2. Provision unique Ed25519 keys per service via an approved secret-management process. Do not export master or account credentials into logs. Restrict signing key use to its application role; place **only public keys** into an operator-managed `keys` registry. Log key rotation events and retain older public keys for historical verification.
3. Put only metadata/allowed identifiers in `RawEvent`: no bank balances, raw JWTs, transaction details, prompts, arbitrary user inputs, private keys or secrets. Avoid storing untrusted attacker strings. Map legacy B3 proxy audit fields through a **reviewed mapping layer**, not an arbitrary automated parser.
4. Configure distinct CloudWatch log groups or stream prefixes per source and restrict the collector IAM role to `logs:FilterLogEvents` on those groups. CloudWatch logs access is a read-only query, not an assertion about data completeness.
5. Use the following **operator-created file**, stored outside Git, with public keys and an allowlist of the real log groups:

```json
{
  "keys": [
    {"key_id":"jwt.prod-2026-12", "source":"jwt", "public_key_b64":"BASE64_PUBLIC_ED25519_KEY"}
  ],
  "log_groups": [
    {"source":"jwt", "log_group":"/aws/ecs/seir-m3-jwt", "stream_prefix":"jwt/"}
  ]
}
```

Use a narrow, explicit time window, for example (replace with your real UTC millisecond times):

```bash
python -m collectors.cli \
  --config config/operator-trust.json \
  --cloudwatch \
  --start-ms 1797761600000 \
  --end-ms 1797761900000 \
  --output evidence_output/d2-live.json
```

If any entry is unsigned, invalid, exceeds the read budget or has a bad source mapping, collection either exits nonzero or preserves its digest-only quarantine. **Do not claim a successful end-to-end audit when quarantine is nonempty.**

### Evidence outputs

The CLI writes `manifests`, `receipts`, `quarantine`, and `claims`. A receipt records a signed source key ID, event ID, canonical signed-payload digest, collector time and log locator. D1 chains are reproducible; receipts are not cryptographically anchored externally. The `cloud_origin_proven=false` and `complete_log_delivery_proven=false` declarations are intentional.

### Instructor acceptance checklist

- [ ] 46 Python tests pass locally, including all D1 regression tests.
- [ ] Students can explain why IAM-signed CloudWatch reads **do not** authenticate log messages.
- [ ] Test corruption, unknown keys, source spoofing, duplicate IDs and unsigned B3 logs; none become source-verified.
- [ ] Demonstrate independently managed public-key enrollment and one real signed emitter in an approved lab.
- [ ] Verify collector IAM read-only scope and CloudWatch group allowlist.
- [ ] Test actual logs with a real IdP/OIDC/MCP/OPA end-to-end incident.
- [ ] Confirm D1 manifest digests, receipt counts, missing-log/collection completeness and retention policy.
- [ ] Record unverified runtime dependencies as **pending**, not passed.

### Forward gates

- **D3:** Live adversarial end-to-end scenario, evidence correlation, signed emitter rollout, failed-event and recovery drills.
- **D4:** Source authenticity audit, retention/immutability, independent chain anchoring, compliance mappings, final defense report.

**Guardrails:** Authorized synthetic-data-only testing; bounded read-only AWS access; no unsanctioned penetration testing, production financial data, financial write tools, or unreviewed raw log exports.
