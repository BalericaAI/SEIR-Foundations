# SEIR Foundations — Module 3 — Lab 03 — Gate 01
## Persistent synthetic financial data: GnuCOBOL + FastAPI + local PostgreSQL

**Instructor status:** lab package prepared for local validation; **not deployed or Docker-tested here**. This is a deliberately local-only training lab. No AWS charges are incurred.

**Prior lab:** [Module 3 / Lab 02](https://github.com/BalericaAI/SEIR-Foundations/tree/main/module3/lesson2_cobol). Keep that lesson untouched. Suggested future repository folder: `module3/lesson3_postgresql/gate01/`.

### Objective
In Lab 02, the COBOL/FastAPI ECS service computed results without storing accounts. In Lab 03, introduce a *persistent* PostgreSQL system of record and demonstrate data integrity across container restarts. The prior COBOL interest and loan calculation endpoints remain intact. The new database-backed transfer API is distinct from Lab 02's **non-posting** `/v1/transfer/validate` endpoint.

### Important boundaries
- All data is synthetic. **Do not enter real banking information, PII, or credentials.**
- This is **not** production banking software. No authentication, authorization, anti-fraud, regulatory ledger, or external payments. API is bound to loopback and is for trusted local development only.
- GnuCOBOL continues to perform the previous financial calculations; PostgreSQL is authoritative for account balances and posting the synthetic transfer. Do not claim COBOL currently posts the ledger entries.
- The PostgreSQL server is **not published** on a host port. Only FastAPI is on `127.0.0.1:8080`.
- `docker compose down -v` destroys your local database volume; the ordinary `down` command does not.

### Architecture

```text
                         localhost only
Client / curl /docs  ---> FastAPI container :8080
                              |        |
                      subprocess      psycopg3
                              |        |
                         GnuCOBOL   PostgreSQL 16
                        calculations  local Docker volume
                                      | accounts
                                      | transfers
                                      | ledger_entries
```

### Files

| File | Purpose |
|---|---|
| `app/main.py` | Original Lab 02 six endpoints and COBOL invocation |
| `app/ledger.py` | Database-backed account read, posting and readiness |
| `cobol/finance.cbl` | Prior GnuCOBOL financial logic |
| `db/001_schema.sql` | PostgreSQL DDL, constraints, synthetic seed accounts |
| `compose.yaml` | Private DB network and loopback API |
| `Dockerfile` | Multi-stage COBOL compile and Python app |
| `scripts/verify.sh` | API-level smoke/invariant check, mutates synthetic balances by $1.25 each run |
| `tests/` | Python unit tests and prior API contract tests |

## Gate 01 runbook

### Checkpoint 0 — prerequisites
Docker Engine/Desktop with Docker Compose v2, Bash, curl, Python 3, and sufficient free disk space. Apple Silicon users can optionally set `DOCKER_DEFAULT_PLATFORM=linux/amd64` if their Docker setup requires x86 emulation; local arm64 builds should normally be possible if the GnuCOBOL runtime package is supported.

Verify the environment:

```bash
docker version
docker compose version
```

### Step 1 — local-only password setup

```bash
cp .env.example .env
# Edit .env and replace CHANGE_THIS... with a strong random password.
# Do NOT commit .env. Avoid characters requiring URL escaping in this introductory lab.
```

The DB password is stored in the local `.env`, injected into the API via `DATABASE_URL`. **Gate 02 will replace this practice with Secrets Manager**. Do not reuse this local credential outside the lab.

### Step 2 — build and start

```bash
docker compose up --build -d
docker compose ps
docker compose logs --tail=80 db
docker compose logs --tail=80 api
```

Expected: `db` healthy; `api` running. On first volume initialization `001_schema.sql` creates tables and inserts two synthetic accounts. PostgreSQL `docker-entrypoint-initdb.d` scripts run **only when the data directory is initially empty**. Editing SQL after first boot does not rerun it. Production migrations require a migrations tool and an explicit deployment process.

### Step 3 — inspect the API

```bash
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/ready
curl -fsS http://127.0.0.1:8080/db/ready
curl -fsS http://127.0.0.1:8080/v1/accounts/1001
curl -fsS http://127.0.0.1:8080/v1/accounts/1002
```

Expected original balances: account 1001 `1000.00`, account 1002 `500.00`. Visit `http://127.0.0.1:8080/docs` for OpenAPI docs.

### Step 4 — execute a synthetic transfer

Use a new UUID for **each new transfer**. Reusing the same UUID with the **same** request is a safe replay, not another posting.

```bash
TRANSFER_ID="$(python3 -c 'import uuid; print(uuid.uuid4())')"
curl -fsS http://127.0.0.1:8080/v1/transfers \
  -H 'Content-Type: application/json' \
  -d "{\"transfer_id\":\"$TRANSFER_ID\",\"from_account\":1001,\"to_account\":1002,\"amount\":\"25.00\"}"
# Repeat the identical curl; this time expect replayed:true.
```

After one successful transfer, 1001 has `975.00` and 1002 `525.00`. The combined total must remain `1500.00`.

### Step 5 — automated verification

```bash
bash scripts/verify.sh
# Every run creates one additional synthetic transfer of $1.25.
```

This checks COBOL `/ready` and interest computation, database readiness, a new transfer, idempotent replay, and balance conservation. It does **not** prove all concurrent/transaction failure cases.

### Step 6 — inspect the database

```bash
docker compose exec -T db psql -U seir_app -d seir_lab03 -c \
  'SELECT account_id, balance_cents FROM accounts ORDER BY account_id;'
docker compose exec -T db psql -U seir_app -d seir_lab03 -c \
  'SELECT transfer_id, count(*) AS rows, sum(delta_cents) AS net FROM ledger_entries GROUP BY transfer_id ORDER BY transfer_id;'
```

Each completed transfer must have **two** entries and a `net` of **zero**. This application does not grant direct external database access.

### Step 7 — persistence across app restart

```bash
docker compose restart api
curl -fsS http://127.0.0.1:8080/v1/accounts/1001
# The posted balance must be unchanged.
```

### Step 8 — negative exercises

- Post a transfer exceeding the source balance; expect HTTP **409** with no balance change.
- Reuse an existing transfer UUID with a *different amount*; expect HTTP **409** and no second posting.
- Use `1.001`, negative amount, scientific notation or a zero amount; expect HTTP **422**.
- Request a nonexistent account; expect HTTP **404**.
- Stop the **database** only (`docker compose stop db`): `/health` and `/ready` remain separate from database readiness, while `/db/ready` returns 503. Then `docker compose start db` and verify recovery.

### Step 9 — cleanup

```bash
# Stop containers, keep the PostgreSQL volume and data:
docker compose down

# ONLY when finished with the lab: permanently remove the synthetic data:
docker compose down -v
```

## Why the transaction algorithm matters

1. Insert one `transfers` row using a unique `transfer_id` idempotency key.
2. On replay, verify that the payload matches the original; return the recorded outcome without altering balances.
3. Lock both account rows in ascending ID order using `SELECT ... FOR NO KEY UPDATE`. (`FOR UPDATE` would deadlock here: the `transfers` insert in step 1 already holds foreign-key `KEY SHARE` locks on both account rows, and two concurrent transfers upgrading those shared locks to `FOR UPDATE` wait on each other. `NO KEY UPDATE` is compatible with `KEY SHARE` and still serializes the balance updates.)
4. Reject insufficient funds without committing a transfer record.
5. Debit and credit balances **inside one database transaction**.
6. Insert two balancing `ledger_entries`; any exception rolls everything back.

Balances are integer cents, avoiding float rounding. SQL is parameterized. Row locking helps prevent a double-spend under concurrent requests. This is educational correctness, **not** a complete financial ledger design; e.g., no account ownership authorization, reconciliation workflow, immutable storage policy, multi-currency controls or formal transaction authorization.

## Acceptance and submission

- [ ] `docker compose ps` shows healthy DB and running API
- [ ] Prior Lab 02 `/ready`, `/v1/interest` still work through real COBOL
- [ ] Accounts 1001 and 1002 return synthetic balances
- [ ] A successful $25 transfer changes balances exactly once
- [ ] Replaying a UUID does not change balances
- [ ] Reusing UUID with changed payload returns 409
- [ ] Insufficient funds returns 409 with no partial posting
- [ ] Each posted transfer has 2 ledger entries summing to 0
- [ ] API restart preserves balances
- [ ] Database unavailable changes `/db/ready` to 503
- [ ] Volume deleted when lab is complete

Submit command transcript, screenshots, one sample transaction UUID (synthetic), ledger SQL output, and 5–10 sentences discussing atomicity, idempotency and locking.

## Future gates

**Gate 02:** Amazon RDS PostgreSQL in private subnets, AWS Secrets Manager, private security group ingress on TCP 5432 from ECS tasks, connection rotation, and deployment considerations. **Gate 03:** multi-task load and concurrency, deadlock prevention, recovery, incident reporting and persistence. **Gate 04 (proposed):** controlled agent access with tightly scoped permissions and auditable operations. No AWS resources are created in Gate 01.
