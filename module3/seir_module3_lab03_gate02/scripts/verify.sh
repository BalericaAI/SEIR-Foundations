#!/usr/bin/env bash
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:8080}"
python3 - "$BASE" <<'PY'
import json, sys, uuid, urllib.request
base=sys.argv[1]
def api(path, payload=None):
    data=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(base+path,data=data,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.load(r)
assert api('/health')['status']=='healthy'
assert api('/ready')['status']=='ready'
assert api('/db/ready')['status']=='ready'
a=api('/v1/accounts/1001'); b=api('/v1/accounts/1002')
initial=(int(a['balance'].replace('.','')),int(b['balance'].replace('.','')))
uid=str(uuid.uuid4()); payload={'transfer_id':uid,'from_account':1001,'to_account':1002,'amount':'1.25'}
r1=api('/v1/transfers',payload); r2=api('/v1/transfers',payload)
assert r1['status']=='POSTED' and not r1['replayed']
assert r2['status']=='POSTED' and r2['replayed']
a=api('/v1/accounts/1001'); b=api('/v1/accounts/1002')
after=(int(a['balance'].replace('.','')),int(b['balance'].replace('.','')))
assert after==(initial[0]-125,initial[1]+125), (initial,after)
assert sum(after)==sum(initial), 'conservation violated'
assert api('/v1/interest',{'principal':'1000.00','annual_rate_percent':'5.00','years':2})['interest']=='100.00'
print('PASS: COBOL interest, Postgres readiness, persisted transfer, replay idempotency and balance conservation')
print('Transfer ID:',uid,'Balances:',a['balance'],b['balance'])
PY
