# SEIR Foundations — Module 3 / Lab 03 / Gate 04
## Read-only Agentic AI monitoring with LangGraph + PostgreSQL

**Previous gates:** G01 local PostgreSQL ledger, G02 private RDS + ECS, G03 resilience and idempotent transfers. This package contains the previous gates as well as the Gate 04 monitoring implementation.

**Important scope:** Local monitoring is implemented; AWS deployment of a separate monitor Fargate task is an instructor extension, **not** something already live or validated. No Jira/GitHub changes were made. Synthetic data only.

### What is an agent here?
LangGraph executes a stateful, multi-stage workflow with separate roles: `EvidenceCollector` -> `AnomalyAnalyst` -> `GuardianSupervisor`. Unlike a simple dashboard query, distinct nodes collect evidence, analyze it using explicit policies, and produce recommendations for human review. This version deliberately uses deterministic rules without an LLM to establish reliable baselines and prevent fabricated conclusions. An LLM-based summary can be added in a later lesson behind a strict human-review boundary.

### Architecture

```text
Docker Compose app service (Lab 03)       PostgreSQL 16 + persistent volume
  FastAPI -> COBOL + ledger write API              ^
                                                SELECT only
                                  separate seir_monitor database role
                                                |
                         one-off CLI LangGraph monitoring container
                         EvidenceCollector -> AnomalyAnalyst -> GuardianSupervisor
                                                |
                                JSON output -> instructor / CloudWatch later
                                 No write tools and no network listener
```

### First: verify Gates 01–03

```bash
cp .env.example .env
# Set a unique POSTGRES_PASSWORD and MONITOR_PASSWORD in .env (>=16 chars for monitor).
docker compose up --build -d
bash scripts/verify.sh
# Gate 03 tests may be run separately as documented in Gate 03 material.
```

**Environment handling:** Use alphanumeric passwords in `.env` for the classroom URL-based application DSN; otherwise URL-encode special characters. Never commit `.env`. You can use `set -a; . ./.env; set +a` locally to export secrets to scripts, but shell history and environment propagation must be treated carefully.

### Step 1 — Create the separate read-only monitor login

```bash
set -a; . ./.env; set +a
export ACK_MONITOR_ROLE=yes
bash scripts/gate04_provision_local.sh
```

The provisioning script needs an admin-capable login once. It creates/updates `seir_monitor` and grants SELECT on the three synthetic ledger tables only. If your RDS application principal lacks CREATEROLE, use a separate instructor-controlled provisioning role instead; do not give CREATEROLE to the monitor.

### Step 2 — Execute the agents

```bash
bash scripts/gate04_scan_local.sh
# Change scan window as desired
WINDOW_HOURS=48 bash scripts/gate04_scan_local.sh
```

The output is a single machine-readable JSON object. Valid verdicts are `NO_FINDINGS`, `REVIEW_RECOMMENDED`, `ESCALATE_TO_HUMAN`. `actions_executed` must always be `[]`.

### Step 3 — Generate an alert using the existing synthetic transfer API

Use two known synthetic accounts (1001 and 1002), and a fresh UUID. Transfer $500 or more to trigger `HIGH_VALUE_TRANSFER`. A sample **synthetic** request is:

```bash
curl -fsS -X POST http://127.0.0.1:8080/v1/transfers \
  -H 'Content-Type: application/json' \
  -d '{"transfer_id":"bc9e2406-93de-4b9d-83e8-ea48a6d54025","from_account":1001,"to_account":1002,"amount":"500.00"}'

bash scripts/gate04_scan_local.sh
```

This example uses a fixed UUID for pedagogical clarity; a second identical request becomes an idempotent replay. For repeated exercises, generate a fresh UUID. Generate four valid transfers from the same source account within one day to trigger `HIGH_VELOCITY_SOURCE`. Always inspect real balances before transfers; seeded source account has $1,000.

### Step 4 — Verify lack of write privileges

From a classroom-only PostgreSQL shell as `seir_monitor`, attempt `BEGIN; INSERT ...; ROLLBACK;`: the attempt must be denied. **Do not intentionally mutate or corrupt the ledger to test critical alerts.** The `test_gate04_rules.py` tests supply mocked imbalance evidence for that exercise.

### Step 5 — Unit tests

```bash
# Run the new Gate 04 Python tests inside the app Docker image (all deps installed):
docker compose run --rm --no-deps api python -m unittest discover -s tests -p 'test_gate04*.py' -v
# Then run previous tests if desired:
docker compose run --rm --no-deps api python -m unittest discover -s tests -v
```

The Dockerfile in this package copies `tests/` for direct classroom test execution. You may also run the tests in a local Python virtual environment after installing both requirements files.

### Definition of done
- 3 agents execute sequentially in LangGraph
- Dedicated monitor account is SELECT-only; monitor fails closed without it
- No public HTTP monitoring route exists
- Four explicit anomaly/integrity rules are tested
- Supervisor suggests human review and never initiates money movements
- Evidence is captured and students complete `FINAL_ALL_GATES_CHECKLIST.md`

### AWS extension after Gate 02 validation
Use a dedicated, inbound-closed ECS RunTask image plus dedicated monitoring Secrets Manager secret and `seir_monitor` database login; write JSON to CloudWatch Logs. For RDS role creation use instructor admin provisioning. **Do not** start with autonomous repairs, unrestricted SQL execution, or publicly exposed monitoring APIs.

### Cleanup
For local Compose: `docker compose down` preserves data volume. To deliberately erase the synthetic database use `docker compose down -v` only when authorized. AWS cleanup remains `scripts/cleanup_aws.sh` and permanently removes the RDS lab's synthetic data; follow the prior gate's explicit confirmations.

### Instructor check — prove database least privilege

```bash
bash scripts/gate04_verify_readonly.sh
```

Expected: `role_is_readonly: true` with `SELECT=true` and `INSERT/UPDATE/DELETE=false` for each table. This is a privilege inspection, not an actual attempted mutation. If it fails, stop the lab and fix PostgreSQL grants before proceeding.
