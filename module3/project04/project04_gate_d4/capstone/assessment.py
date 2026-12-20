"""Gate D4 evidence-based capstone assessment (no compliance certification)."""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

class ExternalArtifact(StrictModel):
    control_id: str
    filename: str
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    description: str = Field(min_length=12)
    reviewer: str = Field(min_length=3)
    reviewed_at: datetime
    verified_observation: bool = False
    @model_validator(mode="after")
    def date_tz(self):
        if self.reviewed_at.tzinfo is None: raise ValueError("reviewed_at must have a timezone")
        return self

class Assessment(StrictModel):
    gate: Literal["D4"] = "D4"
    assessment_type: Literal["educational_security_assessment"] = "educational_security_assessment"
    generated_at: datetime
    scenario_mode: str
    offline_chain_valid: bool
    local_test_count: int = Field(ge=0)
    source_types: list[str]
    control_results: list[dict]
    live_artifacts: list[ExternalArtifact]
    verdict: str
    critical_limitations: list[str]
    synthetic_report_sha256: str

def file_sha256(p:Path)->str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def assessment(report_path:Path,matrix_path:Path,artifacts:list[ExternalArtifact]|None=None):
    from evidence.pipeline import verify
    from evidence.contracts import Manifest
    report=json.loads(report_path.read_text())
    controls=json.loads(matrix_path.read_text())
    scenario=report["scenario"]
    manifests=report["evidence"]["manifests"]
    chain_ok=bool(manifests) and all(verify(Manifest.model_validate_json(json.dumps(m))) for m in manifests)
    records=[r["event"] for m in manifests for r in m["records"]]
    sources=sorted({r["source"] for r in records})
    artifacts=artifacts or []
    valid_ids={c["control_id"] for c in controls}
    if any(a.control_id not in valid_ids for a in artifacts): raise ValueError("unrecognized control ID in external artifact")
    rows=[]
    for c in controls:
        associated=[a for a in artifacts if a.control_id==c["control_id"]]
        rows.append({**c,"synthetic_evidence_present":chain_ok and all(s in sources for s in c["relevant_source_types"]),
           "external_artifacts_submitted":len(associated),
           "external_artifact_filenames":[a.filename for a in associated],
           "status":"EXTERNAL_REVIEW_REQUIRED" if associated else "LIVE_EVIDENCE_MISSING",
           "compliance_assertion":False})
    limitations=[
       "Offline chain verification does not establish actual source provenance, evidence completeness or immutable storage.",
       "The D3 scenario models auth, OPA, MCP, CrewAI, LangGraph and ECS; it did not execute them live.",
       "External artifact hashes are checked locally; recorded reviewer statements are not independently authenticated.",
       "Control references are illustrative mappings, not certifications, audits or normative control interpretations.",
       "Live signoff requires verified issuer tokens, independent OPA and MCP results, restart across ECS tasks, signer enrollment, TLS and DB isolation evidence."
    ]
    return Assessment(generated_at=datetime.now(timezone.utc),scenario_mode=scenario.get("mode","unknown"),
       offline_chain_valid=chain_ok,local_test_count=0,source_types=sources,control_results=rows,
       live_artifacts=artifacts,verdict="EXTERNAL_REVIEW_REQUIRED" if artifacts else "SYNTHETIC_ONLY_NOT_LIVE_VERIFIED",
       critical_limitations=limitations,synthetic_report_sha256=file_sha256(report_path))

def import_artifacts(path:Path,root:Path):
    raw=json.loads(path.read_text()); result=[]
    for item in raw:
        # no absolute paths or path traversal; only files rooted in user-chosen evidence directory
        p=Path(item["filename"])
        if p.is_absolute() or ".." in p.parts: raise ValueError("artifact path must remain inside evidence directory")
        full=(root/p).resolve()
        if not full.is_relative_to(root.resolve()) or not full.is_file(): raise ValueError("artifact missing or outside evidence directory")
        item["sha256"]=file_sha256(full)
        result.append(ExternalArtifact.model_validate_json(json.dumps(item)))
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--report",default="evidence_output/d3-offline-report.json")
    p.add_argument("--matrix",default="frameworks/control_matrix.json")
    p.add_argument("--output",default="evidence_output/d4-assessment.json")
    p.add_argument("--external-artifact-index",help="review metadata JSON list (does not establish authenticity)")
    p.add_argument("--external-root",default="external_evidence")
    args=p.parse_args()
    assets=import_artifacts(Path(args.external_artifact_index),Path(args.external_root)) if args.external_artifact_index else []
    result=assessment(Path(args.report),Path(args.matrix),assets)
    out=Path(args.output)
    if out.exists(): raise SystemExit("Refusing overwrite: "+str(out))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(result.model_dump_json(indent=2)+"\n")
    print(f"verdict={result.verdict}; offline_chain_valid={result.offline_chain_valid}; mapped_controls={len(result.control_results)}")
    if not result.offline_chain_valid: raise SystemExit(2)

if __name__=="__main__": main()
