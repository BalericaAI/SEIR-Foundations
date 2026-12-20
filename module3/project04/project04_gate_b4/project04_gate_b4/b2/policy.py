"""OPA remote decision point: fail closed for all errors or malformed responses."""
from __future__ import annotations
import httpx
from b2.contracts import AuthorizationInput

class PolicyUnavailable(Exception):
    pass

class OPAAuthorizer:
    def __init__(self, url: str='http://127.0.0.1:8181/v1/data/seir/mcp/decision', transport=None):
        if not (url.startswith('http://127.0.0.1:') or url.startswith('http://localhost:')
                or url.startswith('https://')):
            raise ValueError('OPA must be local loopback or HTTPS; no plaintext remote policy calls')
        self.url, self.transport = url, transport

    async def decide(self, data: AuthorizationInput) -> bool:
        try:
            async with httpx.AsyncClient(timeout=2, follow_redirects=False, trust_env=False,
                                         transport=self.transport) as client:
                response = await client.post(self.url, json={'input': data.model_dump(mode='json')})
            if response.status_code != 200:
                raise PolicyUnavailable('policy_unavailable')
            document = response.json()
            if type(document) is not dict:
                raise PolicyUnavailable('policy_invalid_response')
            result = document.get('result')
            # OPA undefined decisions must DENY, never fall back to ALLOW.
            if type(result) is not dict or type(result.get('allow')) is not bool:
                raise PolicyUnavailable('policy_undefined')
            return result['allow'] is True
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            raise PolicyUnavailable('policy_unavailable') from None
