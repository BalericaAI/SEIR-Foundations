"""Gate C2 validated contracts. Synthetic data; no authoritative workflow state."""
from datetime import datetime, timezone
from enum import Enum
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", validate_assignment=True)


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Evidence(StrictModel):
    evidence_id: str = Field(min_length=3, max_length=100, pattern=r"^[a-zA-Z0-9_.:-]+$")
    source: Literal["mcp", "opa", "cloudtrail", "cloudwatch", "synthetic_fixture"]
    event_type: str = Field(min_length=3, max_length=100)
    observed_at: datetime
    summary: str = Field(min_length=3, max_length=500)
    severity: Severity
    correlation_id: UUID
    verified: bool = False

    @model_validator(mode="after")
    def ensure_timezone(self):
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must carry timezone")
        return self


class IncidentEvent(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    incident_id: UUID
    correlation_id: UUID
    tenant_id: str = Field(min_length=2, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    description: str = Field(min_length=10, max_length=500)
    received_at: datetime
    evidence: tuple[Evidence, ...] = Field(min_length=1, max_length=20)

    @model_validator(mode="after")
    def check_references(self):
        if self.received_at.tzinfo is None or self.received_at.utcoffset() is None:
            raise ValueError("received_at must carry timezone")
        ids = [e.evidence_id for e in self.evidence]
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate evidence IDs")
        if any(e.correlation_id != self.correlation_id for e in self.evidence):
            raise ValueError("evidence correlation_id mismatch")
        return self


class Finding(StrictModel):
    finding_id: str = Field(min_length=3, max_length=100)
    specialist: Literal["EvidenceCollector", "SecurityAnalyst", "RiskAnalyst", "ComplianceAnalyst"]
    title: str = Field(min_length=3, max_length=120)
    summary: str = Field(min_length=4, max_length=600)
    severity: Severity
    evidence_ids: tuple[str, ...] = Field(min_length=1, max_length=20)
    control_refs: tuple[str, ...] = Field(default_factory=tuple, max_length=10)


class SpecialistReport(StrictModel):
    schema_version: Literal["1.0"] = "1.0"
    incident_id: UUID
    correlation_id: UUID
    produced_at: datetime
    engine: Literal["deterministic", "crewai"]
    findings: tuple[Finding, ...] = Field(min_length=1, max_length=30)
    overall_severity: Severity
    recommendations: tuple[str, ...] = Field(min_length=1, max_length=10)
    requires_human_review: bool
    actions_executed: tuple[str, ...] = Field(default_factory=tuple, max_length=0)

    @model_validator(mode="after")
    def validate_output(self):
        if self.produced_at.tzinfo is None or self.produced_at.utcoffset() is None:
            raise ValueError("produced_at must carry timezone")
        rank = {Severity.LOW: 0, Severity.MEDIUM: 1, Severity.HIGH: 2, Severity.CRITICAL: 3}
        if self.overall_severity != max((f.severity for f in self.findings), key=lambda s: rank[s]):
            raise ValueError("overall_severity inconsistent with findings")
        if self.requires_human_review != (rank[self.overall_severity] >= 2):
            raise ValueError("human-review requirement inconsistent with severity")
        return self


def validate_report_against_event(event: IncidentEvent, report: SpecialistReport) -> SpecialistReport:
    if report.incident_id != event.incident_id or report.correlation_id != event.correlation_id:
        raise ValueError("report identity mismatch")
    known = {e.evidence_id for e in event.evidence}
    for finding in report.findings:
        if not set(finding.evidence_ids).issubset(known):
            raise ValueError("finding references unknown evidence")
    return report
