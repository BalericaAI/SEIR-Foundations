# SEIR Foundations — Module 3 Lab 03, Gate 03
## Concurrent transactions, failure injection and durable recovery

**Prerequisites:** Complete Lab 03 Gates 01–02. Use this folder as the **complete Gate 02 application plus Gate 03 additions**. All financial data here is synthetic. This lab intentionally mutates account balances; **use a dedicated disposable student sandbox only**. Do not run these tests against real customers, shared student databases, or production systems.

### Learning objectives

1. Explain the distinction between FastAPI liveness, COBOL readiness and PostgreSQL readiness.
2. Test simultaneous transfers in opposite directions using PostgreSQL `FOR NO KEY UPDATE` row locks (see the Gate 01 README for why plain `FOR UPDATE` deadlocks against the foreign-key `KEY SHARE` locks taken by the transfers insert).
3. Prove that 12 requests with one UUID create only one transfer; conflicting retries return 409.
4. Prove that insufficient-funds rejection rolls back the transfer insert.
5. Demonstrate persistent account state through a local database interruption and restoration.
6. Audit posted transfers for two offsetting ledger entries and zero net change per transfer.
7. Optionally observe a single-AZ RDS reboot in the isolated AWS Gate 02 stack (instructor-approved).

### Lab file map

Existing Gate 02 application: `app/`, `cobol/`, `db/`, `Dockerfile`, `infra/gate02.yaml`, `scripts/deploy.sh`, `scripts/migrate.sh`, `scripts/verify_aws.sh`, `scripts/cleanup_aws.sh`.

Gate 03 extensions: `scripts/gate03_stress.py`, `scripts/gate03_audit.sql`, `scripts/gate03_audit_local.sh`, `scripts/gate03_outage_local.sh`, `scripts/gate03_rds_reboot.sh`, `tests/test_gate03_contract.py`, `INCIDENT_REPORT_TEMPLATE.md`.

### Gate 03-A — Preflight (local only, no AWS costs)

Docker must be installed. From this Gate 03 folder:

```bash
cp .env.example .env
# Edit POSTGRES_PASSWORD in .env for this local sandbox.
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
docker compose up --build -d
docker compose ps
bash scripts/verify.sh
```

**IMPORTANT:** `scripts/verify.sh` writes a synthetic transfer. To run stress.py with a clean dataset, recreate the local lab database volume intentionally *before* the stress test (see next paragraph), or skip `verify.sh` on this fresh run and simply query `/db/ready`. The stress test checks the total seed balance of 150000 cents (not exact per-account seed balances), so prior synthetic transfers within those two accounts do not affect correctness, provided both accounts still have at least $25 and no other student is using the database.

If you need a pristine local synthetic dataset, get instructor approval, then run `docker compose down -v` (this permanently deletes the local test ledger volume), followed by `docker compose up --build -d`.

### Gate 03-B — Concurrency and idempotency

```bash
python3 scripts/gate03_stress.py --base http://127.0.0.1:8080 --workers 8 --ack-synthetic
bash scripts/gate03_audit_local.sh
```

Expected: 20 unique opposing transfers succeed, 12 same-key requests yield exactly one new posting and eleven replays, conflicting reuse returns 409, rejected insufficient-funds operation rolls back, sum of all account balances remains 150000 cents. Zero rows should be returned by the unbalanced-ledger query, and missing-ledger count should be zero. Because all endpoints are asynchronous from the caller perspective, the script verifies outcomes **after all futures finish**.

The script is not a benchmark and does not measure production throughput. Student should save its output as evidence.

### Gate 03-C — Local DB outage and automatic restart

```bash
ACK_LOCAL_OUTAGE=yes bash scripts/gate03_outage_local.sh
```

Stops only the Compose `db` service, observes `GET /db/ready` returning 503, verifies `GET /health` independently, then restarts PostgreSQL with its existing named volume. An EXIT trap attempts to restart the DB if the script fails. If the script is terminated abnormally, run `docker compose start db` and verify `/db/ready` yourself.

**Important Gate 02 architectural caveat:** The ALB's health check is `/ready` (COBOL only); it does **not** use `/db/ready`. ECS tasks can remain ALB-healthy while DB operations return HTTP 503. Do not tell students that ALB will automatically remove them because of DB failure. A unified readiness endpoint is a future design exercise with a resilience tradeoff.

### Gate 03-D — Optional AWS RDS reboot (instructor sandbox only)

You must have an isolated, running Gate 02 stack (`seir-m3-lab03-gate02`) with a verified migration. This is **not** a forced failover: Gate 02 RDS is Single-AZ. A reboot may interrupt service and take an unpredictable time to recover. Never perform in shared/production accounts.

```bash
export AWS_REGION=us-east-1
export STACK_NAME=seir-m3-lab03-gate02
export CONFIRM_ACCOUNT_ID="YOUR_12_DIGIT_AWS_ACCOUNT_ID"
# Get exact DB identifier from Gate 02 CloudFormation output:
aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$AWS_REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='DatabaseId'].OutputValue | [0]" --output text
export CONFIRM_DB_IDENTIFIER="EXACT_OUTPUT_FROM_ABOVE"
ACK_RDS_REBOOT=yes bash scripts/gate03_rds_reboot.sh
```

Observe with:

```bash
aws rds describe-db-instances --db-instance-identifier "$CONFIRM_DB_IDENTIFIER" \
  --region "$AWS_REGION" --query 'DBInstances[0].DBInstanceStatus' --output text
```

Do not use `--force-failover`: the Gate 02 DB is Single-AZ. Do not stop RDS for this exercise; stopping has different behavior and the service can restart automatically after seven days. ECS / ALB / NAT / RDS charges continue until the stack is deliberately cleaned up.

### Gate 03-E — Incident report and final checks

Fill in `INCIDENT_REPORT_TEMPLATE.md` with original balances, concurrency results, HTTP codes during interruption, DB status transitions, exact final balances, zero-result ledger audit query, and explanation of **why committed state survives task or database restarts**.

Cleanup: `docker compose down` stops local containers but retains the Postgres volume. `docker compose down -v` **permanently deletes** local synthetic balances. For AWS, use the Gate 02 `scripts/cleanup_aws.sh` **only with instructor approval**, as it irreversibly deletes RDS and the entire synthetic ledger.

### Troubleshooting

| Symptom | Likely cause / action |
|---|---|
| `/db/ready` HTTP 503 | DB down, credential mismatch, SG/NAT problems, task connection failure |
| `/ready` 200 while DB down | Expected; endpoint checks COBOL only |
| Python exception during stress | Other student traffic, timeouts, non-seeded DB, concurrency or network issue |
| Concurrent transfer 503 | Check RDS capacity, psycopg connection errors, logs; retry only with same UUID |
| RDS reboot takes a long time | Check RDS events; do not delete/replace during recovery |
| Unbalanced ledger rows | Stop immediately, preserve evidence, investigate; do not reset before collecting logs |
