# Gate B4 Directory Changes

Reuses all Gate B3 application and infrastructure files. Adds:

- `b4/report.py` — strict Pydantic evidence summary from pytest JUnit XML.
- `tests/test_b4_adversarial.py` — synthetic JWT, OPA, bypass and privacy negative tests.
- `scripts/b4_validate_local.sh` — local pytest + JSON evidence runner.
- `scripts/b4_verify_aws_readonly.sh` — non-mutating AWS infrastructure inspection.
- `README_B4.md` — student runbook and live acceptance conditions.
- `INSTRUCTOR_B4.md` — grading and control verification.
- `INCIDENT_REPORT_B4.md` — reusable human-review evidence template.

Gate B3 `README.md`, `architecture.md` and deployment scripts are retained for prerequisite deployment.
