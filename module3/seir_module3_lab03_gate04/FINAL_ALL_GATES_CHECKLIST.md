# SEIR Foundations — Module 3, Lab 03 — Final checklist

## Gate 01: local persistence
- [ ] Docker Compose creates synthetic database and app
- [ ] `accounts`, `transfers`, `ledger_entries` created by initial schema
- [ ] Stable balances after container restart
- [ ] Transfers are atomic and idempotent

## Gate 02: RDS + ECS
- [ ] Private and encrypted RDS deployment, valid credential injection
- [ ] ECS service has 2 tasks, ALB health verified
- [ ] One-off migrations run (not on every app boot)
- [ ] RDS state survives ECS task replacement
- [ ] Costly resources are removed after verification

## Gate 03: resilience
- [ ] Concurrent transactions preserve total cents
- [ ] Same UUID posts once
- [ ] Insufficient funds rolls back without ledger changes
- [ ] Local outage produces DB 503, committed data survives restart
- [ ] No RDS deletion in recovery exercises

## Gate 04: monitoring agents
- [ ] Dedicated SELECT-only `seir_monitor` DB credentials provisioned
- [ ] No unauthenticated monitoring HTTP endpoints
- [ ] LangGraph Collector -> Analyst -> Supervisor executes
- [ ] High-value and high-velocity synthetic anomalies reported
- [ ] Any ledger imbalance escalates to human review
- [ ] `actions_executed` is empty, always
- [ ] Monitor data is synthetic and findings are not treated as fraud verdicts
- [ ] Local and (if configured) AWS telemetry collected

### Instructor completion
Record evidence, account/region, timestamps, screenshots (no secrets), cleanup, and any unresolved defects. Only mark Gate 04 fully validated after real Docker/database execution.
