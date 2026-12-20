"""A4 offline security/deployment checks (no AWS credentials required)."""
from pathlib import Path
import os
import httpx
import pytest
from gateway.backend import BankingClient, BackendError

ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture(autouse=True)
def isolate(monkeypatch):
    monkeypatch.setenv('BANK_READ_TOKEN', 'a' * 40)
    monkeypatch.delenv('BANK_READ_ALLOW_INTERNAL_HTTP', raising=False)


def test_private_http_must_be_explicit(monkeypatch):
    monkeypatch.setenv('BANK_READ_BASE_URL', 'http://bank-read.seir.internal:8765')
    with pytest.raises(BackendError) as e:
        BankingClient().get_account(1001)
    assert e.value.reason == 'INVALID_CONFIGURATION'


def test_private_http_host_must_match_exactly(monkeypatch):
    monkeypatch.setenv('BANK_READ_ALLOW_INTERNAL_HTTP', 'yes')
    monkeypatch.setenv('BANK_READ_BASE_URL', 'http://evil.seir.internal:8765')
    with pytest.raises(BackendError) as e:
        BankingClient().get_account(1001)
    assert e.value.reason == 'INVALID_CONFIGURATION'


def test_private_http_host_allowlisted(monkeypatch):
    monkeypatch.setenv('BANK_READ_ALLOW_INTERNAL_HTTP', 'yes')
    monkeypatch.setenv('BANK_READ_BASE_URL', 'http://bank-read.seir.internal:8765')
    def handler(req):
        assert req.url.host == 'bank-read.seir.internal'
        assert req.headers.get('x-internal-service-token') == 'a' * 40
        return httpx.Response(503)
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(BackendError) as e:
            BankingClient(http_client=client).get_account(1001)
    assert e.value.reason == 'DEPENDENCY_UNAVAILABLE'


def test_no_public_alb_or_ingress_in_a4_template():
    template = (ROOT / 'infra' / 'a4.yaml').read_text()
    assert 'AWS::ElasticLoadBalancingV2::LoadBalancer' not in template
    assert 'AssignPublicIp: DISABLED' in template
    assert 'SourceSecurityGroupId: !Ref SmokeSG' in template
    assert 'SourceSecurityGroupId: !Ref McpSG' in template
    assert 'SourceSecurityGroupId: !Ref BankSG' in template


def test_no_read_credentials_in_gateway_task():
    template = (ROOT / 'infra' / 'a4.yaml').read_text()
    section = template.split('  McpTask:\n', 1)[1].split('  BankTask:\n', 1)[0]
    assert 'DB_READ_PASSWORD' not in section
    assert 'DB_ADMIN_PASSWORD' not in section
    assert 'BANK_READ_TOKEN' in section


def test_private_only_boot_guard():
    assert 'A4_PRIVATE_ONLY' in (ROOT / 'deployment' / 'serve_mcp.py').read_text()
    assert 'A4_PRIVATE_ONLY' in (ROOT / 'deployment' / 'serve_bank.py').read_text()
