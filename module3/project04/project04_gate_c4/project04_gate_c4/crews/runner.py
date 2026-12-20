"""Single-call bounded specialist coordination adapter for future LangGraph node."""
from typing import Literal
from common.schemas.contracts import IncidentEvent, SpecialistReport
from crews.deterministic import assess
from crews.live import investigate_with_crewai


def run_specialists(event: IncidentEvent, mode: Literal["deterministic", "crewai"] = "deterministic") -> SpecialistReport:
    if not isinstance(event, IncidentEvent):
        raise TypeError("event must be a validated IncidentEvent")
    if mode == "deterministic":
        return assess(event)
    if mode == "crewai":
        return investigate_with_crewai(event)
    raise ValueError("unsupported mode")
