"""Gate B2 OAuth resource-server proxy for a *stateless* MCP Streamable HTTP endpoint.

The upstream MCP process MUST bind loopback only, or be reachable only from this
proxy's security group. Otherwise clients can bypass enforcement completely.

This bridge supports single JSON-RPC requests (not batches) and buffered JSON/SSE
responses up to 2 MiB, suitable for two bounded, read-only student tools.
"""
from __future__ import annotations
import json
import logging
import os
import time
import uuid
from urllib.parse import urlsplit
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import httpx
from pydantic import ValidationError
from b2.identity import JWTVerifier, AuthenticationFailed
from b2.policy import OPAAuthorizer, PolicyUnavailable
from b2.contracts import AuthorizationInput, ToolRequest

LOG = logging.getLogger('gate_b2')
ALLOWED_METHODS = {'initialize', 'notifications/initialized','ping','tools/list','tools/call'}
MAX_REQUEST = 65536
MAX_RESPONSE = 2 * 1024 * 1024


def create_app(*, verifier: JWTVerifier, authorizer: OPAAuthorizer, upstream: str,
               transport: httpx.AsyncBaseTransport | None = None):
    u = urlsplit(upstream)
    if u.scheme != 'http' or u.hostname not in ('127.0.0.1', 'localhost') or u.username or u.password or u.query or u.fragment or u.path not in ('/mcp','/mcp/'):
        raise ValueError('Upstream MUST be a loopback MCP URL on /mcp')
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get('/health')
    async def health():
        return {'status':'alive'}  # no sensitive readiness or discovery on probe

    @app.get('/.well-known/oauth-protected-resource')
    async def metadata():
        # This must be served on the actual externally advertised HTTPS resource in B3.
        return {'resource': verifier.audience,
                'authorization_servers':[verifier.issuer],
                'bearer_methods_supported':['header'],
                'scopes_supported':['banking:read']}

    @app.api_route('/mcp', methods=['POST','GET','DELETE'])
    async def protected_mcp(request: Request):
        start = time.monotonic()
        correlation = str(uuid.uuid4())
        outcome = 'deny'
        reason = 'UNAUTHORIZED'
        method = ''
        principal = None
        try:
            auth = request.headers.get('authorization','')
            if not auth.startswith('Bearer ') or not auth[7:].strip() or ',' in auth:
                return JSONResponse({'error':'unauthorized'},status_code=401,headers={'WWW-Authenticate':'Bearer realm="seir-mcp"'})
            try:
                principal = verifier.verify(auth[7:].strip())
            except AuthenticationFailed:
                return JSONResponse({'error':'unauthorized'},status_code=401,headers={'WWW-Authenticate':'Bearer error="invalid_token"'})
            if request.method != 'POST':
                # This first implementation deliberately supports stateless POST only.
                reason='METHOD_NOT_SUPPORTED'
                return JSONResponse({'error':'unsupported_method'},status_code=405)
            raw = await request.body()
            if not raw or len(raw)>MAX_REQUEST:
                reason='INVALID_INPUT'
                return JSONResponse({'error':'invalid_request'},status_code=400)
            try:
                body = json.loads(raw)
                if type(body) is not dict or body.get('jsonrpc') != '2.0':
                    raise ValueError('bad JSON-RPC object')
                method = body.get('method')
                if method not in ALLOWED_METHODS:
                    reason='UNSUPPORTED_TOOL'
                    return JSONResponse({'error':'method_not_allowed'},status_code=403)
                if method == 'tools/call':
                    params=body.get('params')
                    if type(params) is not dict or type(params.get('arguments')) is not dict:
                        raise ValueError('invalid tools/call')
                    args = params['arguments']
                    # Purpose is internal policy context, never a free-text role declaration.
                    purpose = args.get('purpose', 'investigation')
                    validated = ToolRequest.model_validate({'tool':params.get('name'),
                        'account_id':args.get('account_id'), 'limit':args.get('limit'),
                        'cursor':args.get('cursor'), 'purpose':purpose})
                    # Reject extraneous inputs even if the underlying MCP SDK ignores them.
                    allowed_keys={'account_id','purpose'} | ({'limit','cursor'} if validated.tool=='get_transaction_history' else set())
                    if set(args) - allowed_keys:
                        raise ValueError('extra tool arguments')
                    if validated.tool=='get_account_summary' and (validated.limit is not None or validated.cursor is not None):
                        raise ValueError('unexpected pagination')
                    payload=AuthorizationInput(principal=principal,request=validated)
                    try:
                        allowed=await authorizer.decide(payload)
                    except PolicyUnavailable:
                        reason='POLICY_UNAVAILABLE'
                        return JSONResponse({'error':'authorization_unavailable'},status_code=503)
                    if not allowed:
                        reason='POLICY_DENY'
                        return JSONResponse({'error':'forbidden'},status_code=403)
                    # Gateway tool definitions do not accept 'purpose'; policy uses it only.
                    # Strip it before forwarding. The private MCP server has only read tools.
                    safe = dict(body)
                    safe_params = dict(params)
                    safe_params['arguments'] = {k:v for k,v in args.items() if k!='purpose'}
                    safe['params'] = safe_params
                    raw = json.dumps(safe,separators=(',',':')).encode()
                elif method == 'tools/list' and 'banking:read' not in principal.scopes:
                    reason='SCOPE_DENY'
                    return JSONResponse({'error':'forbidden'},status_code=403)
            except (ValueError, ValidationError, TypeError):
                reason='INVALID_INPUT'
                return JSONResponse({'error':'invalid_request'},status_code=400)
            # Fixed loopback upstream; user cannot choose URL, headers or SQL.
            forward_headers={'content-type':'application/json',
                             'accept':request.headers.get('accept','application/json, text/event-stream'),
                             'mcp-protocol-version':request.headers.get('mcp-protocol-version','2025-06-18'),
                             'x-correlation-id':correlation}
            try:
                async with httpx.AsyncClient(timeout=10, transport=transport, follow_redirects=False,trust_env=False) as client:
                    upstream_response = await client.post(upstream,content=raw,headers=forward_headers)
                if len(upstream_response.content)>MAX_RESPONSE or upstream_response.is_redirect:
                    reason='UPSTREAM_FAILURE'
                    return JSONResponse({'error':'upstream_unavailable'},status_code=502)
                ctype=upstream_response.headers.get('content-type','application/json').split(';')[0]
                if ctype not in ('application/json','text/event-stream'):
                    reason='UPSTREAM_FAILURE'
                    return JSONResponse({'error':'upstream_unavailable'},status_code=502)
                reason='OK' if upstream_response.status_code<400 else 'UPSTREAM_FAILURE'
                outcome='allow' if reason=='OK' else 'error'
                # Do not pass upstream Set-Cookie or server-internal headers.
                return Response(content=upstream_response.content,
                                status_code=upstream_response.status_code,
                                headers={'X-Correlation-ID':correlation},media_type=ctype)
            except httpx.HTTPError:
                reason='UPSTREAM_FAILURE'
                return JSONResponse({'error':'upstream_unavailable'},status_code=502)
        finally:
            LOG.info(json.dumps({'component':'mcp_auth_proxy','correlation_id':correlation,
               'subject_present':principal is not None,'method':method or 'unknown',
               'outcome':outcome,'reason_code':reason,
               'duration_ms':round((time.monotonic()-start)*1000)}))

    return app
