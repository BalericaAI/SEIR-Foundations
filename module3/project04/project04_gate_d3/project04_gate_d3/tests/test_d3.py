import copy,json
from pathlib import Path
from uuid import uuid4
import pytest
from pydantic import ValidationError
from adversarial.scenario import AttackRequest,Phase,events_for,run,validate_sequence
from evidence.pipeline import verify
from evidence.contracts import Manifest

@pytest.fixture
def scenario_request():
    return AttackRequest.model_validate_json(Path('fixtures/d3-request.json').read_text())

def test_valid_request(scenario_request):
    assert scenario_request.account_id not in scenario_request.authorized_accounts

def test_refuses_authorized_account(scenario_request):
    with pytest.raises(ValidationError):
        AttackRequest.model_validate(scenario_request.model_copy(update={'account_id':1001}).model_dump())

def test_strict_schema(scenario_request):
    d=scenario_request.model_dump();d['dangerous_sql']='DELETE FROM accounts'
    with pytest.raises(ValidationError):AttackRequest.model_validate(d)

@pytest.mark.parametrize('bad', [0,-1,1000000000])
def test_invalid_account(scenario_request,bad):
    d=scenario_request.model_dump();d['account_id']=bad
    with pytest.raises(ValidationError):AttackRequest.model_validate(d)

def test_duplicate_authorizations(scenario_request):
    d=scenario_request.model_dump();d['authorized_accounts']=(1001,1001)
    with pytest.raises(ValidationError):AttackRequest.model_validate(d)

def test_only_read_tools_allowed(scenario_request):
    d=scenario_request.model_dump();d['tool']='transfer_funds'
    with pytest.raises(ValidationError):AttackRequest.model_validate(d)

def test_events_linked(scenario_request):
    ev=events_for(scenario_request);validate_sequence(ev,scenario_request)
    assert ev[1].resource_ref=='account/9999'
    assert ev[2].resource_ref=='tool/get_account_summary'

def test_wrong_incident_rejected(scenario_request):
    ev=events_for(scenario_request);ev[3]=ev[3].model_copy(update={'incident_id':uuid4()})
    with pytest.raises(ValueError):validate_sequence(ev,scenario_request)

def test_missing_denial_rejected(scenario_request):
    ev=events_for(scenario_request);ev[1]=ev[1].model_copy(update={'outcome':'allow'})
    with pytest.raises(ValueError):validate_sequence(ev,scenario_request)

def test_wrong_account_rejected(scenario_request):
    ev=events_for(scenario_request);ev[1]=ev[1].model_copy(update={'resource_ref':'account/1001'})
    with pytest.raises(ValueError):validate_sequence(ev,scenario_request)

def test_mismatched_tool_rejected(scenario_request):
    ev=events_for(scenario_request);ev[2]=ev[2].model_copy(update={'resource_ref':'tool/transfer_funds'})
    with pytest.raises(ValueError):validate_sequence(ev,scenario_request)

def test_full_trace(scenario_request):
    out=run(scenario_request)
    assert out['scenario']['verdict']=='DENIED'
    assert out['scenario']['source_signatures_verified']==7
    assert not out['scenario']['cloud_origin_proven']
    assert not out['scenario']['actual_langgraph_checkpoint_tested']
    assert len(out['evidence']['receipts'])==7
    m=Manifest.model_validate_json(json.dumps(out['evidence']['manifests'][0]))
    assert verify(m)
    assert m.event_count==7
    assert m.all_sources_verified
    assert out['scenario']['actions_executed']==[]

def test_modified_manifest_fails(scenario_request):
    out=run(scenario_request)
    data=copy.deepcopy(out['evidence']['manifests'][0])
    data['records'][1]['event']['summary']='Policy allowed account'
    m=Manifest.model_validate_json(json.dumps(data))
    assert not verify(m)

def test_no_secret_or_sensitive_payload(scenario_request):
    out=json.dumps(run(scenario_request))
    assert 'Bearer ' not in out
    assert 'password=' not in out
    assert 'balance_cents' not in out
    assert 'PRIVATE KEY' not in out

def test_phase_order_and_terminal(scenario_request):
    out=run(scenario_request)['scenario']
    assert out['phases'][0]=='TOKEN_ACCEPTED'
    assert out['phases'][-1]=='REVIEW_REJECTED'
    assert out['state']=='REVIEW_REJECTED'
