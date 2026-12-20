"""Controlled gateway-to-private-Banking-API adapter; no DB dependency."""
import os
import uuid
from datetime import datetime, timezone
import httpx
from urllib.parse import urlsplit
from pydantic import ValidationError
from contracts.models import AccountInput, HistoryInput, AccountOutput, HistoryOutput, ToolEnvelope

class BackendError(RuntimeError):
    pass

class BankingClient:
    def __init__(self, http_client: httpx.Client | None = None):
        self._client = http_client

    def _request(self, path: str, params: dict | None = None):
        base = os.environ.get("BANK_READ_BASE_URL", "")
        token = os.environ.get("BANK_READ_TOKEN", "")
        u = urlsplit(base)
        if u.username or u.password or u.query or u.fragment or u.path not in ('', '/'):
            raise BackendError("invalid private banking endpoint")
        if not (u.scheme == "https" or (u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost"))):
            raise BackendError("Banking read endpoint must be HTTPS or local loopback")
        if len(token)<32:
            raise BackendError("Banking service authentication not configured")
        trace=str(uuid.uuid4())
        # Never accept endpoint URL/path from MCP input. All paths are internal constants.
        client=self._client or httpx.Client(timeout=3, follow_redirects=False, trust_env=False)
        try:
            response=client.get(base.rstrip('/')+path,params=params,headers={
                "X-Internal-Service-Token":token,"X-Correlation-ID":trace})
            if response.is_redirect:
                raise BackendError("unexpected bank redirect")
            if response.status_code != 200:
                raise BackendError(f"bank read unavailable or denied (status={response.status_code})")
            return response.content,trace
        except (httpx.HTTPError,ValueError) as exc:
            raise BackendError("bank read unavailable") from exc
        finally:
            if self._client is None:
                client.close()

    def get_account(self, account_id: int) -> ToolEnvelope:
        req=AccountInput.model_validate({"account_id":account_id})
        payload,trace=self._request(f"/internal/v1/accounts/{req.account_id}")
        return ToolEnvelope(correlation_id=trace,observed_at=datetime.now(timezone.utc),data=AccountOutput.model_validate_json(payload))

    def get_history(self, account_id:int, limit:int=20, cursor:str|None=None)->ToolEnvelope:
        req=HistoryInput.model_validate({"account_id":account_id,"limit":limit,"cursor":cursor})
        params={"limit":req.limit}
        if req.cursor is not None: params['cursor']=req.cursor
        payload,trace=self._request(f"/internal/v1/accounts/{req.account_id}/transactions",params=params)
        return ToolEnvelope(correlation_id=trace,observed_at=datetime.now(timezone.utc),data=HistoryOutput.model_validate_json(payload))
