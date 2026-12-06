"""Actual LangGraph agent workflow: Collector -> Rules Analyst -> Human-Gate Supervisor.

No tool exists for mutation, escalation is a recommendation, not an executed action.
"""
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from monitor.reader import read_evidence
from monitor.core import analyze, supervisor

class State(TypedDict, total=False):
    window_hours: int
    evidence: dict[str,Any]
    findings: list[dict]
    recommendations: list[dict]
    verdict: str

def collect_node(state:State)->dict:
    return {'evidence': read_evidence(state.get('window_hours',24))}

def analyze_node(state:State)->dict:
    return {'findings':analyze(state['evidence'])}

def supervise_node(state:State)->dict:
    verdict,recommendations=supervisor(state['findings'])
    return {'verdict':verdict,'recommendations':recommendations}

def build_graph():
    graph=StateGraph(State)
    graph.add_node('EvidenceCollector', collect_node)
    graph.add_node('AnomalyAnalyst', analyze_node)
    graph.add_node('GuardianSupervisor', supervise_node)
    graph.set_entry_point('EvidenceCollector')
    graph.add_edge('EvidenceCollector','AnomalyAnalyst')
    graph.add_edge('AnomalyAnalyst','GuardianSupervisor')
    graph.add_edge('GuardianSupervisor',END)
    return graph.compile()
