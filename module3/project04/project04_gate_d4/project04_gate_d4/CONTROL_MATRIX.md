# Gate D4 — security objectives and evidence crosswalk

The identifiers below are **illustrative teaching mappings**. Use the authoritative framework texts to confirm precise subcategory and revision applicability in a real engagement. Each row's `LIVE_EVIDENCE_MISSING` remains unresolved until observed tests have been independently reviewed. No row automatically attests compliance.

| Objective | NIST CSF 2.0 | NIST SP 800-53 Rev. 5 | CIS v8.1 | OWASP LLM 2025 | Must demonstrate live |
|---|---|---|---|---|---|
| D4-01 Identity | PR.AA | IA-2, AC-3 | 5, 6 | LLM06 | Valid issuer JWT and negative audience/scope tests |
| D4-02 Account scope | PR.AA | AC-3, AC-6 | 6 | LLM06 | Account 1001 allow, 9999 deny; matched OPA+MCP logs |
| D4-03 Agent least privilege | PR.PS | AC-6, CM-7 | 4, 6 | LLM06 | Tool inventory, no transfer tool, bypass denial |
| D4-04 Audit integrity | DE.CM | AU-2, AU-9, AU-12 | 8 | LLM02 | Independently enrolled signers and CloudWatch receipts |
| D4-05 Detect and analyze | DE.AE | IR-4, SI-4 | 8, 17 | LLM06 | Validated specialist report linked to genuine incident |
| D4-06 Durable response | RS.MA | IR-4, CP-10 | 17 | LLM06 | Three ECS tasks / one checkpoint / authenticated reviewer |
| D4-07 Segmentation and TLS | PR.IR | SC-8, SC-13 | 12, 13 | LLM06 | Hostname-verified TLS, legacy path removed, security groups |
| D4-08 Ledger integrity | PR.DS | AC-6, SI-7 | 3, 6 | LLM06 | No mutation and scoped PostgreSQL grants |

**Important:** OWASP `LLM06:2025` refers to Excessive Agency in the 2025 edition. It is not a timeless identifier; version changes can renumber categories. The mapping uses topical connections rather than asserting normative control equivalence. Data shown is synthetic.
