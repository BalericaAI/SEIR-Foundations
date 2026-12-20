from pathlib import Path
import yaml

ROOT=Path(__file__).resolve().parents[1]

class CFLoader(yaml.SafeLoader):
    pass
for tag in ['!Ref','!GetAtt','!Sub']:
    CFLoader.add_constructor(tag,lambda loader,node:loader.construct_scalar(node) if isinstance(node,yaml.ScalarNode) else loader.construct_sequence(node))

def stack():
    return yaml.load((ROOT/'infra/b3.yaml').read_text(), Loader=CFLoader)['Resources']

def test_no_public_alb_or_public_ip():
    r=stack()
    assert not any(v['Type'] == 'AWS::ElasticLoadBalancingV2::LoadBalancer' for v in r.values())
    for n in ('GatewayService','BankService'):
        assert r[n]['Properties']['NetworkConfiguration']['AwsvpcConfiguration']['AssignPublicIp']=='DISABLED'

def test_network_ingress_only_proxy_and_adapter():
    r=stack()
    ports={n:v['Properties']['FromPort'] for n,v in r.items() if v['Type']=='AWS::EC2::SecurityGroupIngress'}
    assert ports['IngressProxy']==8000
    assert ports['IngressBank']==8765
    assert ports['IngressDB']==5432
    assert 8001 not in ports.values() and 8181 not in ports.values()

def test_gateway_does_not_get_db_secret():
    r=stack()
    task=r['GatewayTask']['Properties']['ContainerDefinitions'][0]
    names={x['Name'] for x in task['Secrets']}
    assert 'DB_READ_PASSWORD' not in names
    assert 'BANK_READ_TOKEN' in names
    assert 'BANK_READ_CA_PEM' in names
    assert 'MCP_TLS_CERT_PEM' in names

def test_opa_local_sidecar():
    r=stack()
    task=r['GatewayTask']['Properties']['ContainerDefinitions']
    assert {x['Name'] for x in task} == {'proxy-mcp','opa'}
    assert task[0]['PortMappings'][0]['ContainerPort']==8000
    assert 'PortMappings' not in task[1]

def test_no_credential_in_smoke():
    r=stack()
    container=r['SmokeTask']['Properties']['ContainerDefinitions'][0]
    assert [x['Name'] for x in container['Secrets']] == ['BANK_READ_CA_PEM']

def test_bank_uses_tls_and_reader_secret():
    r=stack()
    env={x['Name'] for x in r['BankTask']['Properties']['ContainerDefinitions'][0]['Secrets']}
    assert {'DB_READ_PASSWORD','BANK_TLS_KEY_PEM','BANK_TLS_CERT_PEM','BANK_READ_TOKEN'} <= env

def test_legacy_cutover_is_required():
    assert 'ACK_RETIRE_A4_MCP' in (ROOT/'scripts/retire_legacy_a4.sh').read_text()
    assert 'BLOCKER' in (ROOT/'scripts/verify.sh').read_text()
