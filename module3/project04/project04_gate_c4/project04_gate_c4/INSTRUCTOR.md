# Gate C4 — Instructor notes

**Learning outcome:** student proves a short-lived ECS task can checkpoint a LangGraph investigation to a private PostgreSQL database and retrieve/resume it from a replacement ECS task. CrewAI is a bounded analysis subroutine, LangGraph governs the lifecycle, and no financial writes exist in the task image.

**Approval boundary:** C4 uses AWS IAM to authorize the *RunTask* action, but `--reviewer` is a student-supplied string. It is not independently signed by an identity provider. Accept it only as a classroom demonstration of a human-review checkpoint, never as proof of a production-quality authenticated reviewer. To improve, require operator-specific signed approval records with immutable audit and OPA policy.

**Instructor roles:** Separate a provisioning role with `ecs:RunTask` on ProvisionTask from student/operator roles with `ecs:RunTask` limited to IncidentTask and `iam:PassRole` only on the matching task/execution roles. Do not give student roles `rds:ModifyDBInstance`, `secretsmanager:GetSecretValue` or access to the provision image override beyond intended interface.

**Grading (100 pts):** architecture and IAM isolation 25; schema migration and PostgresSaver 20; cross-task checkpoint and resume 30; negative controls 15; written evidence and cost/cleanup review 10.

**Security notes:** IncidentTask has runtime `workflow_app` credential, separate master credential accessible only to the one-off provision task. DB is single-AZ classroom workload. RDS managed master secret and app password must be independently rotated when operationalized. Secrets injection as environment variables may be visible to task operators with ECS Exec; restrict ECS Exec and task inspection accordingly. A master secret is never shipped to the incident container.

**Known incomplete tests:** LangGraph PostgresSaver and CrewAI are not installed in the packaging environment; end-to-end process restart and AWS integration remain student validation. No live MCP/B3 evidence acquisition or OPA decision invocation in C4 baseline. The next release should integrate MCP-driven evidence under an OIDC workload identity, not through a shared static service secret.
