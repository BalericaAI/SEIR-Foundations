"""Database evidence collector. DB role AND transaction both enforce read-only behavior."""
import os
import psycopg
from psycopg.rows import dict_row


def read_evidence(window_hours: int = 24) -> dict:
    if not 1 <= window_hours <= 168:
        raise ValueError('window_hours must be 1..168')
    env = {x: os.getenv(x) for x in ('MONITOR_DB_HOST', 'MONITOR_DB_NAME','MONITOR_DB_USER','MONITOR_DB_PASSWORD')}
    if not all(env.values()) or env['MONITOR_DB_USER'] != 'seir_monitor':
        raise RuntimeError('Dedicated seir_monitor read-only credentials are required; no fallback to application DB credentials')
    sslmode = os.getenv('MONITOR_DB_SSLMODE','require')
    # Local Compose only: 'disable' permitted explicitly to handle local docker networking.
    if sslmode not in ('require','verify-full','verify-ca','disable'):
        raise RuntimeError('unsupported monitor SSL mode')
    with psycopg.connect(host=env['MONITOR_DB_HOST'], dbname=env['MONITOR_DB_NAME'],
                         user=env['MONITOR_DB_USER'], password=env['MONITOR_DB_PASSWORD'],
                         port=5432,sslmode=sslmode,row_factory=dict_row,connect_timeout=3) as conn:
        with conn.transaction():
            conn.execute('SET TRANSACTION READ ONLY')
            conn.execute('SET LOCAL statement_timeout = 5000')
            params=(window_hours,)
            n=conn.execute("SELECT count(*) AS n FROM transfers WHERE created_at >= now() - (%s * interval '1 hour')",params).fetchone()['n']
            large=conn.execute("""SELECT transfer_id, amount_cents FROM transfers
               WHERE created_at >= now() - (%s * interval '1 hour') AND amount_cents >= 50000
               ORDER BY created_at DESC, transfer_id LIMIT 100""",params).fetchall()
            velocity=conn.execute("""SELECT from_account, count(*) AS transfer_count FROM transfers
               WHERE created_at >= now() - (%s * interval '1 hour')
               GROUP BY from_account HAVING count(*) >= 4 ORDER BY from_account LIMIT 100""",params).fetchall()
            unbalanced=conn.execute("""SELECT transfer_id, sum(delta_cents) AS net_delta_cents, count(*) AS entries
               FROM ledger_entries GROUP BY transfer_id HAVING sum(delta_cents) <> 0
               ORDER BY transfer_id LIMIT 100""").fetchall()
            missing=conn.execute("""SELECT t.transfer_id, count(e.entry_id) AS entries FROM transfers t
               LEFT JOIN ledger_entries e ON e.transfer_id=t.transfer_id
               GROUP BY t.transfer_id HAVING count(e.entry_id) <> 2
               ORDER BY t.transfer_id LIMIT 100""").fetchall()
    return {'window_hours': window_hours,'scanned_transfers':int(n),
            'large_transfers':large,'high_velocity':velocity,
            'unbalanced':unbalanced,'missing_entries':missing}
