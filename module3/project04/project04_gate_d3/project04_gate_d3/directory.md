# Gate D3 Directory

```text
project04_gate_d3/
├── README.md                     Student workflow and live prerequisites
├── architecture.md               Trust boundaries and operational threat model
├── INSTRUCTOR.md                 Instructor rubric and sign-off
├── directory.md                  This file
├── requirements.txt              Dependencies
├── adversarial/
│   ├── __init__.py
│   ├── scenario.py               Pydantic controlled scenario, seven synthetic events
│   ├── cli.py                    Offline exercise CLI (no AWS access)
│   └── acceptance.py             Strict D2 CloudWatch collection format assessment
├── collectors/
│   ├── cli.py                    D2 IAM CloudWatch and signed JSONL intake
│   ├── cloudwatch.py             Bounded read-only CloudWatch fetching
│   └── ingest.py                 D2 signature, receipts and quarantine
├── evidence/
│   ├── contracts.py              D1 strict schemas
│   ├── pipeline.py               D1 correlation and SHA256 manifest
│   ├── provenance.py             D2 Ed25519 verification
│   └── cli.py                    D1 command line
├── fixtures/
│   ├── d3-request.json           Unauthorized account 9999 synthetic request
│   └── synthetic_trace.jsonl     D1 legacy demonstration
├── scripts/
│   └── check_live_evidence.py    Read-only live D2 collection format checker
├── tests/
│   ├── test_d1_pipeline.py       Inherited D1 tests
│   ├── test_d2.py                Inherited D2 tests
│   ├── test_d3.py                D3 scenario safety and evidence tests
│   └── test_acceptance.py        Prevent fake live evidence promotion
└── evidence_output/
    └── d3-offline-report.json    Generated synthetic output
```
