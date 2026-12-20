# Gate C4 directory map

- `infra/c4.yaml`: new private workflow RDS, secrets, runtime/provision task definitions and IAM/SG resources.
- `workflows/graph.py`: inherited C3 LangGraph state graph, sole lifecycle owner.
- `workflows/pg_cli.py`: PostgreSQL checkpoint CLI (start, inspect, resume, migrate).
- `workflows/bootstrap.py`: instructor-only one-off checkpoint-role creation.
- `crews/`: inherited bounded C2 specialists; deterministic by default, live CrewAI opt-in.
- `common/schemas/contracts.py`: strict Pydantic event/evidence/report contracts.
- `fixtures/incident.json`: synthetic security denial event.
- `tests/`: contract and safety checks; live tests are explicitly separate.
- `scripts/build_push.sh`: build x86_64 Docker image, push to ECR with immutable tag.
- `scripts/deploy.sh`: guarded CloudFormation deployment, refuses to replace existing state.
- `scripts/run_task.sh`: RunTask one-off commands, waits for completion; CloudWatch holds command evidence.
- `Dockerfile`, `requirements.txt`, `requirements-live.txt`: runtime packaging.
- `README.md`, `INSTRUCTOR.md`: classroom and instructor runbooks.
