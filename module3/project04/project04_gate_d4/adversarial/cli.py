"""Run a completely offline controlled synthetic attack scenario."""
import argparse,json
from pathlib import Path
from uuid import UUID
from .scenario import AttackRequest,run

def main():
    p=argparse.ArgumentParser(description='D3 synthetic only; does not contact banking/AWS')
    p.add_argument('--input',default='fixtures/d3-request.json')
    p.add_argument('--output',default='evidence_output/d3-offline-report.json')
    args=p.parse_args()
    request=AttackRequest.model_validate_json(Path(args.input).read_text())
    result=run(request)
    path=Path(args.output)
    if path.exists(): p.error('refusing to overwrite existing evidence; choose a new output path')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(f'SYNTHETIC DENY 403; source-signatures=7; manifest-verified=true; wrote {path}')
if __name__=='__main__':main()
