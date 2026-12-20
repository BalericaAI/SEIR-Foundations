# Gate D1 directory map

- `evidence/contracts.py` — strict Pydantic v2 contracts, enums, manifest invariants.
- `evidence/pipeline.py` — JSONL parsing, redaction, correlation, deterministic ordering, SHA-256 chain and verification.
- `evidence/cli.py` — build and verify commands.
- `fixtures/synthetic_trace.jsonl` — six-source synthetic incident timeline.
- `tests/test_pipeline.py` — safety and tamper tests.
- `README.md` — student objectives, execution and Definition of Done.
- `architecture.md` — boundaries and cryptographic limitations.
- `INSTRUCTOR.md` — classroom grading and failure injection.
- `requirements.txt` — local dependency list.
- `evidence_output/d1-manifest.json` — generated sample; not cloud evidence.
