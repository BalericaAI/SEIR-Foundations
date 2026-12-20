import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import pytest
from pydantic import ValidationError
from evidence.contracts import Manifest, RawEvent, Source
from evidence.pipeline import ZERO, assemble, canonical, decode_line, hash_step, load_jsonl, redact, verify

FIXTURE=Path(__file__).resolve().parents[1]/'fixtures/synthetic_trace.jsonl'

def loaded(): return load_jsonl(FIXTURE.read_text())

def test_sources_present(): assert {e.source for e in loaded()} == set(Source)
def test_chain_valid(): assert verify(assemble(loaded()))
def test_sequence(): assert [r.sequence for r in assemble(loaded()).records] == list(range(1,7))
def test_genesis(): assert assemble(loaded()).records[0].previous_sha256 == ZERO
def test_digest_deterministic():
    a=assemble(loaded()); b=assemble(list(reversed(loaded())))
    assert a.final_sha256==b.final_sha256

def test_manifest_roundtrip(): assert verify(Manifest.model_validate_json(assemble(loaded()).model_dump_json()))
def test_blank_ignored(): assert len(load_jsonl('\n'+FIXTURE.read_text()+'\n'))==6
def test_empty_rejected():
    with pytest.raises(ValueError, match='no events'): assemble([])
def test_duplicate_rejected():
    with pytest.raises(ValueError, match='duplicate'): assemble(loaded()+[loaded()[0]])
def test_correlation_mismatch_rejected():
    a=loaded(); a[0]=a[0].model_copy(update={'correlation_id':uuid4()})
    with pytest.raises(ValueError, match='correlation'): assemble(a)
def test_incident_mismatch_rejected():
    a=loaded(); a[0]=a[0].model_copy(update={'incident_id':uuid4()})
    with pytest.raises(ValueError, match='incident'): assemble(a)
def test_unknown_field_denied():
    d=json.loads(FIXTURE.read_text().splitlines()[0]); d['secret_header']='no'
    with pytest.raises(ValidationError): decode_line(json.dumps(d))
def test_naive_timestamp_denied():
    d=json.loads(FIXTURE.read_text().splitlines()[0]); d['observed_at']='2026-12-20T12:00:00'
    with pytest.raises(ValidationError): decode_line(json.dumps(d))
def test_invalid_source_denied():
    d=json.loads(FIXTURE.read_text().splitlines()[0]); d['source']='unknown'
    with pytest.raises(ValidationError): decode_line(json.dumps(d))
def test_malformed_json_denied():
    with pytest.raises(ValueError, match='line 1'): load_jsonl('{bad')
def test_redact_bearer(): assert 'abc.123' not in redact('Bearer abc.123 and more')
def test_redact_password(): assert 'hunter2' not in redact('password=hunter2')
def test_redact_balance(): assert '900000' not in redact('balance_cents:900000')
def test_summary_redacted_before_digest():
    a=loaded(); a[0]=a[0].model_copy(update={'summary':'Bearer abc.def.ghi is forbidden'})
    m=assemble(a); assert 'abc.def.ghi' not in m.model_dump_json(); assert verify(m)
def test_tamper_event_fails():
    m=assemble(loaded()); d=json.loads(m.model_dump_json()); d['records'][0]['event']['summary']='Modified after hashing'
    assert not verify(Manifest.model_validate_json(json.dumps(d)))
def test_tamper_digest_fails():
    m=assemble(loaded()); d=json.loads(m.model_dump_json()); d['records'][2]['record_sha256']='0'*64
    assert not verify(Manifest.model_validate_json(json.dumps(d)))
def test_reorder_fails():
    m=assemble(loaded()); d=json.loads(m.model_dump_json()); d['records'][0],d['records'][1]=d['records'][1],d['records'][0]
    assert not verify(Manifest.model_validate_json(json.dumps(d)))
def test_drop_record_fails():
    m=assemble(loaded()); d=json.loads(m.model_dump_json()); d['records'].pop()
    with pytest.raises(ValidationError): Manifest.model_validate_json(json.dumps(d))
def test_false_source_verification(): assert assemble(loaded()).all_sources_verified is False
def test_source_verification_not_proven_by_hash():
    m=assemble(loaded()); assert verify(m) and not m.all_sources_verified
def test_hash_uses_canonical_json():
    m=assemble(loaded()); r=m.records[0]
    assert r.record_sha256==hash_step(ZERO,1,r.event)
def test_canonical_sort(): assert canonical({'z':2,'a':1}) == canonical({'a':1,'z':2})
def test_prohibited_actor_format():
    d=json.loads(FIXTURE.read_text().splitlines()[0]); d['actor_ref']='Bearer abc'
    with pytest.raises(ValidationError): decode_line(json.dumps(d))
def test_generated_timestamp_timezone(): assert assemble(loaded()).generated_at.utcoffset() is not None
