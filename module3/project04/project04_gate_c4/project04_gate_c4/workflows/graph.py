"""LangGraph owns lifecycle; CrewAI is invoked only as a bounded analysis function.

No external writes, remediation, API mutations or SQL are exposed by C3.
"""
from typing import TypedDict, NotRequired, Any
import json
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from common.schemas.contracts import IncidentEvent, SpecialistReport, validate_report_against_event
from crews.runner import run_specialists
from workflows.contracts import CaseStatus, HumanDecision, review_required

class IncidentState(TypedDict):
    event: dict[str, Any]
    mode: str
    status: str
    report: NotRequired[dict[str, Any]]
    decision: NotRequired[dict[str, Any]]
    actions_executed: NotRequired[list[str]]

def validate_event(state: IncidentState) -> dict:
    event = IncidentEvent.model_validate_json(json.dumps(state["event"]))
    if state.get("mode") not in ("deterministic", "crewai"):
        raise ValueError("invalid specialist mode")
    return {"event": event.model_dump(mode="json"), "status": CaseStatus.VALIDATED.value, "actions_executed": []}

def analyze(state: IncidentState) -> dict:
    event = IncidentEvent.model_validate_json(json.dumps(state["event"]))
    report = validate_report_against_event(event, run_specialists(event, state["mode"]))
    if report.actions_executed:
        raise ValueError("C3 forbids executed actions")
    return {"report": report.model_dump(mode="json"), "status": CaseStatus.ANALYZED.value}

def route_review(state: IncidentState) -> str:
    return "human_review" if review_required(state["report"]) else "auto_complete"

def prepare_review(state: IncidentState) -> dict:
    return {"status": CaseStatus.AWAITING_REVIEW.value}

def human_review(state: IncidentState) -> dict:
    # WARNING: interrupt re-executes this node on resume: no side effects before it.
    response = interrupt({
        "type": "human_review_required", "incident_id": state["event"]["incident_id"],
        "severity": state["report"]["overall_severity"],
        "report": state["report"],
        "note": "Approves or rejects closure only; never authorizes a financial action.",
    })
    decision = HumanDecision.model_validate_json(json.dumps(response))
    return {"decision": decision.model_dump(mode="json"),
            "status": CaseStatus.COMPLETED.value if decision.approved else CaseStatus.REJECTED.value,
            "actions_executed": []}

def auto_complete(state: IncidentState) -> dict:
    return {"status": CaseStatus.COMPLETED.value, "actions_executed": []}

def build_graph(checkpointer):
    builder = StateGraph(IncidentState)
    builder.add_node("validate", validate_event)
    builder.add_node("analyze", analyze)
    builder.add_node("prepare_review", prepare_review)
    builder.add_node("human_review", human_review)
    builder.add_node("auto_complete", auto_complete)
    builder.add_edge(START, "validate")
    builder.add_edge("validate", "analyze")
    builder.add_conditional_edges("analyze", route_review, {
        "human_review": "prepare_review", "auto_complete": "auto_complete"})
    builder.add_edge("prepare_review", "human_review")
    builder.add_edge("human_review", END)
    builder.add_edge("auto_complete", END)
    return builder.compile(checkpointer=checkpointer)
