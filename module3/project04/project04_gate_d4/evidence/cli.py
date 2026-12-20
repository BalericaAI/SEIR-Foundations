"""Offline D1 evidence generation and verification; never contacts AWS."""
import argparse
from pathlib import Path
from .contracts import Manifest
from .pipeline import load_jsonl, assemble, verify

def main():
    p=argparse.ArgumentParser(description='D1 synthetic cross-layer evidence manifest')
    sub=p.add_subparsers(dest='command', required=True)
    b=sub.add_parser('build'); b.add_argument('--input', type=Path, required=True); b.add_argument('--output', type=Path, required=True)
    v=sub.add_parser('verify'); v.add_argument('--manifest', type=Path, required=True)
    a=p.parse_args()
    if a.command=='build':
        report=assemble(load_jsonl(a.input.read_text()))
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(report.model_dump_json(indent=2)+'\n')
        print(f'D1 report: {report.event_count} records, {len(report.sources)} sources, final={report.final_sha256}')
        print(f'Sources authenticated: {report.all_sources_verified} (False for synthetic fixtures)')
    else:
        manifest=Manifest.model_validate_json(a.manifest.read_text())
        ok=verify(manifest)
        print('INTEGRITY OK' if ok else 'INTEGRITY FAILURE')
        raise SystemExit(0 if ok else 2)
if __name__=='__main__': main()
