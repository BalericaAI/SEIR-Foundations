# Instructor Guide — Gate B2

**Teaching objective:** authentication != authorization. A correctly signed token does not authorize arbitrary account access.

## Exercises

1. Demonstrate correct RS256 JWT access token for audience `MCP_AUDIENCE`; verify `tools/call` succeeds under a mocked or local OPA server.
2. Replay the same token for account 9999; expect 403 despite valid signature.
3. Change JWT audience or issuer; expect 401.
4. Send unknown `transfer_funds` tool; expect 400 before contacting MCP.
5. Stop OPA, or return JSON `{}` from policy API; expect 503 fail-closed.
6. Demonstrate a `roles: ["admin"]` tool argument never becomes an identity claim; request is rejected.
7. Inspect B2 audit stream: unique correlation IDs and reason codes; no JWT, shared secret, raw SQL, financial records.
8. Verify the upstream service's network path is accessible only from the authorization proxy. Accessing it directly is an automatic security-gate failure.

## Scoring

- 20% JWT signature + claim validation
- 25% OPA resource-specific decisions
- 20% non-bypassable network architecture
- 15% negative tests and fail-closed behavior
- 10% Pydantic strict contracts
- 10% audit trace and interview-ready demonstration

## Notes

- **No real transfers, no real banking data**. Maintain the earlier A4 test environment.
- B2's proof-of-concept uses signed JWT account lists. For large account populations, design claims to refer to an authorization service rather than embedding large entitlements in JWTs.
- Require current, trusted issuer signing keys; handle JWKS key rotation explicitly at B3.
- Do not log token payloads or user identifiers; the demonstrator currently logs `subject_present` boolean only.
- No CrewAI or LangGraph are introduced at B2. Their responsibilities remain assigned to Gate C.
- Legacy ALB exposure requires separate mitigation.
