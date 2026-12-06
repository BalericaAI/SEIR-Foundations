"""Deterministic anomaly rules; no action can post or modify transfers."""
from collections import Counter
from datetime import datetime, timezone
from typing import TypedDict, Any

THRESHOLD_CENTS = 50_000       # synthetic classroom default: $500
VELOCITY_COUNT = 4            # >= 4 transfers from one account in the window

class MonitorState(TypedDict, total=False):
    evidence: dict[str, Any]
    findings: list[dict[str, Any]]
    recommendations: list[dict[str, str]]
    verdict: str


def analyze(evidence: dict) -> list[dict]:
    """Do not infer fraud; surface reproducible evidence for human review."""
    findings = []
    for row in evidence.get('large_transfers', []):
        if row['amount_cents'] >= THRESHOLD_CENTS:
            findings.append({'rule': 'HIGH_VALUE_TRANSFER', 'severity': 'medium',
                             'transfer_id': str(row['transfer_id']),
                             'evidence': {'amount_cents': int(row['amount_cents'])}})
    for row in evidence.get('high_velocity', []):
        if row['transfer_count'] >= VELOCITY_COUNT:
            findings.append({'rule': 'HIGH_VELOCITY_SOURCE', 'severity': 'medium',
                             'account_id': int(row['from_account']),
                             'evidence': {'transfer_count': int(row['transfer_count'])}})
    for row in evidence.get('unbalanced', []):
        findings.append({'rule': 'UNBALANCED_LEDGER', 'severity': 'critical',
                         'transfer_id': str(row['transfer_id']),
                         'evidence': {'net_delta_cents': int(row['net_delta_cents']),
                                      'entries': int(row['entries'])}})
    for row in evidence.get('missing_entries', []):
        findings.append({'rule': 'MISSING_LEDGER_ENTRIES', 'severity': 'critical',
                         'transfer_id': str(row['transfer_id']),
                         'evidence': {'entries': int(row['entries'])}})
    return findings


def supervisor(findings: list[dict]) -> tuple[str,list[dict]]:
    critical = any(f['severity'] == 'critical' for f in findings)
    verdict = 'ESCALATE_TO_HUMAN' if critical else ('REVIEW_RECOMMENDED' if findings else 'NO_FINDINGS')
    messages=[]
    if any(f['rule'] in ('UNBALANCED_LEDGER','MISSING_LEDGER_ENTRIES') for f in findings):
        messages.append({'action': 'PAGE_LEDGER_OWNER', 'detail': 'Review read-only ledger evidence; do not auto-correct balances.'})
    if any(f['rule'] in ('HIGH_VALUE_TRANSFER','HIGH_VELOCITY_SOURCE') for f in findings):
        messages.append({'action': 'ANALYST_REVIEW', 'detail': 'Review synthetic transfer patterns before drawing conclusions.'})
    return verdict,messages


def report(evidence: dict, run_id: str, timestamp: str) -> dict:
    findings=analyze(evidence)
    verdict,recommendations=supervisor(findings)
    return {'schema_version': 1, 'run_id': run_id, 'generated_at': timestamp,
            'data_scope': 'synthetic_read_only', 'window_hours': evidence['window_hours'],
            'scanned_transfers': evidence['scanned_transfers'],
            'findings': findings, 'verdict': verdict,
            'recommendations': recommendations, 'actions_executed': []}
