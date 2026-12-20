import json
from pathlib import Path
from tempfile import TemporaryDirectory
import pytest
from capstone.assessment import assessment, import_artifacts
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'evidence_output/d3-offline-report.json'
M=ROOT/'frameworks/control_matrix.json'

def test_synthetic_report_not_live_certified():
    a=assessment(R,M)
    assert a.offline_chain_valid
    assert a.verdict=='SYNTHETIC_ONLY_NOT_LIVE_VERIFIED'
    assert len(a.control_results)==8
    assert all(row['status']=='LIVE_EVIDENCE_MISSING' for row in a.control_results)
    assert not any(row['compliance_assertion'] for row in a.control_results)

def test_manifest_mutation_prevents_valid_chain():
    with TemporaryDirectory() as d:
        d=Path(d)
        obj=json.loads(R.read_text())
        obj['evidence']['manifests'][0]['records'][0]['event']['summary']='tampered event'
        report=d/'bad.json';report.write_text(json.dumps(obj))
        assert assessment(report,M).offline_chain_valid is False

def test_fake_attestation_path_fails():
    with TemporaryDirectory() as d:
        d=Path(d); (d/'external').mkdir()
        p=d/'index.json';p.write_text(json.dumps([{
          'control_id':'D4-01','filename':'../secret','description':'audit evidence exists',
          'reviewer':'teacher','reviewed_at':'2026-12-20T12:00:00Z'}]))
        with pytest.raises(ValueError,match='path'):import_artifacts(p,d/'external')

def test_supplied_artifact_not_auto_certified():
    with TemporaryDirectory() as d:
        d=Path(d); f=d/'proof.txt';f.write_text('demonstration only')
        p=d/'index.json';p.write_text(json.dumps([{
            'control_id':'D4-01','filename':'proof.txt','description':'external observation for review',
            'reviewer':'instructor','reviewed_at':'2026-12-20T12:00:00Z','verified_observation':True}]))
        assets=import_artifacts(p,d)
        a=assessment(R,M,assets)
        assert a.verdict=='EXTERNAL_REVIEW_REQUIRED'
        assert a.control_results[0]['status']=='EXTERNAL_REVIEW_REQUIRED'
        assert a.control_results[0]['compliance_assertion'] is False

def test_invalid_control_rejected():
    a=assessment(R,M)
    matrix=json.loads(M.read_text())
    assert len({c['control_id'] for c in matrix})==8
    assert all(c['required_live_evidence'] for c in matrix)
