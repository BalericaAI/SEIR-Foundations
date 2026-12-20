"""Authenticated source envelopes. A collector key is NOT a service identity.

Ed25519 keys are provisioned to each emitting service independently. Only pinned
public keys in a trusted operator-managed key map can establish service origin.
Use secure KMS/Secrets Manager workflows for private keys in real deployments.
"""
from __future__ import annotations
import base64
import hashlib
import json
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime
from .contracts import RawEvent, Source
from .pipeline import canonical, redact

class Strict(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')

class SignedEnvelope(Strict):
    envelope_version: Literal['1.0'] = '1.0'
    source: Source
    key_id: str = Field(min_length=3, max_length=100, pattern=r'^[a-z0-9_.:-]+$')
    event: RawEvent
    signature_b64: str = Field(min_length=86, max_length=100)

class ProvenanceReceipt(Strict):
    receipt_version: Literal['1.0'] = '1.0'
    event_id: UUID
    source: Source
    key_id: str
    payload_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    signature_verified: bool
    origin_verified: bool
    collected_at: AwareDatetime
    transport: Literal['fixture','cloudwatch_iam','local_file']
    locator: str = Field(min_length=3, max_length=240)

class TrustRegistry:
    def __init__(self, keys: dict[str, tuple[Source, bytes]]):
        self._keys = dict(keys)
    @classmethod
    def from_config(cls, data: dict):
        # Safe public-only operator-managed JSON; private keys must never be here.
        if set(data) != {'keys'} or not isinstance(data['keys'], list):
            raise ValueError('trust registry needs a keys array')
        keys = {}
        for item in data['keys']:
            if set(item) != {'key_id','source','public_key_b64'}:
                raise ValueError('invalid trust registry record')
            key_id = item['key_id']; source = Source(item['source'])
            raw = base64.b64decode(item['public_key_b64'],validate=True)
            Ed25519PublicKey.from_public_bytes(raw)
            if key_id in keys: raise ValueError('duplicate key_id')
            keys[key_id] = (source,raw)
        return cls(keys)
    def verify(self, env: SignedEnvelope, *, transport: str, locator: str, collected_at: datetime | None = None) -> tuple[RawEvent,ProvenanceReceipt]:
        trust = self._keys.get(env.key_id)
        if trust is None or trust[0] != env.source or env.event.source != env.source:
            raise ValueError('untrusted key/source binding')
        # The origin flag is derived AFTER crypto verification; never trust a payload flag.
        if env.event.source_verified:
            raise ValueError('source_verified is reserved for collector attestation')
        message = canonical(env.event.model_dump(mode='json'))
        try:
            sig = base64.b64decode(env.signature_b64, validate=True)
            Ed25519PublicKey.from_public_bytes(trust[1]).verify(sig,message)
        except (ValueError,InvalidSignature) as exc:
            raise ValueError('signature verification failed') from None
        safe = RawEvent.model_validate(env.event.model_copy(update={'summary':redact(env.event.summary),'source_verified':True}).model_dump())
        receipt = ProvenanceReceipt(event_id=safe.event_id,source=env.source,key_id=env.key_id,
            payload_sha256=hashlib.sha256(message).hexdigest(),signature_verified=True,origin_verified=True,
            collected_at=collected_at or datetime.now(timezone.utc),transport=transport,locator=locator)
        return safe, receipt

def sign_demo(event:RawEvent,key_id:str, private:Ed25519PrivateKey) -> SignedEnvelope:
    # Test helper; never copy private signing material into production collectors.
    if event.source_verified: raise ValueError('cannot sign a pre-attested event')
    msg=canonical(event.model_dump(mode='json'))
    sig=base64.b64encode(private.sign(msg)).decode('ascii')
    return SignedEnvelope(source=event.source,key_id=key_id,event=event,signature_b64=sig)
