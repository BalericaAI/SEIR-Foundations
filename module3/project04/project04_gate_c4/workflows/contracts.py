"""Contracts for C3 workflow state and human review, separate from financial ledger."""
from datetime import datetime, timezone
from enum import Enum
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator

class CaseStatus(str, Enum):
    RECEIVED = "RECEIVED"
    VALIDATED = "VALIDATED"
    ANALYZED = "ANALYZED"
    AWAITING_REVIEW = "AWAITING_REVIEW"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"

class HumanDecision(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    approved: bool
    reviewer: str = Field(min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9._@-]+$")
    rationale: str = Field(min_length=8, max_length=500)
    decided_at: datetime
    @model_validator(mode="after")
    def check_time(self):
        if self.decided_at.utcoffset() is None:
            raise ValueError("decided_at must include timezone")
        return self

class CaseSnapshot(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    incident_id: UUID
    status: CaseStatus
    report_ready: bool
    awaiting_review: bool
    terminal: bool
    actions_executed: tuple[str, ...] = Field(default_factory=tuple, max_length=0)

def review_required(report: dict) -> bool:
    from common.schemas.contracts import SpecialistReport
    import json
    result = SpecialistReport.model_validate_json(json.dumps(report))
    return result.requires_human_review

def allowed_terminal(status: str) -> bool:
    return status in {CaseStatus.COMPLETED.value, CaseStatus.REJECTED.value, CaseStatus.FAILED.value}
