# Gate D1 — Evidence pipeline architecture

```mermaid
flowchart LR
    JWT[JWT decision] --> Intake[Pydantic strict intake]
    OPA[OPA decision] --> Intake
    MCP[MCP tool result] --> Intake
    Crew[CrewAI specialist report] --> Intake
    LG[LangGraph transition] --> Intake
    AWS[AWS platform event] --> Intake
    Intake --> Correlation[Single incident + correlation ID]
    Correlation --> Redaction[Sanitized canonical JSON]
    Redaction --> Chain[SHA-256 hash chain]
    Chain --> Manifest[Manifest + verification]
```

**Contract authority:** None of these simulated events can authenticate itself. In D2, admission must use trustworthy source-specific transports and identities before setting `source_verified=true`; untrusted user-provided values cannot set it. D1 deliberately permits `true` in schema for future adapter use but does not include an adapter capable of attesting it. The student's D1 fixture therefore sets all to false.

**Financial safety:** All event collection is read-only. Neither evidence generation nor the eventual investigation workflow may execute transfers, mutate banking records, or access database write credentials.

**Hash domain:** `sha256(canonical({sequence,event,previous_sha256}))`. Deterministic canonicalization uses sorted JSON object keys, UTF-8 ASCII escapes, and no insignificant spaces. Hash chains detect accidental or unsanctioned modifications to a *fixed* stored manifest when an independently anchored digest is known. A full replacement of the bundle, including the final digest, is not prevented by local hashing alone. Production retention must anchor a trusted digest in tamper-resistant storage, with access controls, retention locks, and independent attestations.

**Operational boundary:** D1 is offline deterministic evidence analysis. D2 will map actual JWT/OPA decision logs, MCP calls, CrewAI reports, LangGraph transitions and AWS control-plane events into this schema. Some sources will lack a shared `correlation_id` natively; don't fabricate one. Associate via a separately documented and explicitly unverified join process rather than quietly adding a false correlation ID.
