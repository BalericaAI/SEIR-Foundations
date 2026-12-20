import json
import logging
from uuid import UUID
import pytest
import httpx
from fastapi.testclient import TestClient
from contracts.audit import AuditEvent, parse_id
from gateway.backend import BankingClient, BackendError

def test_audit_schema_forbids_secret_fields():
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        AuditEvent(correlation_id=UUID("12345678-1234-4234-9234-123456789abc"),
             component="mcp_gateway",operation="get_account_summary",outcome="allow",
             reason_code="OK",status_code=200,duration_ms=1,token="secret")

def test_uuid_header_validation():
    assert parse_id("12345678-1234-4234-9234-123456789abc")
    assert parse_id("something\nanything") is None
    assert parse_id("not-a-uuid") is None

def test_audit_correlation_and_no_token_leak(monkeypatch, caplog):
    monkeypatch.setenv("BANK_READ_BASE_URL","http://127.0.0.1:8765")
    monkeypatch.setenv("BANK_READ_TOKEN","supersecret"*5)
    def handler(request):
        assert UUID(request.headers["x-correlation-id"])
        return httpx.Response(200,json={"account_id":1001,"display_name":"Synthetic","currency":"USD","balance":"500.00"},
                              headers={"X-Correlation-ID":request.headers["X-Correlation-ID"]})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client, caplog.at_level(logging.INFO, logger="seir.security.audit"):
        result = BankingClient(client).get_account(1001)
    assert UUID(result.correlation_id)
    events=[json.loads(x.message) for x in caplog.records if x.name=="seir.security.audit"]
    assert events[-1]["correlation_id"] == result.correlation_id
    assert events[-1]["outcome"] == "allow"
    assert "supersecret" not in caplog.text
    assert "500.00" not in caplog.text

def test_gateway_denial_is_sanitized(monkeypatch, caplog):
    monkeypatch.setenv("BANK_READ_BASE_URL","http://127.0.0.1:8765")
    monkeypatch.setenv("BANK_READ_TOKEN","s"*40)
    with httpx.Client(transport=httpx.MockTransport(lambda req:httpx.Response(403,text="SECRET_BLOB"))) as c, caplog.at_level(logging.INFO, logger="seir.security.audit"):
        with pytest.raises(BackendError) as e: BankingClient(c).get_account(1001)
    assert e.value.reason == "UNAUTHORIZED"
    assert "SECRET_BLOB" not in str(e.value)
    assert "SECRET_BLOB" not in caplog.text

def test_input_denied_without_backend_call(monkeypatch):
    monkeypatch.setenv("BANK_READ_BASE_URL","http://127.0.0.1:8765")
    monkeypatch.setenv("BANK_READ_TOKEN","s"*40)
    with httpx.Client(transport=httpx.MockTransport(lambda req: pytest.fail("backend should not be called"))) as c:
        with pytest.raises(BackendError) as e: BankingClient(c).get_account("1001")
    assert e.value.reason == "INVALID_INPUT"

def test_adapter_correlation_and_anonymous_header_ignored(monkeypatch, caplog):
    # Importing the adapter requires psycopg in the student's fully provisioned env.
    pytest.importorskip("psycopg")
    from bank_read.app import app
    monkeypatch.setenv("BANK_READ_TOKEN","t"*40)
    bad="12345678-1234-4234-9234-123456789abc"
    with TestClient(app) as client, caplog.at_level(logging.INFO, logger="seir.security.audit"):
        r=client.get("/internal/v1/accounts/1001",headers={"X-Correlation-ID":bad})
    assert r.status_code==403
    assert r.headers["X-Correlation-ID"] != bad
    assert "t"*40 not in caplog.text

def test_adapter_propagates_authenticated_id(monkeypatch):
    pytest.importorskip("psycopg")
    from bank_read.app import app
    monkeypatch.setenv("BANK_READ_TOKEN","t"*40)
    bad="12345678-1234-4234-9234-123456789abc"
    with TestClient(app) as client:
        r=client.get("/internal/v1/accounts/1001",headers={"X-Correlation-ID":bad,"X-Internal-Service-Token":"t"*40})
    assert r.headers["X-Correlation-ID"] == bad
