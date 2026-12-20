# Gate C3 — Instructor guide

## Learning outcome
Demonstrate persistence versus in-memory state, identify the checkpoint `thread_id`, resume the same incident after a process restart, and prove the analyst cannot silently close a high-severity incident.

## Instructor demo
1. Run `pytest -q`, inspect skips. If LangGraph tests are skipped, install packages and re-run before accepting.
2. `python -m workflows.cli start ...`: should print `AWAITING_REVIEW`, pending `human_review`.
3. Exit process. Open fresh process with inspect. Verify report is identical.
4. Resume with `--reject`. Verify REJECTED and `actions_executed=[]`.
5. Attempt start and resume again. Both should refuse repeated operations.
6. Verify the data store is `.local/c3_checkpoints.sqlite` (no shared/production data).

## Assessment rubric
- Contracts and reference integrity (20%)
- Correct LangGraph state routing and persistence (25%)
- Human interrupt / approved-vs-rejected transitions (25%)
- Duplicate and terminal guardrails (15%)
- Security boundaries / documentation of non-production limitations (15%)

## Remaining for C4
Deployment on ECS, shared PostgreSQL checkpointer in separate DB, authenticated reviewers, policy checks, traceable audit writes, concurrency and high availability, AWS service integration, and full live CrewAI/MCP/OPA tests. Keep all financial writes prohibited.
