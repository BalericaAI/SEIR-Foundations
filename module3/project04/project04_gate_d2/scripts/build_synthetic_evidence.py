"""Synthetic educational sample; NOT AWS evidence.
Runs 6 per-source ephemeral keys, collector verification and D1 chained manifest.
"""
import base64,json,sys
from pathlib import Path
# Permit `python scripts/build_synthetic_evidence.py` from the repository root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from evidence.pipeline import load_jsonl,verify
from evidence.provenance import sign_demo,TrustRegistry
from collectors.ingest import ingest_lines,safe_output

def main():
    events=load_jsonl(Path('fixtures/synthetic_trace.jsonl').read_text())
    keys={source:Ed25519PrivateKey.generate() for source in set(e.source for e in events)}
    records=[];lines=[]
    for source,key in keys.items():
        pub=key.public_key().public_bytes(encoding=serialization.Encoding.Raw,format=serialization.PublicFormat.Raw)
        records.append({'source':source.value,'key_id':f'{source.value}.synthetic',
                        'public_key_b64':base64.b64encode(pub).decode()})
    for event in events:
        env=sign_demo(event,f'{event.source.value}.synthetic',keys[event.source])
        lines.append((event.source.value,f'synthetic/{event.source.value}',env.model_dump_json()))
    result=ingest_lines(lines,TrustRegistry.from_config({'keys':records}),transport='fixture')
    assert len(result.receipts)==6 and not result.quarantine and len(result.manifests)==1
    assert verify(result.manifests[0])
    out=safe_output(result)
    out['demonstration']='SYNTHETIC ONLY: keys generated in memory, not enrolled AWS service identities'
    out['claims']['deployed_issuer_or_service_identity_proven']=False
    path=Path('evidence_output/d2-synthetic-collection.json')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(f'Wrote {path}, {len(result.receipts)} synthetic source signatures verified')
if __name__=='__main__':main()
