# SEIR Foundations — Module 3 Project 04 — Gate C3
## LangGraph durable incident lifecycle and human review

**Decision ownership:** LangGraph is the **only** incident lifecycle engine; CrewAI runs as a bounded specialist-analysis node using the C2 `run_specialists()` contract. Pydantic v2 validates all event/report/approval data. This gate performs **no remediation and no financial writes**.

### Local architecture

```text
Incident JSON -> LangGraph validate -> C2 specialists -> policy route
                            |                      |
                       SQLite checkpoint       low: COMPLETE
                                                   high: REVIEW
                                                       |
                                             interrupt and persist
                                                       |
                                         human Command(resume=...)
                                                       |
                                          COMPLETED or REJECTED
```

SQLite is for **single-instructor local testing only**; do not share its file on NFS or assume distributed writer safety. Gate C4 substitutes a separately credentialed PostgreSQL checkpointer/database; the banking ledger remains separate and authoritative.

### Requirements
Python 3.11+, `pip install -r requirements.txt`; the optional actual CrewAI model path requires `pip install -r requirements-live.txt` and model credentials. Network access for pip installation is needed if dependencies are not already available.

```bash
cd project04_gate_c3
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q

# Initiate HIGH incident; persists and pauses for review
python -m workflows.cli start --event fixtures/incident.json
# Retrieve incident state from a fresh Python process
python -m workflows.cli inspect --incident-id eb5e6a8c-e025-4515-90be-24130246a9e7
# Reject closure with validated human decision; no financial action
python -m workflows.cli resume --incident-id eb5e6a8c-e025-4515-90be-24130246a9e7 \
  --reject --reviewer instructor --rationale 'Additional evidence is needed'
# Inspect durable result
python -m workflows.cli inspect --incident-id eb5e6a8c-e025-4515-90be-24130246a9e7
```

For the opposite approval outcome, use a different incident UUID in an independently copied fixture, with updated evidence IDs if necessary. **Never delete a real checkpoint simply to force a rerun.**

### Acceptance tests
1. Valid C2 incident event starts exactly once per incident UUID and is checked against thread binding.
2. LangGraph checkpoints after the analyst report; a fresh process can read it.
3. HIGH/CRITICAL incidents pause at `human_review`; invalid decision data is rejected.
4. Resume from the same thread makes case `COMPLETED` or `REJECTED`; duplicate starts and terminal resumes are blocked.
5. No agent tools have ledger writes or remediation; `actions_executed` remains empty.
6. `run_specialists()` invoked at bounded node only; its output is matched to original incident/evidence IDs.
7. Operator identity is a **classroom string only**, not authenticated; Gate C4 must bind real OIDC identity and policy-authorized human approval before production.

### Safety / limitations
- Local SQLite is persistent but not HA. C4 uses PostgreSQL checkpointer with minimal privileges, SSL and backup/retention.
- LangGraph interrupt re-executes its node on resume. No side effects are performed before interruption.
- A checkpoint is not an append-only audit log; add immutable external audit/evidence in C4.
- Some LangGraph versions alter serialization or interrupt return shapes; pin and integration test in your deployment build.
- If an analysis node fails, the checkpoint retains prior state; retry/operational recovery requires explicit operator intervention and should not be confused with success.
- Gate C3 contains *only* closure approval, never execution approval. Gate C4 separately designs remediation authority.

**Jira:** M3-5 (Gate C Epic), C3 story to be assigned. **Repo target:** `module3/project04_secure_mcp/gate_c3/`. No GitHub or AWS writes have been performed by this package.
