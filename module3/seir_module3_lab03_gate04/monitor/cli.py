"""Read-only monitoring CLI. Emits structured JSON to stdout for CloudWatch ingestion."""
import argparse
from datetime import datetime,timezone
import json
import sys
import uuid
from monitor.graph import build_graph


def main():
    parser=argparse.ArgumentParser(description='SEIR synthetic ledger agent monitor (read-only)')
    parser.add_argument('--window-hours',type=int,default=24)
    args=parser.parse_args()
    if not 1 <= args.window_hours <= 168:
        parser.error('--window-hours must be 1..168')
    try:
        state=build_graph().invoke({'window_hours':args.window_hours})
        evidence=state['evidence']
        output={'schema_version':1,'run_id':str(uuid.uuid4()),
                'generated_at':datetime.now(timezone.utc).isoformat(),
                'window_hours':args.window_hours,'data_scope':'synthetic_read_only',
                'scanned_transfers':evidence['scanned_transfers'],
                'findings':state['findings'],'verdict':state['verdict'],
                'recommendations':state['recommendations'],'actions_executed': []}
        print(json.dumps(output,sort_keys=True))
    except Exception as exc:
        print(json.dumps({'event':'monitor_failure','exception_type':type(exc).__name__,
                          'detail':'Monitoring failed closed; examine credentials and database connectivity'}),file=sys.stderr)
        return 2
    return 0

if __name__=='__main__':
    sys.exit(main())
