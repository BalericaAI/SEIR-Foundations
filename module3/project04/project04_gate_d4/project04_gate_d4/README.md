# SEIR Foundations — Project 04 / Gate D4

## Final capstone: evidence-based security assessment

**Environment:** Synthetic banking lab only. **D4 is an educational assessment, not a certification or production security attestation.** This package includes the runnable D1–D3 evidence engine and adds a D4 matrix, report builder, instructor review rubric, interview talk track and final acceptance checklist.

### Outcome
Students deliver (1) a traceable incident report, (2) strict control-to-evidence matrix, (3) SHA-256 verified D3 synthetic chain, (4) evidence-quality and deployment-gap register, (5) final demo presentation script. Do **not** claim successful live AWS integration without independent operator observations and signer enrollment.

### Run locally
```bash
cd project04_gate_d4
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m capstone --report evidence_output/d3-offline-report.json \
  --matrix frameworks/control_matrix.json --output evidence_output/d4-my-assessment.json
```

The generator refuses to overwrite a previous file. `evidence_output/d4-assessment.json` is an included generated sample. The resulting assessment MUST say `SYNTHETIC_ONLY_NOT_LIVE_VERIFIED` absent externally submitted evidence. Inherited D3 offline test code does not invoke production services. Do not label modeled HTTP 403 or modeled ECS restart as live observations.

### Optional independently collected evidence submission
Collect approved and sanitized instructor-generated artifacts in `external_evidence/` (excluded from the ZIP). Build a JSON list `external_evidence/index.json` with objects such as:
```json
[{
  "control_id": "D4-02",
  "filename": "opa-deny-redacted.txt",
  "description": "Real CloudWatch OPA denial and gateway correlation record",
  "reviewer": "instructor",
  "reviewed_at": "2026-12-20T12:00:00Z",
  "verified_observation": true
}]
```
The tool recomputes the local artifact SHA-256; never supply a guessed hash. It refuses absolute paths and traversal. Run:
```bash
python -m capstone --external-artifact-index external_evidence/index.json \
  --external-root external_evidence --output evidence_output/d4-with-artifacts.json
```
Even when artifacts are present, the verdict remains `EXTERNAL_REVIEW_REQUIRED`. No JSON assertion can prove that reviewer identity was authenticated or cloud evidence was complete. Instructor checks are specified in `LIVE_ACCEPTANCE.md`.

### Framework mapping
See `frameworks/control_matrix.json` and `CONTROL_MATRIX.md`. Mappings are educational interpretations, **not** proof of conformity with an entire security framework. Explicit version: NIST CSF 2.0, NIST SP 800-53 Rev. 5, CIS Controls v8.1, and OWASP Top 10 for LLM Applications **2025**. OWASP's later revisions may renumber entries; preserve version alongside identifier.

Official references:
- NIST CSF 2.0: https://www.nist.gov/cyberframework
- NIST SP 800-53 Rev. 5: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- CIS Controls v8.1: https://www.cisecurity.org/controls/v8-1
- OWASP LLM Top 10 (2025): https://genai.owasp.org/llm-top-10/

### Submission
Submit `d4-assessment.json`, relevant D3 manifest, test output, sanitized screenshots/logs if live, architecture diagram, `CAPSTONE_REPORT.md` completed, `LIVE_ACCEPTANCE.md` evidence checklist, a 5-minute demo with no credentials, and a clear written list of unverifiable claims.

### Safety
No transfers, production customer records, open Internet scanners, forged compliance assertions or identity-provider brute force. IAM logs and artifact hashes do not by themselves authenticate application sources. Do not put secrets in the ZIP.
