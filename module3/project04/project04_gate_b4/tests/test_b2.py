import json
import time
import uuid
import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from b2.identity import JWTVerifier
from b2.policy import OPAAuthorizer, PolicyUnavailable
from b2.proxy import create_app
from b2.contracts import Principal, ToolRequest, AuthorizationInput

ISS='https://auth.example.test/oidc'
AUD='https://mcp.example.test/mcp'
KEY=rsa.generate_private_key(public_exponent=65537,key_size=2048)
class JWK:
    def __init__(self):self.key=KEY.public_key()
class JWKClient:
    def get_signing_key_from_jwt(self,token):return JWK()

def token(**changes):
    now=int(time.time())
    payload=dict(iss=ISS,sub='student01',aud=AUD,exp=now+3600,iat=now,nbf=now,
        client_id='classroom',scope='banking:read',roles=['ledger_observer'],account_ids=[1001])
    payload.update(changes)
    return jwt.encode(payload,KEY,algorithm='RS256',headers={'kid':'test-key'})

async def opa_handler(req):
    data=json.loads(req.content)['input']; p=data['principal']; r=data['request']
    allowed=(r['account_id'] in p['account_ids'] and 'banking:read' in p['scopes']
             and 'ledger_observer' in p['roles'] and r['tool'] in ('get_account_summary','get_transaction_history'))
    return httpx.Response(200,json={'result':{'allow':allowed,'reason':'PERMITTED' if allowed else 'DEFAULT_DENY'}})

async def upstream(req):
    assert req.headers.get('authorization') is None  # never forward user token
    assert '/mcp' in str(req.url)
    return httpx.Response(200,json={'jsonrpc':'2.0','id':1,'result':{'content':[]}})

@pytest.fixture
def client():
    verifier=JWTVerifier(ISS,AUD,ISS+'/jwks',jwks_client=JWKClient())
    app=create_app(verifier=verifier,authorizer=OPAAuthorizer(transport=httpx.MockTransport(opa_handler)),
                   upstream='http://127.0.0.1:8001/mcp',transport=httpx.MockTransport(upstream))
    return TestClient(app)

def req(name='get_account_summary', account_id=1001, **extra):
    return {'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':name,'arguments':dict(account_id=account_id,**extra)}}

def post(c,payload=None,authorization=None):
    return c.post('/mcp',json=payload or req(),headers={'authorization':'Bearer '+(authorization or token())})

def test_valid(client):assert post(client).status_code==200

def test_wrong_audience(client):assert post(client,authorization=token(aud='https://other.example.test')).status_code==401

def test_wrong_issuer(client):assert post(client,authorization=token(iss='https://evil.example.test')).status_code==401

def test_expired(client):assert post(client,authorization=token(exp=int(time.time())-200)).status_code==401

def test_future_nbf(client):assert post(client,authorization=token(nbf=int(time.time())+200)).status_code==401

def test_wrong_alg(client):
    unsigned=jwt.encode(dict(iss=ISS,sub='x',aud=AUD,exp=int(time.time())+1000), 'x'*32, algorithm='HS256')
    assert post(client,authorization=unsigned).status_code==401

def test_missing_token(client):assert client.post('/mcp',json=req()).status_code==401

def test_other_account(client):assert post(client,req(account_id=9999)).status_code==403

def test_missing_scope(client):assert post(client,authorization=token(scope='')).status_code==403

def test_unknown_tool(client):assert post(client,req(name='transfer_funds')).status_code==400

def test_role_spoof(client):assert post(client,req(role='admin')).status_code==400

def test_batch_disallowed(client):assert post(client,[req(),req()]).status_code==400

def test_bad_payload(client):assert post(client,{'x':1}).status_code==400

def test_metadata(client):
    r=client.get('/.well-known/oauth-protected-resource')
    assert r.status_code==200 and r.json()['resource']==AUD

def test_get_not_allowed(client):assert client.get('/mcp',headers={'authorization':'Bearer '+token()}).status_code==405

def test_pydantic_extra():
    with pytest.raises(Exception):ToolRequest.model_validate({'tool':'get_account_summary','account_id':1,'purpose':'audit','sql':'DELETE'})

def test_opa_undefined_fails_closed():
    async def undefined(req):return httpx.Response(200,json={})
    p=Principal(subject='x',issuer=ISS,client_id='test',scopes=['banking:read'],roles=[],account_ids=[1])
    a=OPAAuthorizer(transport=httpx.MockTransport(undefined))
    import asyncio
    with pytest.raises(PolicyUnavailable): asyncio.run(a.decide(AuthorizationInput(principal=p,request=ToolRequest(tool='get_account_summary',account_id=1,purpose='audit'))))

def test_opa_outage_fails_closed():
    async def outage(req):return httpx.Response(503)
    p=Principal(subject='x',issuer=ISS,client_id='test',scopes=['banking:read'],roles=[],account_ids=[1])
    a=OPAAuthorizer(transport=httpx.MockTransport(outage))
    import asyncio
    with pytest.raises(PolicyUnavailable): asyncio.run(a.decide(AuthorizationInput(principal=p,request=ToolRequest(tool='get_account_summary',account_id=1,purpose='audit'))))


def test_id_token_explicitly_rejected(client):
    assert post(client,authorization=token(token_use='id')).status_code == 401

def test_malformed_roles_rejected(client):
    assert post(client,authorization=token(roles='ledger_observer')).status_code == 401

def test_missing_client_identity_rejected(client):
    now=int(time.time())
    assert post(client,authorization=token(client_id=None)).status_code == 401

def test_opa_list_response_fails_closed():
    async def malformed(req):return httpx.Response(200,json=[])
    p=Principal(subject='x',issuer=ISS,client_id='test',scopes=['banking:read'],roles=[],account_ids=[1])
    a=OPAAuthorizer(transport=httpx.MockTransport(malformed))
    import asyncio
    with pytest.raises(PolicyUnavailable):
        asyncio.run(a.decide(AuthorizationInput(principal=p,request=ToolRequest(tool='get_account_summary',account_id=1,purpose='audit'))))
