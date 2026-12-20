"""Deterministic normalize/correlate/hash-chain pipeline. Synthetic evidence only."""
import hashlib
import json
import re
from datetime import datetime, timezone
from uuid import UUID
from .contracts import RawEvent, Manifest, EvidenceRecord

ZERO = '0' * 64
# Do not store raw bearer tokens, credentials, account balance or private keys.
SENSITIVE = re.compile(r'(?i)(bearer\s+[A-Za-z0-9._~+/-]+|(?:password|secret|api[_-]?key|access[_-]?token|balance[_-]?cents)\s*[:=]\s*[^\s,;]+|-----BEGIN\s+(?:RSA\s+)?PRIVATE\s+KEY-----)')

def redact(s: str) -> str:
    return SENSITIVE.sub('[REDACTED]', s)

def canonical(data: dict) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode('utf-8')

def decode_line(line: str) -> RawEvent:
    # JSON validation parses UUID and ISO timestamps before strict field checks.
    obj = RawEvent.model_validate_json(line)
    safe = obj.model_copy(update={'summary': redact(obj.summary)})
    return RawEvent.model_validate(safe.model_dump())

def hash_step(prev: str, seq: int, event: RawEvent) -> str:
    payload = {'sequence': seq, 'event': event.model_dump(mode='json'), 'previous_sha256': prev}
    return hashlib.sha256(canonical(payload)).hexdigest()

def assemble(events: list[RawEvent], *, now: datetime | None = None) -> Manifest:
    if not events:
        raise ValueError('no events: empty evidence is never complete')
    ids = {(e.incident_id, e.correlation_id) for e in events}
    if len(ids) != 1:
        raise ValueError('incident/correlation mismatch; never merge independent traces')
    event_ids = [e.event_id for e in events]
    if len(set(event_ids)) != len(event_ids):
        raise ValueError('duplicate event ID')
    clean = [RawEvent.model_validate(e.model_copy(update={'summary': redact(e.summary)}).model_dump()) for e in events]
    ordered = sorted(clean, key=lambda e: (e.observed_at.astimezone(timezone.utc), str(e.event_id)))
    prev = ZERO
    records = []
    for seq, ev in enumerate(ordered, 1):
        digest = hash_step(prev, seq, ev)
        records.append(EvidenceRecord(sequence=seq, event=ev, previous_sha256=prev, record_sha256=digest))
        prev = digest
    sources = tuple(sorted(set((e.source for e in ordered)), key=lambda x: x.value))
    return Manifest(incident_id=ordered[0].incident_id, correlation_id=ordered[0].correlation_id,
        generated_at=now or datetime.now(timezone.utc), event_count=len(records), sources=sources,
        first_sha256=records[0].record_sha256, final_sha256=prev,
        all_sources_verified=all(e.source_verified for e in ordered), records=tuple(records))

def verify(manifest: Manifest) -> bool:
    try:
        if not manifest.records or manifest.records[0].record_sha256 != manifest.first_sha256:
            return False
        if tuple(sorted(set((r.event.source for r in manifest.records)), key=lambda x: x.value)) != manifest.sources:
            return False
        if all(r.event.source_verified for r in manifest.records) != manifest.all_sources_verified:
            return False
        prev = ZERO
        for seq, r in enumerate(manifest.records, 1):
            if r.sequence != seq or r.previous_sha256 != prev or hash_step(prev, seq, r.event) != r.record_sha256:
                return False
            prev = r.record_sha256
        return prev == manifest.final_sha256
    except (TypeError, ValueError):
        return False

def load_jsonl(content: str) -> list[RawEvent]:
    events = []
    for lineno, line in enumerate(content.splitlines(), 1):
        if not line.strip():
            continue
        try:
            events.append(decode_line(line))
        except Exception as exc:
            raise ValueError(f'invalid evidence event at line {lineno}: {exc.__class__.__name__}') from None
    return events
