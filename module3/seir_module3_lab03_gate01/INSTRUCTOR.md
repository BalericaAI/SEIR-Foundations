# Instructor notes — Lab 03 Gate 01

## Teaching focus
- Difference between stateless HTTP compute and persistent state.
- COBOL retains financial calculation ownership; PostgreSQL transaction code handles synthetic ledger posting.
- Atomicity, constraints, row-level locks, unique idempotency keys, conservation, rollback and reproducibility.

## Suggested sequence (90–120 minutes)
1. Review Lab 02 six API endpoints (10 min).
2. Explain schema, Docker volume, and application/database boundary (20 min).
3. Launch the two services, inspect database (20 min).
4. Execute transfer and replay with same UUID (20 min).
5. Deliberate negative cases and simulated DB outage (20 min).
6. Persistence exercise, data inspection and cleanup (10 min).

## Grading (100 pts)
- Local deployment and prior COBOL compatibility: 20
- DB schema and data types explanation: 15
- Transfer and balanced entries: 20
- Idempotency and failure handling: 20
- Persistence and outage response: 15
- Cleanup and report: 10

## Clarifications
- Schema initialization is *bootstrap*, not a production migration framework.
- This local demonstration does not encrypt HTTP transport, authorize account access or provide actual banking functionality.
- This lab's transaction API is separate from the existing non-posting COBOL transfer validation endpoint.
- In a real payment system, request authentication, ownership checks, authorization, limits, fraud analysis, retries, audit and stronger operational controls are mandatory.
- No Jira updates or GitHub uploads were performed as part of authoring this package.
