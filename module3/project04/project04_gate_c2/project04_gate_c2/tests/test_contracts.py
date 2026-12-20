import json
from pathlib import Path
from uuid import uuid4
import pytest
from pydantic import ValidationError
from common.schemas.contracts import IncidentEvent, SpecialistReport, Finding, Severity, validate_report_against_event
from crews.runner import run_specialists


def fixture():
    return json.loads(Path("fixtures/incident.json").read_text())


def event():
    return IncidentEvent.model_validate_json(json.dumps(fixture()))


def test_model_contract():
    assert event().evidence[0].event_type == "mcp_tool_denied"


def test_deterministic_report():
    result = run_specialists(event())
    assert result.overall_severity == Severity.HIGH
    assert result.requires_human_review
    assert result.actions_executed == ()
    assert len({f.specialist for f in result.findings}) == 4


def test_evidence_references():
    report = run_specialists(event())
    assert {x for f in report.findings for x in f.evidence_ids} == {"evt-001"}


def test_no_unknown_fields():
    data = fixture()
    data["is_admin"] = True
    with pytest.raises(ValidationError):
        IncidentEvent.model_validate_json(json.dumps(data))


def test_reject_numeric_string():
    data = fixture()
    data["evidence"][0]["verified"] = "true"
    with pytest.raises(ValidationError):
        IncidentEvent.model_validate_json(json.dumps(data))


def test_reject_naive_timestamp():
    data = fixture()
    data["received_at"] = "2026-12-20T10:00:00"
    with pytest.raises(ValidationError):
        IncidentEvent.model_validate_json(json.dumps(data))


def test_duplicate_evidence_ids():
    data = fixture()
    data["evidence"].append(data["evidence"][0].copy())
    with pytest.raises(ValidationError):
        IncidentEvent.model_validate_json(json.dumps(data))


def test_correlated_evidence():
    data = fixture()
    data["evidence"][0]["correlation_id"] = str(uuid4())
    with pytest.raises(ValidationError):
        IncidentEvent.model_validate_json(json.dumps(data))


def test_no_actions():
    data = run_specialists(event()).model_dump()
    data["actions_executed"] = ("transfer_funds",)
    with pytest.raises(ValidationError):
        SpecialistReport.model_validate(data)


def test_unknown_reference_rejected():
    report = run_specialists(event())
    bad = report.model_copy(deep=True)
    bad.findings = (bad.findings[0].model_copy(update={"evidence_ids":("forged",)}),) + bad.findings[1:]
    with pytest.raises(ValueError):
        validate_report_against_event(event(), bad)


def test_different_incident_rejected():
    bad = run_specialists(event()).model_copy(update={"incident_id":uuid4()})
    with pytest.raises(ValueError):
        validate_report_against_event(event(), bad)


def test_unsupported_mode():
    with pytest.raises(ValueError):
        run_specialists(event(), mode="nonsense")


def test_no_findings_is_not_proof_of_safety():
    data = fixture()
    data["evidence"][0]["event_type"] = "unknown_event"
    result = run_specialists(IncidentEvent.model_validate_json(json.dumps(data)))
    assert any("not proof of safety" in x.summary for x in result.findings)


def test_human_review_severity_consistency():
    data = run_specialists(event()).model_dump()
    data["requires_human_review"] = False
    with pytest.raises(ValidationError):
        SpecialistReport.model_validate(data)


def test_no_network_tools_in_deterministic_mode(monkeypatch):
    import socket
    def fail(*args, **kwargs):
        raise AssertionError("network attempted")
    monkeypatch.setattr(socket, "create_connection", fail)
    assert run_specialists(event()).engine == "deterministic"


def test_live_crew_requires_opt_in(monkeypatch):
    monkeypatch.delenv("C2_ALLOW_LIVE_CREW", raising=False)
    with pytest.raises(RuntimeError, match="disabled"):
        run_specialists(event(), mode="crewai")


def test_missing_evidence_rejected():
    data = fixture()
    data["evidence"] = []
    with pytest.raises(ValidationError):
        IncidentEvent.model_validate_json(json.dumps(data))


def test_report_schema_generation():
    schema = SpecialistReport.model_json_schema()
    assert "findings" in schema["properties"]


def test_critical_incident_requires_review():
    data = fixture()
    data["evidence"][0]["severity"] = "CRITICAL"
    report = run_specialists(IncidentEvent.model_validate_json(json.dumps(data)))
    assert report.requires_human_review and report.overall_severity == Severity.CRITICAL
