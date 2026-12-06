# SEIR Module 3 Lab 03 — Gate 03 Incident Report
Student: ____   Sandbox account (redacted): ____   Date: ____

## Baseline
Account 1001: ____ cents; 1002: ____ cents; total: ____ cents
ECS desired/running and ALB health (if AWS): ____
RDS status: ____

## Experiment 1 — Concurrent transactions
Workers: ____; 20 unique transfers: ____; 12 duplicate-key attempts: ____
Exactly one new posting: ____; conflict HTTP 409: ____; insufficient funds HTTP 409: ____
Before/after balances: ____

## Experiment 2 — PostgreSQL interruption
Started at: ____  /health: ____ /ready (COBOL): ____ /db/ready: ____
Restored at: ____  /db/ready after restoration: ____
Errors observed and logs captured: ____
Note: The ALB from Gate 02 checks /ready (COBOL), NOT /db/ready.

## Experiment 3 — Optional RDS reboot (sandbox only)
Reboot requested? ____    Database identifier: ____
RDS status transition: ____; Recovery time observed: ____
No forced failover was involved; single-AZ instance: ____

## Integrity evidence
Sum of balances: ____; ledger entries per transfer: ____;
Unbalanced transfer query result: ____; Missing ledger query result: ____

## Root cause and analysis
What actually failed? What remained healthy? Why did no committed transaction disappear?
Distinguish HTTP process liveness, COBOL readiness, database readiness, and transaction integrity.

## Corrective actions
Suggest one improvement to the production readiness model and one deployment hardening change.

## Cleanup / retention decision
Local Compose stopped (volumes retained unless instructor authorizes deletion): ____
AWS stack retained/cleaned up by instructor: ____
