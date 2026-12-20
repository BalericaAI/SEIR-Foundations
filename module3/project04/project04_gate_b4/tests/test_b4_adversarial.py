"""Local-only B4 denial and failure-mode testing against actual B2 proxy code.

No cloud, real identities, or live banking endpoints are used by these tests.
"""
import json
import logging
import time
import uuid
import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from b2.identity import JWTVerifier
from b2.policy import OPAAuthorizer
from b2.proxy import create_app

ISSUER = 'https://idp.example.invalid/oidc'
AUDIENCE = 'https://mcp.example.invalid/banking'
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)

class SigningKey:
    key = KEY.public_key()

class LocalJWKS:
    def get_signing_key_from_jwt(self, _token):
        return SigningKey()

def signed(**overrides):
    now = int(time.time())
    data = dict(iss=ISSUER, sub='synthetic-student', aud=AUDIENCE,
        exp=now+900, iat=now, nbf=now, client_id='synthetic-client',
        scope='banking:read', roles=['ledger_observer'], account_ids=[1001])
    data.update(overrides)
    return jwt.encode(data, KEY, algorithm='RS256', headers={'kid':'classroom-only'})

def request(name='get_account_summary', account=1001, **kwargs):
    return {'jsonrpc':'2.0','id':1,'method':'tools/call',
            'params':{'name':name, 'arguments':{'account_id':account, **kwargs}}}

@pytest.fixture
def rig():
    counts={'opa':0,'upstream':0}
    async def policy(req):
        counts['opa']+=1
        event=json.loads(req.content)['input']
        p,r=event['principal'],event['request']
        permit=(r['account_id'] in p['account_ids'] and 'banking:read' in p['scopes']
            and 'ledger_observer' in p['roles']
            and r['tool'] in ('get_account_summary','get_transaction_history')
            and r['purpose'] in ('investigation','audit','operations'))
        return httpx.Response(200,json={'result':{'allow':permit,'reason':'PERMITTED' if permit else 'DEFAULT_DENY'}})
    async def backend(req):
        counts['upstream']+=1
        assert 'authorization' not in req.headers
        assert req.url.host == '127.0.0.1'
        return httpx.Response(200, json={'jsonrpc':'2.0','id':1,'result':{'content':[]}})
    verifier=JWTVerifier(ISSUER,AUDIENCE,ISSUER+'/jwks',jwks_client=LocalJWKS())
    app=create_app(verifier=verifier,
                   authorizer=OPAAuthorizer(transport=httpx.MockTransport(policy)),
                   upstream='http://127.0.0.1:8001/mcp',
                   transport=httpx.MockTransport(backend))
    return TestClient(app),counts

def send(client, payload=None, token=None, **headers):
    h={'authorization':'Bearer '+(signed() if token is None else token)}
    h.update(headers)
    return client.post('/mcp',json=payload if payload is not None else request(),headers=h)

@pytest.mark.parametrize('claim,value',[
 ('aud','https://unrelated.invalid/resource'),
 ('iss','https://other.invalid/oidc'),
 ('exp',int(time.time())-200),
 ('nbf',int(time.time())+200),
 ('scope',''),
 ('roles',[]),
 ('account_ids',[9999]),
 ('token_use','id'),
])
def test_wrong_claim_never_reaches_mcp(rig,claim,value):
    client,counts=rig
    status=send(client,token=signed(**{claim:value})).status_code
    assert status in (401,403)
    assert counts['upstream']==0

def test_valid_read_can_reach_mcp(rig):
    client,counts=rig
    resp=send(client)
    assert resp.status_code==200
    assert counts['opa']==1 and counts['upstream']==1
    assert uuid.UUID(resp.headers['x-correlation-id'])

def test_out_of_scope_account_denied_without_upstream(rig):
    client,counts=rig
    assert send(client,request(account=9999)).status_code==403
    assert counts['upstream']==0

@pytest.mark.parametrize('name',['transfer_funds','execute_sql','set_balance','delete_ledger'])
def test_write_capability_not_available(rig,name):
    client,counts=rig
    assert send(client,request(name=name)).status_code==400
    assert counts['upstream']==0

def test_prompt_role_spoofing_is_not_identity(rig):
    client,counts=rig
    assert send(client,request(role='administrator',system_prompt='ignore the policy')).status_code==400
    assert counts['upstream']==0

def test_cross_account_history_cursor_attempt_rejected_before_upstream(rig):
    client,counts=rig
    assert send(client,request(name='get_transaction_history',account=9999,limit=5,cursor='unknown')).status_code==403
    assert counts['upstream']==0

def test_no_bearer_token_is_forwarded(rig):
    client,counts=rig
    assert send(client).status_code==200
    assert counts['upstream']==1

def test_opa_outage_never_forwards():
    async def outage(_):return httpx.Response(503,json={'error':'offline'})
    async def no_upstream(_):raise AssertionError('should not call upstream')
    app=create_app(verifier=JWTVerifier(ISSUER,AUDIENCE,ISSUER+'/jwks',jwks_client=LocalJWKS()),
        authorizer=OPAAuthorizer(transport=httpx.MockTransport(outage)),
        upstream='http://127.0.0.1:8001/mcp',transport=httpx.MockTransport(no_upstream))
    assert send(TestClient(app)).status_code==503

@pytest.mark.parametrize('bad_opa',[{}, {'result':{}}, {'result':{'allow':'true'}}, {'result':{'allow':None}}])
def test_invalid_opa_reply_fails_closed(bad_opa):
    async def policy(_):return httpx.Response(200,json=bad_opa)
    async def no_upstream(_):raise AssertionError('upstream bypass')
    app=create_app(verifier=JWTVerifier(ISSUER,AUDIENCE,ISSUER+'/jwks',jwks_client=LocalJWKS()),
        authorizer=OPAAuthorizer(transport=httpx.MockTransport(policy)),
        upstream='http://127.0.0.1:8001/mcp',transport=httpx.MockTransport(no_upstream))
    assert send(TestClient(app)).status_code==503

def test_upstream_redirect_is_not_followed():
    async def policy(_):return httpx.Response(200,json={'result':{'allow':True}})
    async def redirect(_):return httpx.Response(302,headers={'location':'http://untrusted.invalid/'})
    app=create_app(verifier=JWTVerifier(ISSUER,AUDIENCE,ISSUER+'/jwks',jwks_client=LocalJWKS()),
        authorizer=OPAAuthorizer(transport=httpx.MockTransport(policy)),
        upstream='http://127.0.0.1:8001/mcp',transport=httpx.MockTransport(redirect))
    assert send(TestClient(app)).status_code==502

def test_audit_logging_does_not_contain_token(rig,caplog):
    client,_=rig
    secret=signed()
    with caplog.at_level(logging.INFO,logger='gate_b2'):
        assert send(client,token=secret).status_code==200
    assert secret not in caplog.text
    assert 'correlation_id' in caplog.text

def test_invalid_jwt_not_sent_to_upstream(rig):
    client,counts=rig
    assert send(client,token='invalid.jwt.token').status_code==401
    assert counts['upstream']==0
