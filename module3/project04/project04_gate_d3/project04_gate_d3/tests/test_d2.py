import base64,json,pytest
from datetime import datetime,timezone
from uuid import uuid4
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from evidence.contracts import RawEvent,Source
from evidence.provenance import SignedEnvelope,TrustRegistry,sign_demo
from evidence.pipeline import load_jsonl,verify
from collectors.ingest import ingest_lines,safe_output
from collectors.cloudwatch import fetch_events,SourceLogGroup
from pathlib import Path

RAW=load_jsonl(Path('fixtures/synthetic_trace.jsonl').read_text())
def fixture(source=None):
    event=next((e for e in RAW if source is None or e.source==source))
    key=Ed25519PrivateKey.generate()
    pub=key.public_key().public_bytes(encoding=serialization.Encoding.Raw,format=serialization.PublicFormat.Raw)
    reg=TrustRegistry.from_config({'keys':[{'key_id':'jwt.test-key','source':event.source.value,'public_key_b64':base64.b64encode(pub).decode()}]})
    env=sign_demo(event,'jwt.test-key',key)
    return event,key,reg,env

def test_verified_signed_event():
    ev,key,reg,env=fixture()
    out=ingest_lines([(ev.source.value,'test/1',env.model_dump_json())],reg)
    assert len(out.receipts)==1 and out.receipts[0].origin_verified
    assert out.manifests[0].all_sources_verified and verify(out.manifests[0])

def test_signed_text_tamper_is_quarantined():
    ev,key,reg,env=fixture()
    obj=env.model_dump(mode='json');obj['event']['summary']='altered suspicious payload'
    out=ingest_lines([(ev.source.value,'test/1',json.dumps(obj))],reg)
    assert not out.manifests and len(out.quarantine)==1
    assert 'altered' not in str(out.quarantine)

def test_wrong_source_group_quarantined():
    ev,key,reg,env=fixture()
    out=ingest_lines([('opa','test/1',env.model_dump_json())],reg)
    assert len(out.quarantine)==1

def test_wrong_key_source_rejected():
    ev,key,reg,env=fixture()
    obj=env.model_dump(mode='json');obj['source']='opa';obj['event']['source']='opa'
    out=ingest_lines([('opa','test/1',json.dumps(obj))],reg)
    assert len(out.quarantine)==1

def test_unknown_key_rejected():
    ev,key,reg,env=fixture()
    obj=env.model_dump(mode='json');obj['key_id']='unknown.key'
    assert len(ingest_lines([(ev.source.value,'test/1',json.dumps(obj))],reg).quarantine)==1

def test_malformed_unsigned_log_not_attested():
    ev,key,reg,env=fixture()
    out=ingest_lines([('jwt','test/1',json.dumps({'component':'mcp_auth_proxy','outcome':'deny','authorization':'Bearer secret'}))],reg,transport='cloudwatch_iam')
    assert not out.receipts and len(out.quarantine)==1
    assert 'secret' not in json.dumps(safe_output(out))

def test_duplicate_event_id_quarantined():
    ev,key,reg,env=fixture()
    out=ingest_lines([(ev.source.value,'test/1',env.model_dump_json()),(ev.source.value,'test/2',env.model_dump_json())],reg)
    assert len(out.receipts)==1 and len(out.quarantine)==1

def test_cross_incident_group_separation():
    ev,key,reg,env=fixture()
    ev2=ev.model_copy(update={'event_id':uuid4(),'incident_id':uuid4()})
    env2=sign_demo(ev2,'jwt.test-key',key)
    out=ingest_lines([(ev.source.value,'test/1',env.model_dump_json()),(ev.source.value,'test/2',env2.model_dump_json())],reg)
    assert len(out.manifests)==2

def test_source_verified_input_cannot_self_attest():
    ev,key,reg,env=fixture()
    with pytest.raises(ValueError):sign_demo(ev.model_copy(update={'source_verified':True}),'jwt.test-key',key)

def test_public_registry_rejects_private_extra_fields():
    ev,key,reg,env=fixture()
    with pytest.raises(ValueError):TrustRegistry.from_config({'keys':[{'key_id':'jwt.test-key','source':'jwt','private_key_b64':'test','public_key_b64':'x'}]})

def test_signed_event_with_injected_true_rejected():
    ev,key,reg,env=fixture()
    obj=env.model_dump(mode='json');obj['event']['source_verified']=True
    out=ingest_lines([(ev.source.value,'test/1',json.dumps(obj))],reg)
    assert len(out.quarantine)==1

class FakeCW:
    def __init__(self,responses): self.responses=iter(responses);self.calls=[]
    def filter_log_events(self,**kw):self.calls.append(kw);return next(self.responses)

def test_cloudwatch_read_only_bounded():
    f=FakeCW([{'events':[{'eventId':'1','logStreamName':'service/1','message':'untrusted'}]}])
    out=fetch_events(groups=[SourceLogGroup('jwt','/aws/ecs/test','service/')],start_ms=100,end_ms=200,client=f)
    assert len(out)==1 and out[0][2]=='untrusted'
    assert f.calls[0]['logStreamNamePrefix']=='service/'

def test_cloudwatch_page_token_and_no_infinite_loop():
    f=FakeCW([{'events':[],'nextToken':'a'},{'events':[],'nextToken':'a'}])
    assert fetch_events(groups=[SourceLogGroup('jwt','/aws/ecs/test')],start_ms=100,end_ms=200,client=f)==[]
    assert len(f.calls)==2

def test_cloudwatch_rejects_huge_windows():
    with pytest.raises(ValueError):fetch_events(groups=[],start_ms=0,end_ms=2*24*3600*1000)

def test_cloudwatch_rejects_overflow():
    f=FakeCW([{'events':[{'eventId':'1','logStreamName':'s','message':'a'}]*3}])
    with pytest.raises(ValueError):fetch_events(groups=[SourceLogGroup('jwt','/aws/ecs/test')],start_ms=0,end_ms=100,client=f,max_per_group=2)

def test_origin_flags_not_cloud_origin():
    ev,key,reg,env=fixture()
    out=ingest_lines([(ev.source.value,'cloudwatch/one',env.model_dump_json())],reg,transport='cloudwatch_iam')
    assert out.receipts[0].origin_verified
    assert safe_output(out)['claims']['cloud_origin_proven'] is False

def test_envelope_extra_field_rejected():
    ev,key,reg,env=fixture()
    obj=env.model_dump(mode='json');obj['override']='allow'
    assert len(ingest_lines([('jwt','test/1',json.dumps(obj))],reg).quarantine)==1
