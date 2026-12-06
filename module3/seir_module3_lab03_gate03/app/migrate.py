"""One-off ECS task: initialize schema, never reset existing balances."""
import os
import time
from pathlib import Path
import psycopg
from app.ledger import connection


def apply_schema():
    script = Path("/app/db/001_schema.sql").read_text(encoding="utf-8")
    # Schema has BEGIN/COMMIT and idempotent CREATE TABLE/INSERT operations.
    for attempt in range(12):
        try:
            with connection() as conn:
                conn.execute(script)
            print("SCHEMA_MIGRATION_OK", flush=True)
            return
        except (psycopg.OperationalError, OSError):
            if attempt == 11:
                raise
            time.sleep(5)


if __name__ == "__main__":
    if os.getenv("CONFIRM_SYNTHETIC_DATABASE") != "yes":
        raise SystemExit("Migration restricted to synthetic classroom database")
    apply_schema()
