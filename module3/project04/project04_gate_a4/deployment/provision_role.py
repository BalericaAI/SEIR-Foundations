"""One-off ECS administrative task. Creates only the least-privilege reader role.

Do NOT run in the banking application service. Credentials arrive as ECS secrets.
"""
import os
import re
import psycopg
from psycopg import sql

ROLE = 'seir_bank_reader'

def main():
    if os.environ.get('ACK_PROVISION_READ_ROLE') != 'yes':
        raise SystemExit('ACK_PROVISION_READ_ROLE=yes required')
    password = os.environ['DB_READ_PASSWORD']
    if len(password) < 24:
        raise SystemExit('read-only credential too short')
    db_name = os.environ.get('DB_NAME', 'seir_lab03')
    if not re.fullmatch(r'[a-z0-9_]{1,63}', db_name):
        raise SystemExit('unexpected database name')
    with psycopg.connect(host=os.environ['DB_HOST'], dbname=db_name,
                         user=os.environ.get('DB_ADMIN_USER', 'seir_app'),
                         password=os.environ['DB_ADMIN_PASSWORD'],
                         sslmode='require', connect_timeout=8, autocommit=True) as db:
        existing = db.execute('SELECT 1 FROM pg_roles WHERE rolname=%s', (ROLE,)).fetchone()
        # PostgreSQL does not accept bind parameters in CREATE/ALTER ROLE ... PASSWORD
        # (a utility statement), so the password must be a SQL literal. sql.Literal
        # escapes it safely against injection.
        if existing:
            db.execute(sql.SQL('ALTER ROLE {} WITH LOGIN PASSWORD {} NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS').format(sql.Identifier(ROLE), sql.Literal(password)))
        else:
            db.execute(sql.SQL('CREATE ROLE {} WITH LOGIN PASSWORD {} NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS').format(sql.Identifier(ROLE), sql.Literal(password)))
        db.execute(sql.SQL('GRANT CONNECT ON DATABASE {} TO {}').format(sql.Identifier(db_name), sql.Identifier(ROLE)))
        db.execute(sql.SQL('GRANT USAGE ON SCHEMA public TO {}').format(sql.Identifier(ROLE)))
        db.execute(sql.SQL('REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {}').format(sql.Identifier(ROLE)))
        db.execute(sql.SQL('GRANT SELECT ON TABLE public.accounts, public.transfers TO {}').format(sql.Identifier(ROLE)))
    # Do not log passwords or connection strings.
    print('READ_ROLE_PROVISIONED')

if __name__ == '__main__':
    main()
