"""Executed when LangGraph/SQLite extras are available; skipped otherwise."""
import tempfile
from pathlib import Path
import pytest
pytest.importorskip('langgraph')
pytest.importorskip('langgraph.checkpoint.sqlite')
from langgraph.types import Command
from workflows.cli import graph_context, settings
from common.schemas.contracts import IncidentEvent

def test_persists_resume_without_reanalyzing():
    event=IncidentEvent.model_validate_json(Path('fixtures/incident.json').read_text())
    case_id=str(event.incident_id)
    with tempfile.TemporaryDirectory() as td:
        path=str(Path(td)/'checkpoint.sqlite')
        with graph_context(path) as g:
            result=g.invoke({'event':event.model_dump(mode='json'),'mode':'deterministic','status':'RECEIVED','actions_executed':[]}, settings(case_id))
            state=g.get_state(settings(case_id))
            assert state.values['status']=='AWAITING_REVIEW'
            assert 'human_review' in state.next
            report=state.values['report']
        with graph_context(path) as g:
            state=g.get_state(settings(case_id))
            assert state.values['report']==report
            assert 'human_review' in state.next
            g.invoke(Command(resume={'approved':False,'reviewer':'instructor','rationale':'Further investigation required','decided_at':'2026-12-20T12:00:00Z'}), settings(case_id))
            state=g.get_state(settings(case_id))
            assert state.values['status']=='REJECTED'
            assert state.values['actions_executed']==[]
            assert not state.next
