"""Read-only CloudWatch Logs reader, IAM authenticated API.

Security: the IAM-signed AWS API authenticates our query to CloudWatch, NOT the
identity of applications that emitted individual log messages.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime,timezone,timedelta
from typing import Mapping
import boto3

@dataclass(frozen=True)
class SourceLogGroup:
    source: str
    log_group: str
    stream_prefix: str = ''

def fetch_events(*, groups:list[SourceLogGroup], start_ms:int,end_ms:int,
                 client=None,max_per_group:int=1000) -> list[tuple[str,str,str]]:
    if end_ms<=start_ms or end_ms-start_ms>24*60*60*1000:
        raise ValueError('time window must be positive and at most 24h')
    if not 1<=max_per_group<=10000:raise ValueError('max_per_group outside bounded range')
    client = client or boto3.client('logs')
    entries=[]
    for group in groups:
        # Bounded read, fail closed if truncated; do NOT interpret missing logs as proof of absence.
        token=None; seen_tokens=set(); count=0
        while True:
            kw={'logGroupName':group.log_group,'startTime':start_ms,'endTime':end_ms,'limit':min(100,max_per_group-count)}
            if group.stream_prefix:kw['logStreamNamePrefix']=group.stream_prefix
            if token: kw['nextToken']=token
            response=client.filter_log_events(**kw)
            events=response.get('events',[])
            if len(events)>max_per_group-count:raise ValueError('log volume exceeds cap')
            for ev in events:
                stream=str(ev.get('logStreamName',''))
                if group.stream_prefix and not stream.startswith(group.stream_prefix):
                    raise ValueError('unexpected stream prefix')
                locator=f'{group.log_group}/{stream}/{ev.get("eventId", "unknown")}'
                entries.append((group.source,locator,str(ev['message'])))
            count+=len(events)
            next_token=response.get('nextToken')
            if not next_token or next_token==token:break
            if count>=max_per_group:raise ValueError('log volume exceeds cap; narrow window')
            if next_token in seen_tokens:raise ValueError('CloudWatch pagination loop')
            seen_tokens.add(next_token);token=next_token
    return entries
