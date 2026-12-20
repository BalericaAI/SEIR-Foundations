# Gate B4 — Instructor and evaluation guide

The lab is deliberately defensive. Use synthetic accounts 1001/1002 and a dedicated AWS sandbox. Do not attempt denial-of-service, real exploitation, money movement, or database modification as a negative test. Test OPA outages only on owned disposable lab workloads and coordinate any ECS service interruption.

## Evaluation rubric (100 points)

| Assessment | Points |
|---|---:|
| JWT verification and invalid-token denial | 20 |
| OPA scoped access; fail closed on outage/malformed result | 20 |
| No backend bypass and correct SG/IAM isolation | 20 |
| TLS verification and secure service identity | 15 |
| Pydantic contracts, error handling and no token passthrough | 10 |
| Redacted evidence, correlation and signed incident report | 15 |

**Critical failure:** Any financial write capability exposed through MCP, direct public MCP route, acceptance of unsigned/wrong-audience JWT, bypass of OPA, exposed secret or unprotected banking read endpoint. Such failures block completion regardless of point score.

## Required evidence

- Local test JUnit XML hash and Pydantic summary manifest.
- OPA test transcript and policy commit SHA.
- AWS account/region, B3 stack identifiers (redacted where required), private security group rules and active service task counts.
- Screenshot or sanitized terminal record of valid and denied account-scoped requests with matching correlation IDs.
- Demonstrated A4 legacy MCP count zero after successful B3 cutover.
- TLS CA trust and hostname verification evidence; certificate expiration date.
- Human-reviewed risk assessment, remediation owner and any exceptions.

The `b4_verify_aws_readonly.sh` script inspects settings; it is not a substitute for a penetration test or proof that traffic cannot traverse unexpected paths. Grade actual live evidence independently.
