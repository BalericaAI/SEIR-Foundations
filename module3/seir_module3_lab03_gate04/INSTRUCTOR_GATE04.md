# Gate 04 — Instructor guide

**Learning outcome:** Students use LangGraph to orchestrate *read-only* monitoring of the synthetic PostgreSQL ledger without introducing an autonomous write path.

**Agent responsibilities:** `EvidenceCollector` queries only permitted tables using a separate SELECT-only login and `SET TRANSACTION READ ONLY`; `AnomalyAnalyst` applies deterministic, reproducible rules; `GuardianSupervisor` issues structured human-review recommendations. This workflow does not call an LLM; a later extension can add a text summarizer that consumes already redacted findings, never database credentials or unrestricted SQL tools.

## Safety/assessment
- Synthetic data only; the Lab 03 API remains unauthenticated and MUST NOT be opened broadly or populated with actual customer records.
- For local Compose provisioning, the default PostgreSQL app login has superuser rights from image bootstrap. The monitor itself NEVER uses those credentials. For RDS, use a scoped instructor admin for provisioning; do not install an unrestricted agent role.
- The monitor is a one-off command, not a public FastAPI route.
- Severity means *triage priority*, not proof of fraud.
- `HIGH_VALUE_TRANSFER` uses a $500 threshold; `HIGH_VELOCITY_SOURCE` is four source transfers within the selected 24h interval.
- Ledger invariants scan the entire lab ledger; event thresholds use only the selected time window.
- Sample evidence should include a high-value transfer, burst of four transactions, and an invariant-safe ledger. For corrupt-ledger examples, use mocked test evidence, NOT database tampering.
- Students describe false positives, immutable audit evidence, separated duties, potential data leakage, and how to prevent blind AI remediation.

## Suggested marking rubric (100)
- 20: least privilege and read-only proof
- 20: graph node explanations, reproducible alerts
- 20: monitoring anomaly evidence and false-positive discussion
- 20: integrity finding escalation and prohibition on writes
- 10: tests and logs
- 10: documentation and cleanup

## AWS extension
After Gate 02 RDS has been validated, instructor may provision the SELECT-only role against RDS using a privileged one-off admin task, store *monitor-only* credentials in Secrets Manager, and execute a separate Fargate RunTask with no inbound traffic and CloudWatch Logs. Give its task role only read access to that exact monitoring secret. This package does **not** deploy that extension automatically; students should never reuse the application task's database secret for monitoring.
