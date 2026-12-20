"""Fixed-route private banking client with correlation and safe denial events."""
import os
import ssl
import time
from datetime import datetime, timezone
from urllib.parse import urlsplit
import uuid
import httpx
from pydantic import ValidationError
from contracts.models import AccountInput, HistoryInput, AccountOutput, HistoryOutput, ToolEnvelope
from contracts.audit import AuditEvent, emit, new_id

class BackendError(RuntimeError):
    """Safe public error; never includes URLs, tokens or upstream response bodies."""
    def __init__(self, reason: str, correlation_id: uuid.UUID):
        self.reason = reason
        self.correlation_id = correlation_id
        super().__init__(f"bank read request failed [{reason}] (correlation_id={correlation_id})")

class BankingClient:
    def __init__(self, http_client: httpx.Client | None = None):
        self._client = http_client

    def _request(self, operation: str, path: str, params: dict | None = None, correlation_id: uuid.UUID | None = None):
        cid = correlation_id or new_id()
        begin = time.monotonic()
        status = 503
        reason = "DEPENDENCY_UNAVAILABLE"
        client = None
        own_client = False
        try:
            base = os.getenv("BANK_READ_BASE_URL", "")
            token = os.getenv("BANK_READ_TOKEN", "")
            u = urlsplit(base)
            if (u.username or u.password or u.query or u.fragment or u.path not in ("", "/")
                or not u.hostname or
                not (u.scheme == "https" or (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1")) or (u.scheme == "http" and u.hostname == "bank-read.seir.internal" and os.getenv("BANK_READ_ALLOW_INTERNAL_HTTP") == "yes"))):
                reason = "INVALID_CONFIGURATION"
                raise BackendError(reason, cid)
            if len(token) < 32:
                reason = "INVALID_CONFIGURATION"
                raise BackendError(reason, cid)
            ca_pem = os.environ.get("BANK_READ_CA_PEM", "")
            if u.scheme == "https" and self._client is None:
                if "BEGIN CERTIFICATE" not in ca_pem:
                    reason = "INVALID_CONFIGURATION"
                    raise BackendError(reason, cid)
                tls_context = ssl.create_default_context(cadata=ca_pem)
            else:
                tls_context = True
            client = self._client or httpx.Client(timeout=3, follow_redirects=False, trust_env=False, verify=tls_context)
            own_client = self._client is None
            response = client.get(base.rstrip("/") + path, params=params, headers={
                "X-Internal-Service-Token": token, "X-Correlation-ID": str(cid)})
            status = response.status_code
            if status == 200:
                echoed = response.headers.get("X-Correlation-ID")
                if echoed and echoed.lower() != str(cid):
                    reason = "DEPENDENCY_UNAVAILABLE"
                    raise BackendError(reason, cid)
                reason = "OK"
                return response.content, cid
            if status in (401, 403): reason = "UNAUTHORIZED"
            elif status == 404: reason = "NOT_FOUND"
            elif status == 422: reason = "INVALID_INPUT"
            else: reason = "DEPENDENCY_UNAVAILABLE"
            # Redirects are never followed and are not treated as valid data.
            raise BackendError(reason, cid)
        except BackendError:
            raise
        except (httpx.HTTPError, ValueError, OverflowError) as exc:
            reason = "DEPENDENCY_UNAVAILABLE"
            raise BackendError(reason, cid) from None
        finally:
            if own_client and client is not None: client.close()
            if reason != "OK":
                emit(AuditEvent(correlation_id=cid, component="mcp_gateway", operation=operation,
                                outcome="deny" if reason in ("UNAUTHORIZED", "INVALID_INPUT", "NOT_FOUND") else "error",
                                reason_code=reason, status_code=status,
                                duration_ms=max(0, round((time.monotonic()-begin)*1000))))

    def get_account(self, account_id: int) -> ToolEnvelope:
        cid = new_id()
        try:
            req = AccountInput.model_validate({"account_id":account_id})
        except ValidationError:
            emit(AuditEvent(correlation_id=cid, component="mcp_gateway", operation="get_account_summary",
                            outcome="deny", reason_code="INVALID_INPUT", status_code=422, duration_ms=0))
            raise BackendError("INVALID_INPUT", cid) from None
        payload, cid = self._request("get_account_summary", f"/internal/v1/accounts/{req.account_id}", correlation_id=cid)
        try:
            data = AccountOutput.model_validate_json(payload)
        except ValidationError:
            emit(AuditEvent(correlation_id=cid, component="mcp_gateway", operation="get_account_summary",
                            outcome="error", reason_code="DEPENDENCY_UNAVAILABLE", status_code=502, duration_ms=0))
            raise BackendError("DEPENDENCY_UNAVAILABLE", cid) from None
        emit(AuditEvent(correlation_id=cid, component="mcp_gateway", operation="get_account_summary",
                        outcome="allow", reason_code="OK", status_code=200, duration_ms=0))
        return ToolEnvelope(correlation_id=str(cid),observed_at=datetime.now(timezone.utc),data=data)

    def get_history(self, account_id: int, limit: int = 20, cursor: str | None = None) -> ToolEnvelope:
        cid = new_id()
        try:
            req = HistoryInput.model_validate({"account_id":account_id,"limit":limit,"cursor":cursor})
        except ValidationError:
            emit(AuditEvent(correlation_id=cid, component="mcp_gateway", operation="get_transaction_history",
                            outcome="deny", reason_code="INVALID_INPUT", status_code=422, duration_ms=0))
            raise BackendError("INVALID_INPUT", cid) from None
        params = {"limit":req.limit}
        if req.cursor is not None: params["cursor"] = req.cursor
        payload, cid = self._request("get_transaction_history",f"/internal/v1/accounts/{req.account_id}/transactions",params,cid)
        try:
            data = HistoryOutput.model_validate_json(payload)
        except ValidationError:
            emit(AuditEvent(correlation_id=cid, component="mcp_gateway", operation="get_transaction_history",
                            outcome="error", reason_code="DEPENDENCY_UNAVAILABLE", status_code=502, duration_ms=0))
            raise BackendError("DEPENDENCY_UNAVAILABLE", cid) from None
        emit(AuditEvent(correlation_id=cid, component="mcp_gateway", operation="get_transaction_history",
                        outcome="allow", reason_code="OK", status_code=200, duration_ms=0))
        return ToolEnvelope(correlation_id=str(cid),observed_at=datetime.now(timezone.utc),data=data)
