# Instructor notes — Module 3 Lab 03 Gate 03

This gate intentionally changes the synthetic ledger. Provide a disposable, freshly seeded isolated sandbox per student. The stress test rejects non-seed total balances and compares final values, but it cannot protect against concurrent work by other people using the same database. Never run it on a shared class database or any production service.

## What to teach

- Psycopg transactions commit both account updates and both ledger entries together; unsuccessful HTTPExceptions inside the transaction are rolled back.
- Transfer UUID unique constraints make idempotent retries safe even when the first response is lost. Same UUID with a different request is a conflict.
- Account rows are locked with `SELECT FOR UPDATE`, in consistent account-ID order, to reduce deadlocks. This is not a substitute for load testing or database constraints.
- The source implementation is intentionally a simplified educational ledger, **not a production double-entry accounting system**.
- `GET /health` tests FastAPI, `GET /ready` tests COBOL, and `GET /db/ready` tests PostgreSQL; Gate 02 ALB health checks only `/ready`, so DB downtime may still have healthy ALB targets.

## Run order
1. Validate and start Gate 02 local Compose, clean seed (1001=$1000, 1002=$500).
2. Run `python3 -m unittest discover -s tests -v`.
3. Run `python3 scripts/gate03_stress.py --ack-synthetic` on the isolated lab.
4. Run `bash scripts/gate03_audit_local.sh` and check that **zero rows** are returned by the unbalanced query. Total must equal 150000 cents.
5. Run `ACK_LOCAL_OUTAGE=yes bash scripts/gate03_outage_local.sh` and capture HTTP/DB recovery statuses.
6. Optionally, with AWS Gate 02 deployed and teacher permission, run the stress test against ALB **only in an isolated student deployment**. For RDS audit, use the migration container runbook / an approved private SQL client; do not expose RDS on the internet.
7. Optional RDS reboot requires confirmation of AWS account and database identifier; observe status and restore on its own. No RDS deletion, stopping or Multi-AZ failover is included.

## Grading (100 points)
- Baseline and isolation: 15
- Concurrency and idempotency: 25
- Rejection and atomic rollback: 20
- Database outage and recovery: 20
- Ledger audit evidence and incident report: 20

## Known limitations and extension ideas
The seed-once schema prevents app restarts from resetting balances. The balance invariant detects missing money, but production financial accounting also needs append-only journal enforcement, unique posting semantics, business authorization, reconciliation procedures, proper transaction lifecycle states, and more granular permissions. Gate 04 can introduce read-only security/telemetry agents with explicit policy gates.
