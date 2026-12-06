"""Instructor-only role provisioning. Uses application database credential once.

Run as a one-off command, not as an API or long-running task.
"""
import os
import sys
import psycopg
from psycopg import sql


def main():
    secret=os.environ.get('MONITOR_PASSWORD')
    if not secret or len(secret) < 16:
        print('MONITOR_PASSWORD must be at least 16 characters',file=sys.stderr)
        return 2
    dsn=os.environ.get('DATABASE_URL')
    if not dsn:
        print('DATABASE_URL required for one-off role provisioning',file=sys.stderr)
        return 2
    with psycopg.connect(dsn) as conn:
        # Existing local lab DB user owns tables, and can create subordinate roles only if granted CREATEROLE.
        # Local PostgreSQL Compose superuser has that right; managed RDS may require an instructor admin role.
        existing=conn.execute('SELECT 1 FROM pg_roles WHERE rolname=%s',('seir_monitor',)).fetchone()
        if not existing:
            conn.execute('CREATE ROLE seir_monitor LOGIN')
        conn.execute(sql.SQL('ALTER ROLE {} WITH LOGIN PASSWORD {} NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION').format(sql.Identifier('seir_monitor'),sql.Literal(secret)))
        conn.execute('GRANT CONNECT ON DATABASE seir_lab03 TO seir_monitor')
        conn.execute('GRANT USAGE ON SCHEMA public TO seir_monitor')
        conn.execute('GRANT SELECT ON TABLE accounts, transfers, ledger_entries TO seir_monitor')
        conn.execute('REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE accounts, transfers, ledger_entries FROM seir_monitor')
        conn.execute('ALTER ROLE seir_monitor SET default_transaction_read_only = on')
    print('Provisioned SELECT-only seir_monitor role; no credentials printed')
    return 0

if __name__=='__main__': sys.exit(main())
