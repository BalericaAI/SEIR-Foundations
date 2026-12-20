# Five-minute interview demonstration (no unsupported claims)

**0:00–0:45 — Problem:** COBOL synthetic ledger; agents must investigate without gaining transaction authority.

**0:45–1:30 — Architecture:** ECS private B3 JWT+OPA proxy; MCP authorized read; Pydantic contracts; LangGraph incident state; CrewAI specialist functions; independent workflow PostgreSQL vs bank ledger.

**1:30–2:30 — Lab demonstration:** Run the D3 synthetic unauthorized-account fixture; show modelled deny 403; clarify this is an offline simulation if real services are not connected.

**2:30–3:20 — Verification:** Show seven correlated signed fixture records, source-bound public-key trust registry, SHA-256 chain, and a deliberate tamper test. State that ephemeral keys do not attest real AWS sources.

**3:20–4:15 — Durability:** Diagram three-task start/inspect/resume checkpoint test. Show live task/checkpoint IDs only once observed; otherwise identify it as a test requirement.

**4:15–5:00 — Assessment:** Show eight objective-to-evidence mappings and a status report with `SYNTHETIC_ONLY_NOT_LIVE_VERIFIED`. Discuss least privilege, audit provenance limits, and specific next validations.

Likely interviewer question: **What happens if OPA is down?** Policy must fail closed, and the operational test must prove it.

Likely interviewer question: **Does Ed25519 prove AWS authenticity?** No; it proves control of a trusted source-bound private key. Provenance requires secure enrollment and source key protection, separate audit trail and independent digest anchoring.
