# Gate A4 instructor implementation and evidence guide

## Invariants to enforce
- Gate A4 is a **private connectivity proof**, not an internet-available MCP offering.
- All accounts/transfers are synthetic. Preserve current RDS contents; never reseed/delete during A4.
- New services are distinct Fargate services; no ten-container-per-task limitation applies.
- CrewAI and LangGraph are deliberately **not introduced here**; those remain Gate C, with CrewAI handling coordination and LangGraph owning durable incident lifecycle. Pydantic v2 contracts and audit schema are inherited from A3.
- Test role creation and privilege verification before smoke tests. The provisioning task receives admin credentials only for one execution; the running bank adapter does not.
- The base app's legacy HTTP ALB remains unmodified; its public/classroom `/v1/transfers` endpoint is an unresolved hardening issue, not fixed by private MCP network controls.

## Live acceptance evidence
Record `aws cloudformation describe-stacks` status, ECS service desired/running counts, SG rules, Route53 Cloud Map name resolution, RDS metadata, one-off task exit codes, exact CloudWatch success markers, sample scrubbed audit event with matching correlation IDs across MCP and adapter, and account balance before and after task replacement. Do not include secrets, account numbers from real systems, or raw request payloads.

## Security limitations and follow-up
1. Shared static service token and HTTP over VPC inside A4; use TLS/mTLS + OIDC and OPA in Gate B.
2. Single service replica each, no circuit-breaker soak test or Multi-AZ resiliency claim. Increase after Gate B.
3. Cloud Map TTL A records may briefly point at replaced tasks; retry after DNS convergence.
4. Database reader grant restricts SQL verbs; unlike a full account-scoped authorization policy it can read all synthetic accounts. Implement subject-scoped authorization before serving real users.
5. Existing RDS `seir_app` master account remains in the legacy Lab03 banking service. A4 does not remediate it.
6. Lambda/CloudTrail/GuardDuty etc. are not deployed by A4; focus is MCP private networking and CloudWatch correlation.

## Mark Jira only when students prove live AWS acceptance
Template/YAML parse, scripts syntax and unit tests are design-time. The deliverable should be marked **ready for deployment**, not 'successfully deployed' until real service tasks and smoke logs are seen.
