# Gate A4 directory structure

```text
project04_gate_a4/
├── README.md                  # Student runbook
├── INSTRUCTOR.md              # Instructor evidence and limitations
├── directory.md
├── Dockerfile.mcp             # Private MCP gateway image
├── Dockerfile.bank-read       # Private bank read adapter + one-off DBA image
├── requirements.txt
├── gateway/                   # A3 read-only tool server and HTTP client
├── bank_read/                 # A3 FastAPI adapter; A4 RDS secret fields
├── contracts/                 # Pydantic v2 audit, tool request and response
├── deployment/
│   ├── serve_mcp.py           # MCP Streamable HTTP listener, private VPC only
│   ├── serve_bank.py          # FastAPI private adapter listener
│   ├── provision_role.py      # ECS one-off admin task
│   ├── verify_reader.py       # ECS one-off least-privilege verification
│   └── smoke_mcp.py           # ECS one-off MCP test client
├── infra/a4.yaml              # A4 add-on CloudFormation, base stack untouched
├── scripts/
│   ├── lib.sh                 # Safety guards, stack outputs, task runner
│   ├── deploy.sh              # Immutable ECR image build + CFn deployment
│   ├── provision.sh           # One-off role provision and verify
│   ├── verify.sh              # ECS status + MCP smoke + DB permissions
│   └── cleanup.sh             # Remove A4 only; keeps Lab03 RDS data
└── tests/                     # A2/A3 tests and new A4 boundary tests
```
