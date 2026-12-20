"""Verify reader lacks write abilities, without mutating financial records."""
import os
import psycopg

def main():
    with psycopg.connect(host=os.environ['DB_HOST'],dbname=os.getenv('DB_NAME','seir_lab03'),
                         user='seir_bank_reader',password=os.environ['DB_READ_PASSWORD'],
                         sslmode='require',connect_timeout=8) as db:
        for name in ('accounts','transfers'):
            p=db.execute('SELECT has_table_privilege(current_user,%s,%s)',('public.'+name,'SELECT')).fetchone()[0]
            assert p, 'SELECT permission missing on '+name
            for verb in ('INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER'):
                granted=db.execute('SELECT has_table_privilege(current_user,%s,%s)',('public.'+name,verb)).fetchone()[0]
                assert not granted, f'unexpected {verb} permission on {name}'
        for name in ('ledger_entries',):
            assert not db.execute('SELECT has_table_privilege(current_user,%s,%s)',('public.'+name,'SELECT')).fetchone()[0], 'unexpected ledger_entries privilege'
    print('READ_ROLE_LEAST_PRIVILEGE_OK')

if __name__ == '__main__':
    main()
