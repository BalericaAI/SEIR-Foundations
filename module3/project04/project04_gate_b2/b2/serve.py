"""B2 localhost demo: run A4 MCP process bound to 127.0.0.1:8001 separately.
B3 will implement deployment, validated TLS and network security groups.
"""
import os
import uvicorn
from b2.identity import JWTVerifier
from b2.policy import OPAAuthorizer
from b2.proxy import create_app


def make_app():
    verifier=JWTVerifier.from_environment()
    return create_app(verifier=verifier,
        authorizer=OPAAuthorizer(os.getenv('OPA_DECISION_URL','http://127.0.0.1:8181/v1/data/seir/mcp/decision')),
        upstream='http://127.0.0.1:8001/mcp')

if __name__=='__main__':
    if os.getenv('B2_LOOPBACK_ONLY')!='yes':
        raise SystemExit('B2_LOOPBACK_ONLY=yes required; B3 handles external ingress')
    uvicorn.run(make_app(),host='127.0.0.1',port=8000,access_log=False)
