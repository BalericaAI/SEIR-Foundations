"""Read-only signed CloudWatch evidence acceptance checker, not a live attack tool."""
import argparse,json,sys
from pathlib import Path
from uuid import UUID
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from adversarial.acceptance import assess

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--collection',required=True,type=Path)
    p.add_argument('--incident-id',required=True,type=UUID)
    p.add_argument('--correlation-id',required=True,type=UUID)
    p.add_argument('--output',required=True,type=Path)
    args=p.parse_args()
    if args.output.exists():p.error('refuse to overwrite previous evidence')
    try:
        assessment=assess(json.loads(args.collection.read_text()),args.incident_id,args.correlation_id)
    except (ValueError,KeyError,TypeError) as exc:
        print(f'FAIL: invalid evidence ({type(exc).__name__})',file=sys.stderr)
        return 2
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(assessment.model_dump_json(indent=2)+'\n')
    print(f'{assessment.status}: D3 signed CloudWatch trace assessment; additional live checks still required')
    return 0 if assessment.status=='PASS' else 2
if __name__=='__main__':sys.exit(main())
