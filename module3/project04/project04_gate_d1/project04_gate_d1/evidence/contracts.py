"""D1 strict evidence contracts. Log ingestion is not source authentication."""
from datetime import datetime
from enum import Enum
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator

class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, validate_assignment=True)

class Source(str, Enum):
    JWT='jwt'; OPA='opa'; MCP='mcp'; CREWAI='crewai'; LANGGRAPH='langgraph'; AWS='aws'

class Outcome(str, Enum):
    ALLOW='allow'; DENY='deny'; ERROR='error'; INFO='info'

class RawEvent(Strict):
    schema_version: Literal['1.0'] = '1.0'
    event_id: UUID
    incident_id: UUID
    correlation_id: UUID
    source: Source
    event_type: str = Field(min_length=3, max_length=100, pattern=r'^[a-zA-Z0-9_.:-]+$')
    observed_at: datetime
    outcome: Outcome
    actor_ref: str = Field(min_length=2, max_length=120, pattern=r'^[a-zA-Z0-9_.:@-]+$')
    resource_ref: str = Field(min_length=2, max_length=120, pattern=r'^[a-zA-Z0-9_./:@-]+$')
    summary: str = Field(min_length=4, max_length=300)
    evidence_ref: str = Field(min_length=3, max_length=150, pattern=r'^[a-zA-Z0-9_./:@-]+$')
    source_verified: bool = False
    @model_validator(mode='after')
    def timezone_required(self):
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError('observed_at needs timezone')
        return self

class EvidenceRecord(Strict):
    sequence: int = Field(ge=1)
    event: RawEvent
    previous_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    record_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')

class Manifest(Strict):
    schema_version: Literal['1.0'] = '1.0'
    incident_id: UUID
    correlation_id: UUID
    generated_at: datetime
    event_count: int = Field(ge=1)
    sources: tuple[Source, ...]
    first_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    final_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    all_sources_verified: bool
    records: tuple[EvidenceRecord, ...]
    @model_validator(mode='after')
    def check_meta(self):
        if len(self.records) != self.event_count:
            raise ValueError('record count mismatch')
        if self.generated_at.tzinfo is None or self.generated_at.utcoffset() is None:
            raise ValueError('generated_at needs timezone')
        if any(r.event.incident_id != self.incident_id or r.event.correlation_id != self.correlation_id for r in self.records):
            raise ValueError('cross-incident/correlation records')
        return self
