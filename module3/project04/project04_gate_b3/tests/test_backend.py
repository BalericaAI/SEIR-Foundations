import pytest
pytest.importorskip("psycopg", reason="PostgreSQL integration dependency unavailable in offline test runtime")
import os
import pytest
from fastapi.testclient import TestClient
from bank_read.app import app
from bank_read.cursor import encode_cursor,decode_cursor
from datetime import datetime,timezone
from uuid import uuid4

client=TestClient(app)

def test_adapter_requires_token(monkeypatch):
    monkeypatch.setenv('BANK_READ_TOKEN','s'*40)
    assert client.get('/internal/v1/accounts/1001').status_code==403
    assert client.get('/internal/v1/accounts/1001',headers={'X-Internal-Service-Token':'wrong'}).status_code==403

def test_cursor_tamper_and_cross_account(monkeypatch):
    monkeypatch.setenv('CURSOR_SIGNING_KEY','c'*40)
    token=encode_cursor(1001,datetime.now(timezone.utc),uuid4())
    assert decode_cursor(token,1001)
    from fastapi import HTTPException
    with pytest.raises(HTTPException):decode_cursor(token,1002)
    altered=('A' if token[-1]!='A' else 'B') + token[1:]
    with pytest.raises(HTTPException):decode_cursor(altered,1001)

def test_invalid_pagination_rejected_before_db(monkeypatch):
    monkeypatch.setenv('BANK_READ_TOKEN','s'*40)
    res=client.get('/internal/v1/accounts/1001/transactions?limit=51',headers={'X-Internal-Service-Token':'s'*40})
    assert res.status_code==422
