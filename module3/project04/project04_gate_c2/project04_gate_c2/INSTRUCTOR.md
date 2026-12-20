# Instructor guidance — Gate C2

## Primary assessment

The student must show the separation of responsibilities: CrewAI coordinates specialist analysis; LangGraph (C3) alone owns durable workflow state. Four findings categories should exist for the deterministic fixture. Outputs must not claim an executed remediation or an audited compliance certification.

## Suggested 20-minute demonstration

1. Run `python -m pytest -q`.
2. Run `python demo.py --mode deterministic` and interpret the HIGH incident.
3. Change the fixture event severity to LOW and explain why unverified evidence creates a MEDIUM provenance finding.
4. Inject an unrecognized event field, and demonstrate schema rejection.
5. Forge an evidence ID or incident ID in a report, and show failure to validate.
6. Explain why real MCP evidence must pass independent B3 authentication and OPA and why the `verified` flag is untrusted unless set by a trusted collector.
7. Explain how C3 will persist this report and assign a human reviewer without CrewAI changing workflow state.

## Rubric (20 points)

- Pydantic strict validation and evidence reference integrity: 5
- Four specialist responsibilities and interpretable findings: 5
- No direct SQL, transaction tool, state transition or autonomous repair: 4
- Incident/correlation traceability and provenance limitations: 4
- Honest distinction between offline testing and live CrewAI verification: 2

## Integration cautions

- CrewAI SDK and model-backed live execution have **not** been run in this artifact environment.
- `max_iter=2` and `max_rpm=4` do not guarantee deterministic execution or a maximum dollar amount; a deployment wrapper needs a hard wall-clock and cost budget.
- `output_pydantic` provides an output contract; cross-check identities/evidence references because a valid schema can still contain fabricated details.
- Future incident event schema extensions require explicit versioning.
- C3 must use transactional/idempotent execution guards around any side-effect; CrewAI must never acquire checkpoint write credentials.
