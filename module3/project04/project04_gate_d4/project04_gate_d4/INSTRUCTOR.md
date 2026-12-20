# Instructor guide — Gate D4

## Goal
Produce an honest, replayable capstone report and explanation of what **is and isn't** demonstrated. This is a review artifact, not certification. Recommend 90-minute assessment + 5-minute presentation.

## Scoring rubric (100 points)
| Category | Points | Success criteria |
|---|---:|---|
| Technical architecture | 20 | Explains B3, C2/C3/C4 and D1-D3 boundaries, no financial write permissions |
| Trace and validation | 20 | Student reruns synthetic scenario, verifies chain, shows tamper rejection |
| Authorization reasoning | 15 | Differentiates authentication vs account-level authorization and fail-closed OPA |
| Provenance reasoning | 15 | Distinguishes source key control from AWS application identity; addresses untrusted logs |
| Control mapping | 15 | Eight mappings with appropriate version labels and evidence limitations |
| Honest reporting and presentation | 15 | Does not claim live AWS proof from synthetic fixtures; names blockers explicitly |

**Thresholds:** 90+ exceptional, 80–89 competent, 70–79 improvement needed, below 70 repeat assessment. **Automatic fail of integrity portion:** deliberate forged evidence or false live-certification claim. Don't equate missing AWS resources with a student's dishonesty; separate package-only rubric from full live integration milestone.

## Live extension
To grade deployed platform integration, use `LIVE_ACCEPTANCE.md`; require independent human check of IAM, TLS, permitted and denied account reads, three distinct task IDs / same checkpoint, source-signed CloudWatch events, and pre/post banking ledger state. Absence is PENDING, not PASS.

## Instructor prompts
- Why does a valid token fail for account 9999?
- Who owns retry and durable incident state? (LangGraph, not CrewAI.)
- Can the agent invoke transfer tools? (No.)
- Is a hash-chain alone immutable? (No.)
- What does the claim `all_sources_verified` mean for ephemeral demo keys?
- What still separates a class demo from an enterprise SOC platform?
