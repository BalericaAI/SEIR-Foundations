"""Privacy-preserving, typed audit events; no raw payloads, credentials or account numbers."""
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4
import json
import logging
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime

class AuditEvent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    schema_version: Literal["1.0"] = "1.0"
    event_id: UUID = Field(default_factory=uuid4)
    timestamp: AwareDatetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    correlation_id: UUID
    component: Literal["mcp_gateway", "bank_read"]
    operation: Literal["get_account_summary", "get_transaction_history", "http_read"]
    outcome: Literal["allow", "deny", "error"]
    reason_code: Literal["OK", "INVALID_INPUT", "UNAUTHORIZED", "NOT_FOUND", "DEPENDENCY_UNAVAILABLE", "INVALID_CONFIGURATION", "UNEXPECTED"]
    status_code: int = Field(ge=100, le=599)
    duration_ms: int = Field(ge=0)

log = logging.getLogger("seir.security.audit")

def emit(event: AuditEvent):
    # Explicitly declared schema and no free-text exception/body fields.
    log.info(event.model_dump_json())

def new_id() -> UUID:
    return uuid4()

def parse_id(value: str | None) -> UUID | None:
    if value is None:
        return None
    try:
        parsed = UUID(value)
        # Canonical UUID to avoid log ambiguity and arbitrary header injection.
        return parsed if str(parsed) == value.lower() and len(value) == 36 else None
    except (ValueError, AttributeError, TypeError):
        return None
