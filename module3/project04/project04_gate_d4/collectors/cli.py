"""D2 read-only evidence collection CLI. Never logs original messages or credentials."""
import argparse,json,sys
from pathlib import Path
from datetime import datetime,timezone,timedelta
from .cloudwatch import SourceLogGroup,fetch_events
from .ingest import ingest_lines,safe_output
from evidence.provenance import TrustRegistry

def read_config(path:Path)->dict:
    config=json.loads(path.read_text(encoding='utf-8'))
    if set(config)!={'keys','log_groups'}:raise ValueError('config must contain only keys/log_groups')
    if len(config['log_groups'])>6:raise ValueError('max six configured log groups')
    for g in config['log_groups']:
        if set(g)-{'source','log_group','stream_prefix'}:raise ValueError('invalid log-group config')
        if not g.get('log_group','').startswith('/aws/ecs/'):
            raise ValueError('classroom log groups must be /aws/ecs/...')
    return config

def main(argv=None):
    p=argparse.ArgumentParser(description='D2 authenticated signed-event evidence intake')
    p.add_argument('--config',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    s=p.add_mutually_exclusive_group(required=True)
    s.add_argument('--input-jsonl',type=Path,help='local signed-envelope JSONL')
    s.add_argument('--cloudwatch',action='store_true',help='IAM-signed CloudWatch read-only query')
    p.add_argument('--source',choices=['jwt','opa','mcp','crewai','langgraph','aws'],help='required for local fixture')
    p.add_argument('--start-ms',type=int)
    p.add_argument('--end-ms',type=int)
    p.add_argument('--allow-quarantine',action='store_true',help='allow incomplete result but preserve failures')
    args=p.parse_args(argv)
    try:
        cfg=read_config(args.config)
        registry=TrustRegistry.from_config({'keys':cfg['keys']})
        if args.input_jsonl:
            if args.source is None:raise ValueError('--source required for local signed JSONL')
            if args.input_jsonl.stat().st_size>10_000_000:raise ValueError('fixture exceeds 10 MB')
            entries=[(args.source,f'local/{n}',line) for n,line in enumerate(args.input_jsonl.read_text(encoding='utf-8').splitlines(),1) if line.strip()]
            transport='local_file'
        else:
            if args.start_ms is None or args.end_ms is None:raise ValueError('CloudWatch needs bounded start and end times')
            groups=[SourceLogGroup(source=g['source'],log_group=g['log_group'],stream_prefix=g.get('stream_prefix','')) for g in cfg['log_groups']]
            entries=fetch_events(groups=groups,start_ms=args.start_ms,end_ms=args.end_ms)
            transport='cloudwatch_iam'
        result=ingest_lines(entries,registry,transport=transport)
        output=safe_output(result)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(output,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        print(json.dumps({'signed_events':len(result.receipts),'quarantined':len(result.quarantine),
            'incident_manifests':len(result.manifests),'output':str(args.output)}))
        if result.quarantine and not args.allow_quarantine:return 2
        return 0
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print('collection failed: '+exc.__class__.__name__,file=sys.stderr)
        return 2
if __name__=='__main__':sys.exit(main())
