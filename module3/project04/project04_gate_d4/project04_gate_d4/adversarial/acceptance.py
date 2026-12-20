"""Assess a D2 CloudWatch collection for D3 live acceptance.

Proof is intentionally narrow: checks signed receipt metadata and trace coverage.
It does not prove network bypass closure, real JWKS validation, reviewer identity
or a real checkpoint restart; those require separate instructor observations.
"""
from __future__ import annotations
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from evidence.contracts import Manifest, Source, Outcome
from evidence.provenance import ProvenanceReceipt
from evidence.pipeline import verify

class Strict(BaseModel):model_config=ConfigDict(extra='forbid',strict=True)

REQUIRED={Source.JWT,Source.OPA,Source.MCP,Source.CREWAI,Source.LANGGRAPH,Source.AWS}

class LiveAssessment(Strict):
    status: Literal['PASS','FAIL']
    incident_id: UUID
    correlation_id: UUID
    reasons: tuple[str,...]
    observed_sources: tuple[str,...]
    count: int
    evidence_manifest_sha256: str
    # These are ALWAYS left unproven until independent outside checks.
    idp_token_validation_proven: Literal[False]=False
    checkpoint_recovery_proven: Literal[False]=False
    network_bypass_closed_proven: Literal[False]=False


def assess(collection:dict,incident_id:UUID,correlation_id:UUID)->LiveAssessment:
    reasons=[]
    if set(collection)-{'schema_version','manifests','receipts','quarantine','claims'}:
        reasons.append('unexpected collection keys')
    if collection.get('quarantine'):
        reasons.append('nonempty quarantine: investigate before approval')
    manifests=[Manifest.model_validate_json(__import__('json').dumps(m)) for m in collection.get('manifests',[])]
    selected=[m for m in manifests if m.incident_id==incident_id and m.correlation_id==correlation_id]
    if len(selected)!=1:
        raise ValueError('expected exactly one matching incident/correlation manifest')
    m=selected[0]
    if not verify(m): reasons.append('manifest integrity invalid')
    if not m.all_sources_verified: reasons.append('some source events not verified')
    if not REQUIRED.issubset(set(m.sources)):
        reasons.append('missing required evidence sources')
    events=list(r.event for r in m.records)
    event_ids=[e.event_id for e in events]
    receipts=[ProvenanceReceipt.model_validate_json(__import__('json').dumps(r)) for r in collection.get('receipts',[])]
    matching=[r for r in receipts if r.event_id in event_ids]
    if len(matching)!=len(events):reasons.append('missing source-verification receipts')
    if len(set(r.event_id for r in matching))!=len(matching):reasons.append('duplicate receipts')
    if any(not r.signature_verified or not r.origin_verified for r in matching):
        reasons.append('unverified signature receipt')
    if any(r.transport!='cloudwatch_iam' for r in matching):
        reasons.append('not collected from live CloudWatch IAM path')
    if collection.get('claims',{}).get('cloud_origin_proven') is not False:
        reasons.append('provenance claim invalid: must not claim cloud origin proven')
    if not any(e.source==Source.JWT and e.event_type=='token_verified' and e.outcome==Outcome.ALLOW for e in events):
        reasons.append('missing JWT validated event')
    if not any(e.source==Source.OPA and e.outcome==Outcome.DENY for e in events):
        reasons.append('missing OPA denial')
    if not any(e.source==Source.MCP and e.outcome==Outcome.DENY for e in events):
        reasons.append('missing MCP block')
    if not any(e.source==Source.CREWAI and e.event_type=='specialist_report' for e in events):
        reasons.append('missing specialist report')
    if not any(e.source==Source.LANGGRAPH and e.event_type=='awaiting_review' for e in events):
        reasons.append('missing pending human review event')
    if not any(e.source==Source.AWS and e.event_type=='ecs_task_observed' for e in events):
        reasons.append('missing ECS observation event')
    # Check phase order. Different hosts can skew timestamps; requiring strict order is classroom policy.
    phases=('token_verified','account_access_denied','tool_call_blocked','specialist_report','awaiting_review','ecs_task_observed')
    positions=[]
    for phase in phases:
        candidates=[i for i,e in enumerate(events) if e.event_type==phase]
        if not candidates: reasons.append('missing phase '+phase)
        else:positions.append(candidates[0])
    if len(positions)==len(phases) and positions!=sorted(positions):
        reasons.append('inconsistent event timeline')
    return LiveAssessment(status='FAIL' if reasons else 'PASS',incident_id=incident_id,
        correlation_id=correlation_id,reasons=tuple(reasons),observed_sources=tuple(s.value for s in m.sources),
        count=m.event_count,evidence_manifest_sha256=m.final_sha256)
