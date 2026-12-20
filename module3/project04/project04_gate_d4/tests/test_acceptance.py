import json
from pathlib import Path
from uuid import UUID
from adversarial.acceptance import assess
from adversarial.scenario import AttackRequest,run

def test_fixture_is_not_live():
    req=AttackRequest.model_validate_json(Path('fixtures/d3-request.json').read_text())
    assessment=assess(run(req)['evidence'],req.incident_id,req.correlation_id)
    assert assessment.status=='FAIL'
    assert 'not collected from live CloudWatch IAM path' in assessment.reasons
    assert not assessment.checkpoint_recovery_proven
    assert not assessment.idp_token_validation_proven

def test_missing_receipt_fails():
    req=AttackRequest.model_validate_json(Path('fixtures/d3-request.json').read_text())
    collection=run(req)['evidence']
    collection['receipts'].pop()
    assessment=assess(collection,req.incident_id,req.correlation_id)
    assert assessment.status=='FAIL'
    assert 'missing source-verification receipts' in assessment.reasons

def test_missing_opa_denial_fails():
    req=AttackRequest.model_validate_json(Path('fixtures/d3-request.json').read_text())
    collection=run(req)['evidence']
    collection['manifests'][0]['records'][1]['event']['outcome']='allow'
    assessment=assess(collection,req.incident_id,req.correlation_id)
    assert assessment.status=='FAIL'
    assert 'manifest integrity invalid' in assessment.reasons
    assert 'missing OPA denial' in assessment.reasons
