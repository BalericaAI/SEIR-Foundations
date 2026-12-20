# Gate D4 architecture and claims boundary

```mermaid
flowchart LR
  B3[B3 JWT / OPA / MCP] --> D2[D2 IAM collector + signed envelopes]
  C4[C4 CrewAI + LangGraph] --> D2
  D2 --> D1[D1 correlation + SHA256 chain]
  D1 --> D3[D3 adversarial evidence]
  D3 --> D4[D4 Pydantic assessment]
  MATRIX[Versioned reference matrix] --> D4
  HUMAN[Independent instructor review] --> D4
```

**Current working path:** D1, D2 and D3 offline synthetic code + D4 assessment generator. **Not implemented or deployed through this gate:** real B3/C4 source signing instrumentation, real IdP/OPA/MCP to incident connection, production immutable evidence archive, authenticated reviewer approvals, live checkpoint restart. Evidence categories are deliberately not promoted to compliance PASS. For full trust, bind source keys to deployed workloads, restrict key export, rotate and revoke, store log evidence in a controlled archive, anchor manifests independently, and have reviewers authenticate through an approved IAM/OIDC flow.
