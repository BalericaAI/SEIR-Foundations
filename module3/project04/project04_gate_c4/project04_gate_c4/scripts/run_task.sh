#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}" "${ECS_CLUSTER_ARN:?}" "${PRIVATE_SUBNET_A:?}" "${TASK_SG:?set from CloudFormation output}"
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || { echo 'Wrong AWS account' >&2; exit 2; }
[[ $# -ge 1 ]] || { echo 'Usage: run_task.sh provision|migrate|start|inspect|resume [args...]' >&2; exit 2; }
mode=$1; shift
case "$mode" in
 provision) task_key=ProvisionTask; args=(workflows.bootstrap) ;;
 migrate) task_key=IncidentTask; args=(workflows.pg_cli migrate) ;;
 start|inspect|resume) task_key=IncidentTask; args=(workflows.pg_cli "$mode" "$@") ;;
 *) echo 'Unknown mode' >&2; exit 2;;
esac
stack=${C4_STACK:-seir-m3-project04-c4}
task=$(aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$stack" \
  --query "Stacks[0].Outputs[?OutputKey=='$task_key'].OutputValue|[0]" --output text)
[[ "$task" != None && -n "$task" ]] || { echo 'Stack output missing' >&2; exit 2; }
# Supply command as JSON safely (no shell evaluation).
json=$(python3 - "${args[@]}" <<'PY'
import json,sys
print(json.dumps({'containerOverrides':[{'name':'incident','command':['python','-m',*sys.argv[1:]]}]}))
PY
)
arn=$(aws ecs run-task --region "$AWS_REGION" --cluster "$ECS_CLUSTER_ARN" \
 --task-definition "$task" --launch-type FARGATE --count 1 \
 --network-configuration "awsvpcConfiguration={subnets=[$PRIVATE_SUBNET_A],securityGroups=[$TASK_SG],assignPublicIp=DISABLED}" \
 --overrides "$json" --query 'tasks[0].taskArn' --output text)
[[ "$arn" != None && -n "$arn" ]] || { echo 'ECS RunTask failed' >&2; exit 1; }
aws ecs wait tasks-stopped --region "$AWS_REGION" --cluster "$ECS_CLUSTER_ARN" --tasks "$arn"
code=$(aws ecs describe-tasks --region "$AWS_REGION" --cluster "$ECS_CLUSTER_ARN" --tasks "$arn" \
 --query 'tasks[0].containers[0].exitCode' --output text)
printf 'Task: %s\nExit code: %s\n' "$arn" "$code"
[[ "$code" == 0 ]] || exit 1
