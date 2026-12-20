"""Source-specific signed evidence collection from JSONL records.

Uninstrumented logs are stored in a quarantine manifest, NEVER as verified D1 events.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime,timezone
import hashlib,json
from pydantic import ValidationError
from evidence.contracts import RawEvent,Source
from evidence.pipeline import assemble,Manifest,canonical
from evidence.provenance import SignedEnvelope,ProvenanceReceipt,TrustRegistry

@dataclass(frozen=True)
class IntakeResult:
    manifests: tuple[Manifest,...]
    receipts: tuple[ProvenanceReceipt,...]
    quarantine: tuple[dict,...]

def ingest_lines(lines:list[tuple[str,str,str]], registry:TrustRegistry, *, transport:str='local_file') -> IntakeResult:
    # Entries: (trusted configured source, locator, log message). Do not trust message source.
    groups:dict[tuple[str,str],list[RawEvent]]={}
    receipts=[]; quarantine=[]; seen=set()
    for configured_source,locator,line in lines:
        try:
            expected=Source(configured_source)
            # Nested signed JSON format is deliberately mandatory for source-authenticated events.
            env=SignedEnvelope.model_validate_json(line)
            if env.source!=expected: raise ValueError('configured-source mismatch')
            event,receipt=registry.verify(env,transport=transport,locator=locator)
            if event.event_id in seen: raise ValueError('duplicate event ID across collection')
            seen.add(event.event_id)
            groups.setdefault((str(event.incident_id),str(event.correlation_id)),[]).append(event)
            receipts.append(receipt)
        except (ValueError,ValidationError,TypeError,KeyError) as exc:
            # Do not store raw log body in quarantine; it may contain secrets or financial data.
            digest=hashlib.sha256(line.encode('utf-8')).hexdigest()
            quarantine.append({'configured_source':configured_source,'locator':locator[:240],
                               'raw_sha256':digest,'reason':exc.__class__.__name__,
                               'source_verified':False})
    manifests=tuple(assemble(events) for _,events in sorted(groups.items()))
    return IntakeResult(manifests,tuple(receipts),tuple(quarantine))

def safe_output(result:IntakeResult)->dict:
    return {'schema_version':'1.0',
      'manifests':[m.model_dump(mode='json') for m in result.manifests],
      'receipts':[r.model_dump(mode='json') for r in result.receipts],
      'quarantine':list(result.quarantine),
      'claims':{'signature_verified_count':sum(r.signature_verified for r in result.receipts),
                'cloud_origin_proven':False,'complete_log_delivery_proven':False}}
