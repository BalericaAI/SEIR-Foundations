# Gate D2 directory map

```text
project04_gate_d2/
├── README.md                         Student runbook and acceptance criteria
├── architecture.md                   Trust boundaries and threat model
├── directory.md                      This file
├── INSTRUCTOR.md                     Instructor demonstration rubric
├── requirements.txt                  Python dependencies
├── evidence/
│   ├── contracts.py                   D1 strict events and chain manifest
│   ├── pipeline.py                    D1 correlation, redaction and chain
│   ├── cli.py                         D1 verifier/build CLI
│   └── provenance.py                  D2 Ed25519 envelope/trust receipts
├── collectors/
│   ├── cli.py                         D2 offline/CloudWatch read-only CLI
│   ├── cloudwatch.py                  Bounded IAM-authenticated read
│   └── ingest.py                      Strict signed-event intake/quarantine
├── fixtures/
│   └── synthetic_trace.jsonl          Synthetic unsigned D1 fixture
├── scripts/
│   ├── build_synthetic_evidence.py    Six-layer signed synthetic example
│   └── make_demo.py                   Ephemeral public-key/demo signer
├── evidence_output/
│   └── d2-synthetic-collection.json   Generated explicitly synthetic sample
└── tests/
    ├── test_d1_pipeline.py            D1 regression tests
    └── test_d2.py                     Source authentication/adversarial tests
```

No private signing keys are packaged. No AWS resources are modified by these files unless you explicitly run the AWS read-only collector with valid configured credentials.
