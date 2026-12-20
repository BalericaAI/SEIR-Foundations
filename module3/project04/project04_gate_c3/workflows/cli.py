"""Local C3 CLI for persistent synthetic case lifecycle.
Use one CLI writer at a time per SQLite checkpoint database. C4 uses PostgreSQL.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID
from contextlib import contextmanager

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from common.schemas.contracts import IncidentEvent
from workflows.contracts import HumanDecision, allowed_terminal
from workflows.graph import build_graph

@contextmanager
def graph_context(checkpoint_path: str):
    file = Path(checkpoint_path)
    file.parent.mkdir(parents=True, exist_ok=True)
    with SqliteSaver.from_conn_string(str(file)) as saver:
        saver.setup()
        yield build_graph(saver)

def settings(incident_id: str):
    return {"configurable": {"thread_id": incident_id}}

def get_snapshot(graph, case_id):
    return graph.get_state(settings(case_id))

def display(state, case_id):
    snap = get_snapshot(state, case_id)
    if not snap.values:
        raise ValueError("incident not found")
    print(json.dumps({"incident_id": case_id, "status": snap.values.get("status"),
                      "pending_nodes": list(snap.next),
                      "report": snap.values.get("report"),
                      "decision": snap.values.get("decision"),
                      "actions_executed": snap.values.get("actions_executed", [])}, indent=2))

def main():
    p = argparse.ArgumentParser(description="Gate C3: local durable incident lifecycle")
    p.add_argument("--db", default=".local/c3_checkpoints.sqlite")
    sub = p.add_subparsers(dest="command", required=True)
    start = sub.add_parser("start"); start.add_argument("--event", default="fixtures/incident.json")
    start.add_argument("--mode", choices=["deterministic", "crewai"], default="deterministic")
    inspect = sub.add_parser("inspect"); inspect.add_argument("--incident-id", required=True)
    resume = sub.add_parser("resume"); resume.add_argument("--incident-id", required=True)
    review = resume.add_mutually_exclusive_group(required=True)
    review.add_argument("--approve", action="store_true")
    review.add_argument("--reject", action="store_true")
    resume.add_argument("--reviewer", required=True)
    resume.add_argument("--rationale", required=True)
    a = p.parse_args()
    with graph_context(a.db) as graph:
        if a.command == "start":
            event = IncidentEvent.model_validate_json(Path(a.event).read_text())
            case_id = str(event.incident_id)
            prior = get_snapshot(graph, case_id)
            if prior.values:
                raise SystemExit(f"Case {case_id} already exists; use inspect/resume (never restart)")
            graph.invoke({"event":event.model_dump(mode="json"), "mode":a.mode,
                          "status":"RECEIVED", "actions_executed":[]}, settings(case_id))
        else:
            case_id = str(UUID(a.incident_id))
            prior = get_snapshot(graph, case_id)
            if not prior.values or prior.values.get("event",{}).get("incident_id") != case_id:
                raise SystemExit("unknown incident / invalid thread binding")
            if a.command == "resume":
                if allowed_terminal(prior.values.get("status", "")):
                    raise SystemExit("incident already terminal; cannot resume")
                if "human_review" not in prior.next:
                    raise SystemExit("incident is not awaiting human review")
                decision = HumanDecision(approved=a.approve, reviewer=a.reviewer,
                    rationale=a.rationale, decided_at=datetime.now(timezone.utc))
                graph.invoke(Command(resume=decision.model_dump(mode="json")), settings(case_id))
        display(graph, case_id)
if __name__ == "__main__":
    main()
