"""Verify a signed JWT access token against a pinned issuer and remote JWKS.

Gate B2 assumes the configured issuer issues JWT access tokens with documented
claims. Providers issuing opaque tokens require introspection, not this verifier.
"""
from __future__ import annotations
import os
from urllib.parse import urlsplit
import jwt
from pydantic import ValidationError
from jwt import PyJWKClient, InvalidTokenError
from b2.contracts import Principal

class AuthenticationFailed(Exception):
    pass

class JWTVerifier:
    def __init__(self, issuer: str, audience: str, jwks_url: str, *, jwks_client=None):
        a, j = urlsplit(issuer), urlsplit(jwks_url)
        if a.scheme != 'https' or not a.netloc or a.query or a.fragment:
            raise ValueError('Issuer must be an HTTPS URL')
        if j.scheme != 'https' or not j.netloc or j.query or j.fragment:
            raise ValueError('JWKS URL must be an HTTPS URL')
        # Prevent accidentally using an attacker-controlled JWKS endpoint.
        if a.netloc != j.netloc:
            raise ValueError('JWKS must share issuer origin; explicit exceptions require review')
        if not audience or len(audience) < 8:
            raise ValueError('Dedicated MCP audience required')
        self.issuer, self.audience = issuer.rstrip('/'), audience
        self.client = jwks_client or PyJWKClient(jwks_url, cache_jwk_set=True, lifespan=300, timeout=3)

    @classmethod
    def from_environment(cls):
        keys = ('MCP_ISSUER', 'MCP_AUDIENCE', 'MCP_JWKS_URL')
        if any(not os.environ.get(k) for k in keys):
            raise ValueError('Missing MCP_ISSUER, MCP_AUDIENCE or MCP_JWKS_URL')
        return cls(*(os.environ[k] for k in keys))

    def verify(self, token: str) -> Principal:
        if not isinstance(token, str) or len(token) > 8192 or token.count('.') != 2:
            raise AuthenticationFailed('invalid_token')
        try:
            key = self.client.get_signing_key_from_jwt(token)
            claims = jwt.decode(token, key.key, algorithms=['RS256'], audience=self.audience,
                                issuer=self.issuer, options={'require': ['iss','sub','aud','exp','iat','nbf']}, leeway=30)
            if claims.get('token_use') == 'id':
                raise AuthenticationFailed('id_token_not_allowed')
            if not isinstance(claims.get('scope',''), str):
                raise AuthenticationFailed('invalid_scope')
            scopes = claims.get('scope','').split()
            roles = claims.get('roles',[])
            accounts = claims.get('account_ids',[])
            if not isinstance(roles,list) or any(not isinstance(x,str) for x in roles):
                raise AuthenticationFailed('invalid_roles')
            if not isinstance(accounts,list) or any(type(x) is not int or x <= 0 for x in accounts):
                raise AuthenticationFailed('invalid_accounts')
            if not (claims.get('client_id') or claims.get('azp')):
                raise AuthenticationFailed('missing_client_identity')
            return Principal.model_validate({'subject':claims['sub'], 'issuer':claims['iss'],
                'client_id':claims.get('client_id') or claims.get('azp'),
                'scopes':scopes, 'roles':roles, 'account_ids':accounts})
        except (InvalidTokenError, jwt.PyJWKClientError, ValidationError, ValueError, KeyError, TypeError, jwt.DecodeError) as exc:
            raise AuthenticationFailed('invalid_token') from None
