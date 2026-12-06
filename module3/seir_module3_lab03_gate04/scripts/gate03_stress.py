#!/usr/bin/env python3
"""Controlled concurrent API test. Use ONLY with disposable SEIR synthetic accounts.

Mutates balances intentionally. No external third-party libraries required.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal
import json
import sys
import time
import urllib.error
import urllib.request
import uuid

def request(base, method, path, payload=None, timeout=12):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    headers = {'Content-Type':'application/json'} if data is not None else {}
    req = urllib.request.Request(base.rstrip('/') + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as exc:
        try: body=json.load(exc)
        except Exception: body={'detail':str(exc)}
        return exc.code,body

def balances(base):
    values = {}
    for acc in (1001,1002):
        code,data=request(base,'GET',f'/v1/accounts/{acc}')
        if code!=200: raise AssertionError(f'account {acc}: HTTP {code} {data}')
        values[acc]=int(Decimal(data['balance'])*100)
    return values

def send(base, token, origin, target, cents):
    payload={'transfer_id':str(token),'from_account':origin,
             'to_account':target,'amount':f'{cents // 100}.{cents % 100:02d}'}
    return request(base,'POST','/v1/transfers',payload)

def concurrent_jobs(base, jobs, max_workers):
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures=[pool.submit(send,base,*job) for job in jobs]
        return [future.result() for future in as_completed(futures)]

def run(base, workers):
    code, health=request(base,'GET','/db/ready')
    assert code==200, f'DB not ready: {code} {health}'
    baseline=balances(base)
    assert min(baseline.values()) >= 2500, 'Insufficient synthetic balance for controlled test'
    assert sum(baseline.values())==150000, 'Not clean seed state; use isolated lab database'
    print('BASELINE',baseline)

    # 20 opposing transfers of $1.00, uniquely keyed; changes net to zero.
    jobs=[(uuid.uuid4(),1001 if i%2==0 else 1002,
           1002 if i%2==0 else 1001,100) for i in range(20)]
    results=concurrent_jobs(base,jobs,workers)
    assert len(results)==20
    assert all(code==200 and data.get('status')=='POSTED' and data.get('replayed') is False for code,data in results),results
    assert balances(base)==baseline,'Concurrent opposing transfers failed to conserve per-account balances'
    print('PASS concurrent unique operations: 20 accepted, balances returned to baseline')

    # Same UUID simultaneously: exactly one posting and others replay without double debit.
    shared=uuid.uuid4()
    repeated=[(shared,1001,1002,125) for _ in range(12)]
    results=concurrent_jobs(base,repeated,workers)
    assert all(code==200 and data.get('status')=='POSTED' for code,data in results),results
    fresh=sum(data.get('replayed') is False for _,data in results)
    assert fresh==1,f'Expected exactly one new transfer; got {fresh}'
    after=balances(base)
    assert after[1001]==baseline[1001]-125 and after[1002]==baseline[1002]+125, (baseline,after)
    print('PASS idempotency: 1 posted + 11 replays, $1.25 transferred exactly once')

    # Same key with different payload must be rejected and leave state untouched.
    code,body=send(base,shared,1001,1002,250)
    assert code==409, (code,body)
    assert balances(base)==after
    print('PASS conflicting idempotency payload: HTTP 409, zero state change')

    # Insufficient funds must rollback transfer row and any ledger writes.
    rejected=uuid.uuid4()
    code,body=send(base,rejected,1002,1001,99999999)
    assert code==409, (code,body)
    assert balances(base)==after
    # Repeat same id with valid amount: should post if the rejected transfer rolled back.
    code,body=send(base,rejected,1002,1001,100)
    assert code==200 and body.get('replayed') is False, (code,body)
    final=balances(base)
    assert final[1001]==baseline[1001]-25 and final[1002]==baseline[1002]+25,(baseline,final)
    assert sum(final.values())==sum(baseline.values())==150000
    print('PASS rejection rollback: same id subsequently accepted, no phantom transfer')
    print('FINAL',final)
    print('PASS Gate 03 API stress and conservation checks')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description='SEIR disposable ledger concurrency and idempotency test')
    ap.add_argument('--base',default='http://127.0.0.1:8080')
    ap.add_argument('--workers',type=int,default=8)
    ap.add_argument('--ack-synthetic',action='store_true')
    args=ap.parse_args()
    if not args.ack_synthetic: ap.error('Pass --ack-synthetic after confirming this is an isolated synthetic database')
    if not 1<=args.workers<=16: ap.error('Workers must be between 1 and 16')
    run(args.base,args.workers)
