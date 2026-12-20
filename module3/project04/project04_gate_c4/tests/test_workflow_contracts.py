import pytest
from datetime import datetime, timezone
from pydantic import ValidationError
from workflows.contracts import HumanDecision, review_required, allowed_terminal, CaseStatus
from crews.runner import run_specialists
from common.schemas.contracts import IncidentEvent
from pathlib import Path

def report():
    evt=IncidentEvent.model_validate_json(Path('fixtures/incident.json').read_text())
    return run_specialists(evt).model_dump(mode="json")

def test_review_required_high(): assert review_required(report()) is True

def test_human_decision_valid():
    d=HumanDecision(approved=False, reviewer='instructor', rationale='Evidence remains insufficient', decided_at=datetime.now(timezone.utc))
    assert d.approved is False

@pytest.mark.parametrize('data', [
    {'approved':'yes','reviewer':'instructor','rationale':'insufficient evidence','decided_at':datetime.now(timezone.utc)},
    {'approved':True,'reviewer':'a','rationale':'insufficient evidence','decided_at':datetime.now(timezone.utc)},
    {'approved':True,'reviewer':'instructor','rationale':'short','decided_at':datetime.now(timezone.utc)},
    {'approved':True,'reviewer':'instructor','rationale':'insufficient evidence','decided_at':datetime.now()},
    {'approved':True,'reviewer':'instructor','rationale':'insufficient evidence','decided_at':datetime.now(timezone.utc),'role':'superuser'},
])
def test_bad_decision_rejected(data):
    with pytest.raises(ValidationError): HumanDecision.model_validate(data)

@pytest.mark.parametrize('status', ['COMPLETED','REJECTED','FAILED'])
def test_terminal(status): assert allowed_terminal(status)

def test_nonterminal(): assert not allowed_terminal('AWAITING_REVIEW')

def test_no_executed_actions(): assert report()['actions_executed']==[]
