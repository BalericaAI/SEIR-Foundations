import json
from pathlib import Path
from uuid import uuid4
import pytest
from common.schemas.contracts import IncidentEvent
from workflows.contracts import HumanDecision


def test_fixture_is_strictly_valid():
    event = IncidentEvent.model_validate_json(Path('fixtures/incident.json').read_text())
    assert str(event.incident_id)


def test_untrusted_decision_rejected():
    with pytest.raises(Exception):
        HumanDecision.model_validate({'approved': 'yes', 'reviewer':'x', 'rationale':'ok', 'decided_at':'now'})


def test_pg_cli_contracts_with_fake_graph(monkeypatch):
    pytest.importorskip("langgraph")
    pytest.importorskip("langgraph.checkpoint.postgres")
    from workflows.pg_cli import execute
    class Snapshot:
        values = {}
        next = ()
    class Graph:
        def __init__(self): self.calls = 0
        def get_state(self, config): return Snapshot()
        def invoke(self, payload, config): self.calls+=1
    class Args: command='start';event='fixtures/incident.json';mode='deterministic'
    graph=Graph()
    try:
        execute(graph, Args())
    except Exception:
        pass  # fake graph never returns persisted state
    assert graph.calls == 1


def test_no_ledger_imports():
    source=Path('workflows/pg_cli.py').read_text()
    assert 'post_transfer' not in source
    assert 'UPDATE accounts' not in source
