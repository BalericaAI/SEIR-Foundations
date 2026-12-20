"""Generate a SYNTHETIC signing environment in temporary memory only.

The trust registry here is invented for the demonstration: origin_verified means
signature verifies against its provided ephemeral key, NOT deployed AWS origin.
"""
import base64,json,sys
from pathlib import Path
# Permit `python scripts/make_demo.py` from the repository root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from evidence.pipeline import load_jsonl
from evidence.provenance import sign_demo

def main():
    dest=Path(sys.argv[1] if len(sys.argv)>1 else 'demo_output');dest.mkdir(parents=True,exist_ok=True)
    records=load_jsonl(Path('fixtures/synthetic_trace.jsonl').read_text())
    keys={source:Ed25519PrivateKey.generate() for source in sorted(set(e.source for e in records),key=lambda s:s.value)}
    config={'keys':[],'log_groups':[]}
    lines={}
    for source,key in keys.items():
        raw=key.public_key().public_bytes(encoding=serialization.Encoding.Raw,format=serialization.PublicFormat.Raw)
        config['keys'].append({'key_id':f'{source.value}.demo-key','source':source.value,
           'public_key_b64':base64.b64encode(raw).decode()})
        config['log_groups'].append({'source':source.value,'log_group':f'/aws/ecs/seir-d2/{source.value}'})
    for event in records:
        env=sign_demo(event,f'{event.source.value}.demo-key',keys[event.source]);lines.setdefault(event.source.value,[]).append(env.model_dump_json())
    for source,items in lines.items():(dest/f'{source}.jsonl').write_text('\n'.join(items)+'\n')
    (dest/'trust.demo.json').write_text(json.dumps(config,indent=2)+'\n')
    (dest/'README.txt').write_text('SYNTHETIC KEYS ONLY. No AWS service provenance. Demo key material destroyed when process exits.\n')
    print(f'Generated {len(records)} synthetic signed fixture records; keys exist only in memory.')
if __name__=='__main__':main()
