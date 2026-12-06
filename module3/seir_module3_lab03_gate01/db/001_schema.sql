-- SEIR Foundations Module 3 Lab 03 Gate 01: educational synthetic USD ledger.
-- Run only against a dedicated disposable local database.
BEGIN;
CREATE TABLE IF NOT EXISTS accounts (
    account_id bigint PRIMARY KEY,
    display_name text NOT NULL CHECK (length(trim(display_name)) > 0),
    currency char(3) NOT NULL DEFAULT 'USD' CHECK (currency = 'USD'),
    balance_cents bigint NOT NULL CHECK (balance_cents >= 0),
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS transfers (
    transfer_id uuid PRIMARY KEY,
    from_account bigint NOT NULL REFERENCES accounts(account_id),
    to_account bigint NOT NULL REFERENCES accounts(account_id),
    amount_cents bigint NOT NULL CHECK (amount_cents > 0),
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (from_account <> to_account)
);
CREATE TABLE IF NOT EXISTS ledger_entries (
    entry_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    transfer_id uuid NOT NULL REFERENCES transfers(transfer_id),
    account_id bigint NOT NULL REFERENCES accounts(account_id),
    delta_cents bigint NOT NULL CHECK (delta_cents <> 0),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(transfer_id, account_id)
);
-- Seed is deliberately not re-applied on app restart.
INSERT INTO accounts (account_id, display_name, balance_cents) VALUES
  (1001, 'Synthetic Checking', 100000),
  (1002, 'Synthetic Savings', 50000)
ON CONFLICT (account_id) DO NOTHING;
COMMIT;
