"""Deterministic, fixture-backed specialist analysis. No network, tools or LLM."""
from datetime import datetime, timezone
from common.schemas.contracts import (
    IncidentEvent, Evidence, Finding, SpecialistReport, Severity, validate_report_against_event
)

RANK = {Severity.LOW: 0, Severity.MEDIUM: 1, Severity.HIGH: 2, Severity.CRITICAL: 3}
CONTROL_MAP = {
    "mcp_tool_denied": "NIST-CSF-PR.AA",
    "token_rejected": "NIST-CSF-PR.AA",
    "opa_unavailable": "NIST-CSF-GV.PO",
    "ledger_imbalance": "NIST-CSF-DE.CM",
    "unexpected_api_call": "NIST-CSF-DE.CM",
}


def assess(event: IncidentEvent) -> SpecialistReport:
    """Four logical specialists return findings; state machine ownership remains outside this package."""
    events = event.evidence
    items: list[Finding] = []
    # EvidenceCollector: inventory and provenance (never assert fixture is independently verified).
    unverified = tuple(e for e in events if not e.verified)
    first = events[0]
    items.append(Finding(
        finding_id="F-EVIDENCE", specialist="EvidenceCollector", title="Evidence provenance review",
        summary=f"Collected {len(events)} records; {len(unverified)} are not independently verified.",
        severity=Severity.MEDIUM if unverified else Severity.LOW,
        evidence_ids=tuple(e.evidence_id for e in events),
    ))
    # SecurityAnalyst: apply transparent rules, no prompt-generated policy exceptions.
    relevant = [e for e in events if e.event_type in CONTROL_MAP]
    for n, e in enumerate(relevant, 1):
        items.append(Finding(
            finding_id=f"F-SEC-{n}", specialist="SecurityAnalyst", title=f"Security event: {e.event_type}",
            summary=f"Observed event {e.event_type} with validated evidence reference.",
            severity=e.severity, evidence_ids=(e.evidence_id,),
            control_refs=(CONTROL_MAP[e.event_type],),
        ))
    if not relevant:
        items.append(Finding(
            finding_id="F-SEC-NONE", specialist="SecurityAnalyst", title="No matching security rule",
            summary="No configured indicator matched; this is not proof of safety.",
            severity=Severity.LOW, evidence_ids=(first.evidence_id,),
        ))
    # RiskAnalyst: severity from evidence and findings, not unsupported numeric score.
    risk = max((f.severity for f in items), key=lambda x: RANK[x])
    items.append(Finding(
        finding_id="F-RISK", specialist="RiskAnalyst", title="Incident severity assessment",
        summary=f"Highest evidence-backed severity: {risk.value}.", severity=risk,
        evidence_ids=tuple(e.evidence_id for e in events),
    ))
    # ComplianceAnalyst: map controls, disclose unverified state.
    items.append(Finding(
        finding_id="F-COMPLIANCE", specialist="ComplianceAnalyst", title="Educational control mapping",
        summary="Control references identify investigation topics, not audit certification.",
        severity=Severity.LOW, evidence_ids=(first.evidence_id,),
        control_refs=tuple(sorted({v for e in relevant for v in [CONTROL_MAP[e.event_type]]})),
    ))
    overall = max((f.severity for f in items), key=lambda x: RANK[x])
    recommendations = ["Preserve correlation-linked evidence; have an authorized operator verify provenance."]
    if RANK[overall] >= 2:
        recommendations.append("Escalate for human review before any remediation.")
    else:
        recommendations.append("Continue observation with no automatic actions.")
    report = SpecialistReport(
        incident_id=event.incident_id, correlation_id=event.correlation_id,
        produced_at=datetime.now(timezone.utc), engine="deterministic", findings=tuple(items),
        overall_severity=overall, recommendations=tuple(recommendations),
        requires_human_review=RANK[overall] >= 2, actions_executed=(),
    )
    return validate_report_against_event(event, report)
