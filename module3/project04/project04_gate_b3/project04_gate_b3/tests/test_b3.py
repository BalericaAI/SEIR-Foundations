from pathlib import Path
import ast
import pytest

ROOT = Path(__file__).resolve().parents[1]

def test_gateway_process_bindings():
    s=(ROOT/'b3/serve_mcp_private.py').read_text()
    assert 'host="127.0.0.1"' in s and 'port=8001' in s
    p=(ROOT/'b3/serve_proxy.py').read_text()
    assert 'host="0.0.0.0"' in p and 'port=8000' in p

def test_bank_tls_required():
    from b3.serve_bank_tls import main
    import os
    old=os.environ.get('B3_PRIVATE_ONLY')
    os.environ['B3_PRIVATE_ONLY']='yes'
    try:
        with pytest.raises(SystemExit,match='TLS identity missing'): main()
    finally:
        if old is None:os.environ.pop('B3_PRIVATE_ONLY',None)
        else:os.environ['B3_PRIVATE_ONLY']=old

def test_client_https_uses_ca_validation():
    s=(ROOT/'gateway/backend.py').read_text()
    assert 'ssl.create_default_context(cadata=ca_pem)' in s
    assert 'trust_env=False' in s
    assert 'follow_redirects=False' in s

def test_opa_listens_loopback():
    s=(ROOT/'Dockerfile.opa').read_text()
    assert '127.0.0.1:8181' in s

def test_contract_no_money_tools():
    s=(ROOT/'gateway/server.py').read_text()
    assert '@mcp.tool()' in s
    assert 'transfer_funds' not in s and 'execute_sql' not in s
