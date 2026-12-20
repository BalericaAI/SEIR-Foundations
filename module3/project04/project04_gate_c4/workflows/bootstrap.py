"""Run once via privileged ECS task; never mount this secret in incident tasks."""
import os
import psycopg
from psycopg import sql


def main():
    conn = psycopg.connect(host=os.environ["CHECKPOINT_HOST"], dbname="seir_workflows",
        user="workflow_admin", password=os.environ["CHECKPOINT_MASTER_PASSWORD"],
        sslmode="require", connect_timeout=5, autocommit=True)
    with conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = 'workflow_app'")
            exists = cur.fetchone()
            if not exists:
                cur.execute(sql.SQL("CREATE ROLE workflow_app LOGIN PASSWORD {}").format(
                    sql.Literal(os.environ["CHECKPOINT_PASSWORD"])))
            else:
                cur.execute(sql.SQL("ALTER ROLE workflow_app PASSWORD {}").format(
                    sql.Literal(os.environ["CHECKPOINT_PASSWORD"])))
            cur.execute("GRANT CONNECT ON DATABASE seir_workflows TO workflow_app")
            cur.execute("GRANT USAGE, CREATE ON SCHEMA public TO workflow_app")
    print("WORKFLOW_ROLE_READY")


if __name__ == "__main__":
    main()
