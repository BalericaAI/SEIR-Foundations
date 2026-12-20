import os
import httpx
import pytest
from gateway.backend import BankingClient,BackendError

def test_account_read_adapter(monkeypatch):
    monkeypatch.setenv('BANK_READ_BASE_URL','http://127.0.0.1:8765')
    monkeypatch.setenv('BANK_READ_TOKEN','t'*40)
    def handler(req):
        assert req.url.path=='/internal/v1/accounts/1001'
        assert req.headers['x-internal-service-token']=='t'*40
        return httpx.Response(200,json={'account_id':1001,'display_name':'Synthetic Checking','currency':'USD','balance':'1000.00'})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result=BankingClient(client).get_account(1001)
    assert result.data.balance=='1000.00'
    assert result.correlation_id

def test_gateway_has_no_transfer_route(monkeypatch):
    monkeypatch.setenv('BANK_READ_BASE_URL','http://127.0.0.1:8765')
    monkeypatch.setenv('BANK_READ_TOKEN','t'*40)
    def handler(req):
        assert req.method=='GET'
        assert not req.url.path.startswith('/v1/transfers')
        return httpx.Response(403)
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(BackendError):BankingClient(client).get_account(1001)

def test_non_tls_remote_endpoint_denied(monkeypatch):
    monkeypatch.setenv('BANK_READ_BASE_URL','http://10.0.1.10:8000')
    monkeypatch.setenv('BANK_READ_TOKEN','t'*40)
    with pytest.raises(BackendError): BankingClient().get_account(1001)
