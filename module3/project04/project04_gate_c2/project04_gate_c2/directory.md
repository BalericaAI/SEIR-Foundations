# Gate C2 — file map

```text
project04_gate_c2/
├── README.md                   # student runbook and security limitations
├── INSTRUCTOR.md               # assessment and next-step guidance
├── directory.md                # this file
├── requirements.txt            # deterministic unit-test requirements
├── requirements-live.txt       # opt-in CrewAI runtime dependency
├── pytest.ini                  # repo-local module imports
├── demo.py                     # exercise entry point
├── common/
│   └── schemas/
│       └── contracts.py        # IncidentEvent / Evidence / Finding / SpecialistReport
├── crews/
│   ├── deterministic.py        # reproducible role simulation, no model calls
│   ├── live.py                 # opt-in CrewAI 4-agent implementation
│   └── runner.py               # boundary for future LangGraph node
├── fixtures/
│   └── incident.json           # unverified synthetic MCP denial fixture
└── tests/
    └── test_contracts.py      # contract, denial and output-integrity tests
```

`common.schemas` is the only source of truth for contracts in C2. When combining gates, resolve shared module paths explicitly; don't copy divergent schemas into multiple service repos.
