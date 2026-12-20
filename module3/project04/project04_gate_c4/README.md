# SEIR Foundations — Module 3 / Project 04 / Gate C4
## ECS Fargate + LangGraph PostgreSQL checkpoint recovery

**Status:** Implementation package for deployment and classroom verification; NOT a confirmed AWS deployment. Jira M3-5 / Gate C4. Synthetic incidents only.

### Core invariant
- LangGraph is the sole lifecycle controller (checkpoint, human interrupt, resume).
- CrewAI runs as a bounded specialist-report producer when explicitly selected; default `deterministic` makes the exercise repeatable. `crewai` requires building with `--build-arg ENABLE_CREWAI=true`, a properly scoped model identity, and provider validation.
- Pydantic validates events, reports, and review decisions.
- No MCP tool or agent may update the bank ledger. The incident Fargate task has **no bank RDS security-group access, banking database credentials, or banking API tools**.
- The workflow checkpointer has its **own private RDS PostgreSQL database instance** with a dedicated `workflow_app` role. The database master credential exists only in a one-off provisioning task.
- ECS operator actions use AWS IAM `RunTask`; the **human reviewer string is NOT itself verified** in this gate. Before accepting human approval for actual remediation, implement signed operator identity + policy checks. This gate only approves case closure; it never executes remediation or money movement.

### Topology

```text
Authorized AWS operator (IAM) -- ECS RunTask --> C4 Fargate one-off process
                                                       |
                                                       v
                                           LangGraph StateGraph
                                                       |
                                 +---------------------+------------------+
                                 |                                        |
                         C2 bounded specialists                   PostgresSaver
                         deterministic or CrewAI                         |
                                 |                             separate RDS instance
                         Pydantic report                      seir_workflows / workflow_app

B3 private MCP/OPA bank access continues to exist independently. C4's validated
fixture investigation is not yet a live MCP evidence ingestion pipeline.
```

**Why one-off tasks?** No publicly reachable C4 API is needed for a first durable-state lab. Start, inspect, and resume each launch a fresh isolated ECS task. Logs go to CloudWatch. Checkpoints survive task replacement.

### Prerequisites
- Lab 03 and B3 are already provisioned and independently validated.
- AWS CLI v2, Docker with linux/amd64 support, Python 3.11+; private subnets can retrieve ECR images/Secrets Manager and publish CloudWatch logs (existing NAT or VPC endpoints).
- IAM access for provisioning RDS, IAM roles, Secrets Manager, ECS, and ECR in a **dedicated lab account**.
- Use only synthetic events. RDS and logging cost money. Stack deletion creates a final RDS snapshot; monitor snapshot storage charges.

### 1. Run local contract tests

```bash
python -m pip install -r requirements.txt
pytest -q
python -m compileall -q common crews workflows
bash -n scripts/*.sh
```

### 2. Build and push immutable image

```bash
export AWS_REGION=us-east-1
export CONFIRM_ACCOUNT_ID='YOUR_12_DIGIT_ACCOUNT_ID'
export ACK_C4_IMAGE=yes
bash scripts/build_push.sh
# Copy returned digest-pinned IMAGE_URI value:
export IMAGE_URI='ACCOUNT.dkr.ecr.REGION.amazonaws.com/seir-m3-project04-c4@sha256:...'
```

### 3. Discover your existing Lab03 cluster / VPC / private subnets

```bash
export C4_STACK=seir-m3-project04-c4
export VPC_ID='vpc-...'
export PRIVATE_SUBNET_A='subnet-...'
export PRIVATE_SUBNET_B='subnet-...'
export ECS_CLUSTER_ARN='arn:aws:ecs:REGION:ACCOUNT:cluster/...'
export ACK_C4_COSTS=yes
bash scripts/deploy.sh
```

The CloudFormation template creates a **new private RDS** with managed master password, dedicated app secret, separate provision/runtime roles, a private egress-restricted ECS task SG, and log group. No ALB or public ingress. CloudFormation `DeletionPolicy: Snapshot` protects checkpoint DB contents on stack deletion (not a substitute for backups).

### 4. Bootstrap the role, then install checkpoint schema

```bash
export TASK_SG='sg-...' # C4 stack TaskSecurityGroup output
bash scripts/run_task.sh provision
bash scripts/run_task.sh migrate
```

The privileged provisioning task has the RDS master password; normal incident task has *only* workflow_app password. RunTask IAM permissions on ProvisionTask must be **instructor-only**.

### 5. Demonstrate persistent state after ECS process replacement

```bash
bash scripts/run_task.sh start --event fixtures/incident.json --mode deterministic
bash scripts/run_task.sh inspect --incident-id eb5e6a8c-e025-4515-90be-24130246a9e7
# Start and inspect each run as separate ECS tasks. The HIGH incident must be paused.
bash scripts/run_task.sh resume --incident-id eb5e6a8c-e025-4515-90be-24130246a9e7 \
  --reject --reviewer instructor --rationale 'Need independent evidence'
bash scripts/run_task.sh inspect --incident-id eb5e6a8c-e025-4515-90be-24130246a9e7
```

**Student evidence:** three distinct ECS task ARNs, incident UUID, checkpoint state before and after resumption, logs, no financial actions, and confirmation the workflow RDS remains available. The demo incident UUID can start only once. Use a new UUID for reruns; never delete checkpoints to make a successful result look new.

### Operational cautions / limitations
1. For this educational release the CLI uses a per-incident advisory lock to serialize concurrent CLI writers. The checkpointer preserves transitions, but this does not block other, unauthorized code paths; the CLI uses a cooperative PostgreSQL advisory lock per incident to serialize its own writers. This does not prevent deliberately bypassing the CLI or direct checkpoint DB writes; restrict roles and use authenticated approval workflows before production.
2. Existing C2 report generation is deterministic by default; live CrewAI model, B3 MCP evidence ingestion, actual IdP bearer integration, OPA adjudication of closure, and authenticated human reviewer binding are **not completed** in this gate. Do not claim those as passing.
3. `PostgresSaver.setup()` is migration only. Run migrations once before starting the workflow.
4. Persisted state is operational recovery, not an immutable audit log. Add immutable S3 evidence, correlation logs, and approvals under Project 04 Gate D.
5. Pydantic-validated incident evidence in C4 is synthetic. Financial ledger remains entirely separate.
6. The incident runtime is not accessible from the internet, by design. Creating public incident APIs would require complete OIDC+OPA+TLS controls.
7. No generic destroy script provided: deletion of RDS stack/snapshots requires deliberate instructor review.

### Definition of Done (must be measured in AWS)
- [ ] IAM account and resource scope confirmed.
- [ ] C4 stack deployment successful and checkpoint RDS private/encrypted.
- [ ] Provision task exits 0; migration outputs CHECKPOINT_SCHEMA_READY.
- [ ] Start task stops 0 with AWAITING_REVIEW, inspect task (different ARN) reads same thread.
- [ ] Resume task stops 0 with REJECTED and shows `actions_executed=[]`.
- [ ] Terminal resume and duplicate start rejected.
- [ ] Checkpoint task SG cannot access banking RDS/port 5432; runtime task has no master secret.
- [ ] Live optional CrewAI/MCP/OPA integration separately demonstrated before declaring full integration.
