# SEIR Foundations — Module 3, Project 04, Gate C2
## CrewAI specialists + Pydantic incident contracts

**Jira:** M3-5 (Gate C Epic) / C2 story. **Scope:** code and local tests only; no cloud deployment, no banking write tools, no durable state machine yet.

## Learning outcomes

1. Validate synthetic `IncidentEvent`, `Evidence`, `Finding`, and `SpecialistReport` contracts with Pydantic v2.
2. Coordinate the same four specialist roles in a deterministic offline mode and an opt-in CrewAI mode.
3. Reject unsupported evidence references, mismatched correlation/incident IDs, fake success claims, and actions executed by analysis agents.
4. Explain why **LangGraph—not CrewAI—will control checkpoints and incident transitions in Gate C3**.
5. Explain that NIST CSF mapping is an educational cross-reference, not a compliance conclusion.

## Execution architecture

```text
Synthetic fixture / future authorized MCP evidence
                 |
       IncidentEvent (Pydantic)
                 |
  run_specialists(event, mode=...)
        /                     \
 deterministic                CrewAI (optional, LLM costs)
 four analytical roles        4 specialist Agents, 4 sequential Tasks
        \                     /
     SpecialistReport (Pydantic)
                 |
  cross-check evidence IDs, incident/correlation IDs
                 |
       return to future LangGraph C3 node

No DB write API | No transaction tool | No workflow checkpoint mutations
```

## Quick start (offline, no model API or AWS needed)

```bash
cd project04_gate_c2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python demo.py --mode deterministic
```

The fixture deliberately represents an unverified synthetic `mcp_tool_denied` event with severity HIGH. Expected: `engine=deterministic`, four specialist categories, human-review required, zero actions executed, all finding evidence IDs refer to the input event. No network calls occur.

## Optional CrewAI execution

```bash
python -m pip install -r requirements-live.txt
# Configure a CrewAI-compatible model and credentials according to your provider.
export C2_ALLOW_LIVE_CREW=I_ACCEPT_MODEL_COSTS
python demo.py --mode crewai
```

**Important:** This path actually invokes CrewAI and can incur model charges. The local environment did not have CrewAI installed; this adapter has *not* been integration-tested with a live model. Treat output as untrusted until `SpecialistReport` and evidence-reference verification passes. Agent constructors receive no MCP, shell, database, or cloud tools. The CrewAI run is advisory only. Agent max iteration and rate-limit controls are examples, **not** a hard total-cost or wall-clock timeout; C3/C4 must supply external cancellation and invocation budgets.

## Data security and trust assumptions

- The fixture contains **synthetic data only** and has `verified=false`.
- Input does not authenticate its origin. B3 OAuth + OPA, gateway trust and verified provenance remain required before trusting live events. A `verified=true` supplied by an untrusted client is not proof of authenticity.
- `event_type`, `severity` and `summary` are observations provided by the upstream event source; deterministic rules are not independently checking CloudTrail or banking activity.
- Models reject extra fields, naive datetimes, malformed identifiers, unknown evidence references and invented execution actions.
- The advisor returns recommendations, never approvals or changes to RDS balances.
- Compliance control references are classroom examples requiring reviewer confirmation.
- **LangGraph persistence is not present in C2**; C3 will implement durable lifecycle state and checkpoint storage with separate credentials from the ledger.

## Student definition of done

- [ ] Tests complete with zero failures.
- [ ] Four specialist categories appear in report.
- [ ] Attack input that adds `is_admin=true` is rejected by Pydantic.
- [ ] Forged evidence ID in report is rejected.
- [ ] `actions_executed` cannot contain money-transfer or other actions.
- [ ] Explain verified vs unverified source provenance.
- [ ] Deliver JSON output and an explanation of who owns durable state.

## Next gates

C3: LangGraph incident graph, checkpoint persistence and human review. C4: private ECS deployment, authorized MCP evidence collection, OPA, CloudWatch evidence and AWS validation. Do not interpret offline C2 test success as proof of any deployed boundary.

## References

- CrewAI task outputs and process flow: https://github.com/crewAIInc/crewAI/blob/main/docs/edge/en/concepts/tasks.mdx
- Pydantic strict contracts: https://docs.pydantic.dev/latest/concepts/strict_mode/
- C1 architecture baseline: previous `project04_gate_c1/architecture.md`.
