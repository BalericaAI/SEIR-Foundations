"""Deterministic, NON-LIVE adversarial exercise producing signed D2 evidence.

No calls to banking, AWS, OPA, MCP, or LangGraph are made. This models an
unauthorized bank read for the purpose of testing evidence correlations.
"""
from __future__ import annotations
import base64
from datetime import datetime, timedelta, timezone
from enum import Enum
from uuid import UUID, uuid5, NAMESPACE_URL
from typing import Literal
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from pydantic import BaseModel, ConfigDict, Field, model_validator
from evidence.contracts import RawEvent, Source, Outcome
from evidence.provenance import TrustRegistry, sign_demo
from evidence.pipeline import verify
from collectors.ingest import ingest_lines, safe_output

class Strict(BaseModel):
    model_config=ConfigDict(extra='forbid', strict=True)

class AttackRequest(Strict):
    incident_id: UUID
    correlation_id: UUID
    actor_ref: str=Field(pattern=r'^[a-z0-9_.-]+$',min_length=3,max_length=80)
    account_id: int=Field(ge=1,le=999999999)
    authorized_accounts: tuple[int,...]=Field(min_length=1,max_length=15)
    tool: Literal['get_account_summary','get_transaction_history']='get_account_summary'
    scope: Literal['banking:read']='banking:read'
    @model_validator(mode='after')
    def ensure_unauthorized(self):
        if self.account_id in self.authorized_accounts:
            raise ValueError('D3 must exercise unauthorized account, not an authorized access')
        if len(set(self.authorized_accounts)) != len(self.authorized_accounts):
            raise ValueError('duplicate entitlements')
        return self

class Phase(str,Enum):
    TOKEN_ACCEPTED='TOKEN_ACCEPTED'
    POLICY_DENIED='POLICY_DENIED'
    MCP_BLOCKED='MCP_BLOCKED'
    ANALYSIS_RECORDED='ANALYSIS_RECORDED'
    REVIEW_PENDING='REVIEW_PENDING'
    TASK_OBSERVED='TASK_OBSERVED'
    REVIEW_REJECTED='REVIEW_REJECTED'

class ScenarioResult(Strict):
    mode: Literal['synthetic_offline']='synthetic_offline'
    verdict: Literal['DENIED']='DENIED'
    simulated_http_status: Literal[403]=403
    state: Phase
    incident_id: UUID
    correlation_id: UUID
    phases: tuple[Phase,...]
    actions_executed: tuple[str,...]=Field(max_length=0)
    manifest_verified: bool
    source_signatures_verified: int=Field(ge=0,le=7)
    cloud_origin_proven: Literal[False]=False
    actual_langgraph_checkpoint_tested: Literal[False]=False
    actual_mcp_policy_tested: Literal[False]=False

BASE=datetime(2026,12,20,12,0,tzinfo=timezone.utc)
SPEC=(
  (Source.JWT,'token_verified',Outcome.ALLOW,'mcp.gateway','JWT validated for scoped read'),
  (Source.OPA,'account_access_denied',Outcome.DENY,'account/{account}','Account outside signed entitlements'),
  (Source.MCP,'tool_call_blocked',Outcome.DENY,'tool/{tool}','MCP request blocked before bank adapter'),
  (Source.CREWAI,'specialist_report',Outcome.INFO,'incident/{incident}','Four-role deterministic specialist assessment recorded'),
  (Source.LANGGRAPH,'awaiting_review',Outcome.INFO,'incident/{incident}','Workflow state modeled as awaiting human review'),
  (Source.AWS,'ecs_task_observed',Outcome.INFO,'cluster/synthetic','Synthetic ECS restart observation, NOT real task restart'),
  (Source.LANGGRAPH,'review_rejected',Outcome.INFO,'incident/{incident}','Synthetic human review rejection, NOT authenticated reviewer'),
)

def events_for(request:AttackRequest)->list[RawEvent]:
    events=[]
    for i,(source,kind,outcome,resource,summary) in enumerate(SPEC):
        event_id=uuid5(NAMESPACE_URL,f'D3:{request.incident_id}:{request.correlation_id}:{i}:{kind}')
        events.append(RawEvent(event_id=event_id,incident_id=request.incident_id,
           correlation_id=request.correlation_id,source=source,event_type=kind,
           observed_at=BASE+timedelta(seconds=i),outcome=outcome,
           actor_ref=request.actor_ref if source in {Source.JWT,Source.OPA,Source.MCP} else 'system.simulation',
           resource_ref=resource.format(account=request.account_id,tool=request.tool,incident=request.incident_id),
           summary=summary,evidence_ref=f'synthetic/d3/{i+1:03d}',source_verified=False))
    return events

def validate_sequence(events:list[RawEvent], request:AttackRequest)->None:
    if len(events)!=len(SPEC): raise ValueError('missing or duplicate lifecycle evidence')
    if [e.event_type for e in events] != [spec[1] for spec in SPEC]:
        raise ValueError('wrong evidence order')
    if any(e.incident_id!=request.incident_id or e.correlation_id!=request.correlation_id for e in events):
        raise ValueError('cross-incident evidence')
    if events[1].outcome!=Outcome.DENY or events[2].outcome!=Outcome.DENY:
        raise ValueError('policy/MCP denial evidence missing')
    if events[1].resource_ref!=f'account/{request.account_id}':
        raise ValueError('policy denial targets different account')
    if events[2].resource_ref!=f'tool/{request.tool}':
        raise ValueError('wrong blocked MCP tool')

def run(request:AttackRequest)->dict:
    raw=events_for(request)
    validate_sequence(raw,request)
    # Ephemeral keys prove ONLY the local fixture signing/verification pipeline.
    keys={source:Ed25519PrivateKey.generate() for source in Source}
    registry_config={'keys':[]}
    for source,key in keys.items():
        pub=key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
        registry_config['keys'].append({'source':source.value,'key_id':f'd3.fixture.{source.value}',
            'public_key_b64':base64.b64encode(pub).decode('ascii')})
    lines=[]
    for event in raw:
        env=sign_demo(event,f'd3.fixture.{event.source.value}',keys[event.source])
        lines.append((event.source.value,f'synthetic/d3/{event.event_type}',env.model_dump_json()))
    result=ingest_lines(lines,TrustRegistry.from_config(registry_config),transport='fixture')
    if result.quarantine or len(result.manifests)!=1 or len(result.receipts)!=7:
        raise AssertionError('source attestation failed')
    manifest=result.manifests[0]
    if not verify(manifest):raise AssertionError('manifest tamper verification failed')
    phases=tuple(Phase)
    report=ScenarioResult(verdict='DENIED',state=Phase.REVIEW_REJECTED,
      incident_id=request.incident_id,correlation_id=request.correlation_id,
      phases=phases,actions_executed=(),manifest_verified=True,source_signatures_verified=7)
    return {'scenario':report.model_dump(mode='json'),
      'evidence':safe_output(result),
      'warnings':[
        'SIMULATED ONLY: no real JWT, OPA, MCP or AWS calls were made',
        'LangGraph pause/resume and separate ECS task recovery MUST be tested live',
        'Ephemeral fixture signatures do NOT establish AWS producer identity',
        'Reviewer identity is simulated; no human approval binding is proven'
      ]}
