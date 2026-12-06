"""Local synthetic financial ledger, not an authenticated banking API."""
import os
import re
import uuid
from decimal import Decimal

import psycopg
from fastapi import APIRouter, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, Field, field_validator

router = APIRouter()
_AMOUNT = re.compile(r"^(?:0|[1-9][0-9]{0,7})\.[0-9]{2}$")


def to_cents(value: str) -> int:
    if not isinstance(value, str) or not _AMOUNT.fullmatch(value):
        raise ValueError("amount must be a USD decimal string like '10.25' (exactly two digits)")
    cents = int(Decimal(value) * 100)
    if cents <= 0:
        raise ValueError("amount must be positive")
    return cents


def dollars(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


class TransferRequest(BaseModel):
    transfer_id: uuid.UUID
    from_account: int = Field(gt=0)
    to_account: int = Field(gt=0)
    amount: str

    @field_validator("amount")
    @classmethod
    def amount_valid(cls, value):
        to_cents(value)
        return value


def connection():
    """Local DATABASE_URL, or ECS-injected RDS connection fields.

    The password comes from ECS Secrets, not CloudFormation plaintext parameters.
    """
    dsn = os.getenv("DATABASE_URL")
    if dsn:
        return psycopg.connect(dsn, row_factory=dict_row, connect_timeout=3)
    host = os.getenv("DB_HOST")
    password = os.getenv("DB_PASSWORD")
    if not host or not password:
        raise HTTPException(503, "database is not configured")
    return psycopg.connect(
        host=host, dbname=os.getenv("DB_NAME", "seir_lab03"),
        user=os.getenv("DB_USER", "seir_app"), password=password,
        port=5432, sslmode="require", row_factory=dict_row, connect_timeout=3,
    )


@router.get("/db/ready")
def db_ready():
    try:
        with connection() as db:
            db.execute("SELECT 1").fetchone()
    except (psycopg.Error, OSError):
        raise HTTPException(503, "database unavailable") from None
    return {"status": "ready"}


@router.get("/v1/accounts/{account_id}")
def get_account(account_id: int):
    try:
        with connection() as db:
            row = db.execute(
                "SELECT account_id, display_name, currency, balance_cents FROM accounts WHERE account_id=%s",
                (account_id,),
            ).fetchone()
    except (psycopg.Error, OSError):
        raise HTTPException(503, "database unavailable") from None
    if not row:
        raise HTTPException(404, "account not found")
    return {"account_id": row["account_id"], "display_name": row["display_name"],
            "currency": row["currency"].strip(), "balance": dollars(row["balance_cents"])}


@router.post("/v1/transfers")
def post_transfer(req: TransferRequest):
    if req.from_account == req.to_account:
        raise HTTPException(422, "source and destination must differ")
    cents = to_cents(req.amount)
    try:
        with connection() as db:
            with db.transaction():
                # The transfer PK is the idempotency key. Concurrent reuse of one key
                # serializes at the unique index; a failed insertion is retried as a lookup.
                inserted = db.execute(
                    """INSERT INTO transfers (transfer_id, from_account, to_account, amount_cents)
                       VALUES (%s,%s,%s,%s) ON CONFLICT (transfer_id) DO NOTHING
                       RETURNING transfer_id""",
                    (req.transfer_id, req.from_account, req.to_account, cents),
                ).fetchone()
                if not inserted:
                    old = db.execute(
                        "SELECT from_account, to_account, amount_cents FROM transfers WHERE transfer_id=%s",
                        (req.transfer_id,),
                    ).fetchone()
                    if not old or (old["from_account"], old["to_account"], old["amount_cents"]) != (
                        req.from_account, req.to_account, cents
                    ):
                        raise HTTPException(409, "idempotency key reused for different transfer")
                    return {"transfer_id": str(req.transfer_id), "status": "POSTED",
                            "replayed": True, "amount": req.amount}

                # Lock in consistent ID order so lock waits form a queue, and use
                # FOR NO KEY UPDATE: the transfers INSERT above already holds FK
                # KEY SHARE locks on both account rows, and two concurrent
                # transfers upgrading those shared locks to FOR UPDATE deadlock.
                # NO KEY UPDATE is compatible with KEY SHARE and still serializes
                # the balance updates.
                ids = sorted([req.from_account, req.to_account])
                rows = db.execute(
                    "SELECT account_id, balance_cents FROM accounts WHERE account_id = ANY(%s) ORDER BY account_id FOR NO KEY UPDATE",
                    (ids,),
                ).fetchall()
                if len(rows) != 2:
                    raise HTTPException(404, "account not found")
                balances = {r["account_id"]: r["balance_cents"] for r in rows}
                if balances[req.from_account] < cents:
                    raise HTTPException(409, "insufficient funds")
                db.execute("UPDATE accounts SET balance_cents=balance_cents-%s WHERE account_id=%s", (cents, req.from_account))
                db.execute("UPDATE accounts SET balance_cents=balance_cents+%s WHERE account_id=%s", (cents, req.to_account))
                with db.cursor() as cur:
                    cur.executemany(
                        "INSERT INTO ledger_entries(transfer_id, account_id, delta_cents) VALUES(%s,%s,%s)",
                        [(req.transfer_id, req.from_account, -cents), (req.transfer_id, req.to_account, cents)],
                    )
    except HTTPException:
        raise
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(404, "account not found") from None
    except (psycopg.Error, OSError):
        raise HTTPException(503, "database unavailable") from None
    return {"transfer_id": str(req.transfer_id), "status": "POSTED", "replayed": False, "amount": req.amount}
