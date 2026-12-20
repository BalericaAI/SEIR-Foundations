# Gate D1 — Instructor guide

**Prerequisites:** C2 Pydantic contracts and deterministic specialist report; B4 authorization test evidence; C4 checkpoint design. AWS deployment is NOT required to run D1 locally.

**Assessment (100 pts):** strict contract validation (20); single-trace correlation and ordering (20); hash chain tamper detection (20); safe redaction and sensitive data handling (15); source-authentication caveat (15); written gap-to-D2 plan (10).

**Instructor failure injection:**
1. Modify `records[1].event.summary` in generated JSON without changing digest: `verify` must exit 2.
2. Change just `records[1].record_sha256`: chain must fail.
3. Delete a JSONL event and regenerate: a *new* valid chain can still be built, illustrating why independent external digest anchoring is necessary.
4. Add a new unknown event JSON key: input is denied.
5. Change one event correlation ID: assembly is denied.
6. Put `Bearer abc.def` into `summary`: the output should redact it, yet this regex does not guarantee all sensitive strings are removed.

**Do not grade** this gate as cloud-integrated, tamper-proof, nonrepudiable, zero-trust validated, or production compliant. The D1 fixture is generated solely for classroom learning. Never ask students to paste real JWTs or secrets into test evidence.

**Interview prompt:** “How can an entirely valid hash chain still conceal an omitted event?” Expected answer: the chain only proves consistency of the set presented; externally verified source collection and anchored final digests are needed to establish completeness and integrity of provenance.
