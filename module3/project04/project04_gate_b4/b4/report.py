"""Summarize local JUnit XML into a sanitized, traceable evidence manifest.

No secrets, account balances, raw token strings, or request bodies are collected.
"""
import argparse
import json
import hashlib
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field

class Evidence(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    schema_version: str = '1.0'
    gate: str = 'B4'
    generated_at: str
    result: str
    tests: int = Field(ge=0)
    failures: int = Field(ge=0)
    errors: int = Field(ge=0)
    skipped: int = Field(ge=0)
    junit_sha256: str
    source: str = 'local_pytest_junit'
    notes: list[str]

def build(input_path: Path):
    raw=input_path.read_bytes()
    root=ET.fromstring(raw)
    cases=root.findall('.//testcase')
    failed=sum(bool(c.findall('failure')) for c in cases)
    errors=sum(bool(c.findall('error')) for c in cases)
    skipped=sum(bool(c.findall('skipped')) for c in cases)
    # Fail closed; empty or invalid suites never report PASS.
    result='PASS' if cases and not failed and not errors and not skipped else 'INCOMPLETE' if cases and not failed and not errors else 'FAIL'
    return Evidence(generated_at=datetime.now(timezone.utc).isoformat(), result=result,
        tests=len(cases), failures=failed, errors=errors, skipped=skipped,
        junit_sha256=hashlib.sha256(raw).hexdigest(),
        notes=['Synthetic local mocks only; not evidence of AWS network isolation, live IdP, OPA CLI, TLS, or banking integration.',
               'Review skipped tests. Require independent AWS and IdP attestations before completing Gate B4.'])

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--junit',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    result=build(args.junit)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(result.model_dump_json(indent=2)+'\n')
    print(f'B4 evidence status: {result.result}, {result.tests} tests, {result.failures} failures, {result.skipped} skipped')
    if result.result == 'FAIL': raise SystemExit(1)

if __name__=='__main__': main()
