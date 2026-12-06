-- Read-only verification against the dedicated SEIR Lab 03 synthetic database.
-- Must run after Gate 03 stress test (which leaves a final net $0.25 transfer).
SELECT account_id,balance_cents FROM accounts ORDER BY account_id;
SELECT count(*) AS transfers FROM transfers;
SELECT count(*) AS entries FROM ledger_entries;
SELECT transfer_id, SUM(delta_cents) AS net_delta, COUNT(*) AS entry_count
  FROM ledger_entries GROUP BY transfer_id
  HAVING SUM(delta_cents) <> 0 OR COUNT(*) <> 2;
SELECT (SELECT SUM(balance_cents) FROM accounts) AS total_balance_cents,
       (SELECT COUNT(*) FROM transfers t WHERE NOT EXISTS
          (SELECT 1 FROM ledger_entries e WHERE e.transfer_id=t.transfer_id)) AS missing_ledger_transfers;
