# Gate D4 directory

```text
project04_gate_d4/
  capstone/
    __main__.py              # report CLI
    assessment.py            # strict Pydantic report and artifact ingestion
  frameworks/
    control_matrix.json      # eight illustrative control-to-evidence mappings
  evidence/                  # inherited D1 pipeline + D2 signing verification
  collectors/                # inherited bounded D2 CloudWatch collectors
  adversarial/               # inherited D3 deterministic scenario
  fixtures/                  # synthetic request, no customer data
  scripts/                   # D1-D3 helper scripts
  tests/                     # inherited D1-D3 and D4 assessment tests
  evidence_output/
    d3-offline-report.json   # signed SYNTHETIC example
    d4-assessment.json       # GENERATED SYNTHETIC-ONLY assessment
  README.md
  CONTROL_MATRIX.md
  LIVE_ACCEPTANCE.md
  CAPSTONE_REPORT.md
  INTERVIEW_DEMO.md
  INSTRUCTOR.md
  architecture.md
  requirements.txt
```
