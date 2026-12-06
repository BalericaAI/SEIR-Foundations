"""Prove that the monitoring role has SELECT but no table mutation rights."""
import json
import os
import sys
import psycopg

TABLES = ('accounts','transfers','ledger_entries')


def main():
    if os.getenv('MONITOR_DB_USER') != 'seir_monitor':
        print('Refusing to audit an unexpected database identity',file=sys.stderr)
        return 2
    try:
        with psycopg.connect(host=os.environ['MONITOR_DB_HOST'],
                             dbname=os.environ['MONITOR_DB_NAME'],
                             user=os.environ['MONITOR_DB_USER'],
                             password=os.environ['MONITOR_DB_PASSWORD'],
                             sslmode=os.getenv('MONITOR_DB_SSLMODE','require'),
                             connect_timeout=3) as conn:
            result=[]
            for table in TABLES:
                row=conn.execute('''SELECT current_user,
                   has_table_privilege(current_user, %s, 'SELECT'),
                   has_table_privilege(current_user, %s, 'INSERT'),
                   has_table_privilege(current_user, %s, 'UPDATE'),
                   has_table_privilege(current_user, %s, 'DELETE')''',
                   (f'public.{table}',)*4).fetchone()
                result.append({'table':table,'user':row[0], 'select':row[1],
                              'insert':row[2], 'update':row[3], 'delete':row[4]})
        valid=all(r['user']=='seir_monitor' and r['select'] and not any(r[x] for x in ('insert','update','delete')) for r in result)
        print(json.dumps({'role_is_readonly':valid,'privileges':result},sort_keys=True))
        return 0 if valid else 1
    except (KeyError,psycopg.Error,OSError) as exc:
        print(json.dumps({'event':'privilege_verification_failed','type':type(exc).__name__}),file=sys.stderr)
        return 2

if __name__ == '__main__':
    sys.exit(main())
