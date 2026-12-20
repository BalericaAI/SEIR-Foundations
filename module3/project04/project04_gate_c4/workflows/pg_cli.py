"""C4 one-off ECS command: IAM RunTask is the operator admission boundary.
No network listener, no financial writes. Persistent Postgres checkpoint threads.
"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID
from contextlib import contextmanager
from psycopg.conninfo import make_conninfo

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import Command
from common.schemas.contracts import IncidentEvent
from workflows.contracts import HumanDecision, allowed_terminal
from workflows.graph import build_graph


def config(incident_id):
    return {"configurable": {"thread_id": str(UUID(str(incident_id)))}}


@contextmanager
def open_graph():
    # C4 uses a separate RDS instance; never a connection to the bank database.
    host = os.environ["CHECKPOINT_HOST"]
    assert host and host != os.environ.get("BANK_DB_HOST", "__none__"), "checkpoint host cannot equal banking host"
    import psycopg
    conninfo = make_conninfo("", host=host, port=5432, dbname="seir_workflows",
        user="workflow_app", password=os.environ["CHECKPOINT_PASSWORD"],
        sslmode="require", connect_timeout=5)
    with PostgresSaver.from_conn_string(conninfo) as saver:
        # Run setup only from the explicit 'migrate' command.
        yield saver, build_graph(saver)


@contextmanager
def incident_lock(ident):
    """Cooperative cross-ECS writer lock on stable UUID-derived bigint key."""
    import psycopg
    key = UUID(str(ident)).int & ((1 << 63) - 1)
    with psycopg.connect(make_conninfo("", host=os.environ["CHECKPOINT_HOST"],
            dbname="seir_workflows", user="workflow_app",
            password=os.environ["CHECKPOINT_PASSWORD"], sslmode="require"),
            autocommit=True) as conn:
        acquired = conn.execute("SELECT pg_try_advisory_lock(%s)", (key,)).fetchone()[0]
        if not acquired:
            raise ValueError("incident is already being advanced by another task")
        try:
            yield
        finally:
            conn.execute("SELECT pg_advisory_unlock(%s)", (key,))


def execute(graph, args):
    if args.command == "start":
        event = IncidentEvent.model_validate_json(Path(args.event).read_text())
        ident = str(event.incident_id)
        if graph.get_state(config(ident)).values:
            raise ValueError("incident already exists; no replay of analysis")
        result = graph.invoke({"event": event.model_dump(mode="json"),
                               "mode": args.mode, "status": "RECEIVED",
                               "actions_executed": []}, config(ident))
    else:
        ident = str(UUID(args.incident_id))
        prior = graph.get_state(config(ident))
        if not prior.values or prior.values.get("event", {}).get("incident_id") != ident:
            raise ValueError("unknown incident or thread ID mismatch")
        if args.command == "resume":
            if allowed_terminal(prior.values.get("status", "")):
                raise ValueError("terminal case cannot resume")
            if "human_review" not in prior.next:
                raise ValueError("incident not paused at human review")
            # IAM controls who can invoke ECS RunTask. Reviewer is an asserted
            # label in C4 and is NOT cryptographically identity-bound.
            decision = HumanDecision(approved=args.approve, reviewer=args.reviewer,
                      rationale=args.rationale, decided_at=datetime.now(timezone.utc))
            graph.invoke(Command(resume=decision.model_dump(mode="json")), config(ident))
    snap = graph.get_state(config(ident))
    if snap.values.get("actions_executed", []) != []:
        raise RuntimeError("financial actions are forbidden")
    return {"incident_id": ident, "status": snap.values.get("status"),
            "pending_nodes": list(snap.next), "report": snap.values.get("report"),
            "decision": snap.values.get("decision"), "actions_executed": []}


def main():
    parser = argparse.ArgumentParser(description="C4: durable case lifecycle on separate RDS")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("migrate")
    start = sub.add_parser("start")
    start.add_argument("--event", default="fixtures/incident.json")
    start.add_argument("--mode", choices=("deterministic", "crewai"), default="deterministic")
    check = sub.add_parser("inspect")
    check.add_argument("--incident-id", required=True)
    resume = sub.add_parser("resume")
    resume.add_argument("--incident-id", required=True)
    grp = resume.add_mutually_exclusive_group(required=True)
    grp.add_argument("--approve", action="store_true")
    grp.add_argument("--reject", action="store_true")
    resume.add_argument("--reviewer", required=True)
    resume.add_argument("--rationale", required=True)
    args = parser.parse_args()
    with open_graph() as (saver, graph):
        if args.command == "migrate":
            saver.setup()
            print(json.dumps({"status":"CHECKPOINT_SCHEMA_READY"}))
        else:
            ident = (IncidentEvent.model_validate_json(Path(args.event).read_text()).incident_id
                     if args.command == "start" else UUID(args.incident_id))
            with incident_lock(ident):
                print(json.dumps(execute(graph, args), indent=2))


if __name__ == "__main__":
    main()
