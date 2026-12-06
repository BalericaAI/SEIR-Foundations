#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:=us-east-1}"
: "${STACK_NAME:=seir-m3-lab03-gate02}"
[[ "$STACK_NAME" == 'seir-m3-lab03-gate02' ]] || exit 1
[[ "${ACK_MIGRATE:-}" == yes ]] || { echo 'Set ACK_MIGRATE=yes to initialize the disposable synthetic database.' >&2; exit 1; }
command -v aws >/dev/null
get_output() {
  aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$AWS_REGION" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text
}
CLUSTER="$(get_output ClusterName)"
TASK="$(get_output TaskDefinitionArn)"
S1="$(get_output PrivateSubnetA)"
S2="$(get_output PrivateSubnetB)"
SG="$(get_output TaskSecurityGroupId)"
for x in "$CLUSTER" "$TASK" "$S1" "$S2" "$SG"; do [[ "$x" != None && -n "$x" ]] || exit 1; done
TASK_ARN="$(aws ecs run-task --cluster "$CLUSTER" --task-definition "$TASK" --launch-type FARGATE \
  --platform-version LATEST --region "$AWS_REGION" \
  --network-configuration "awsvpcConfiguration={subnets=[$S1,$S2],securityGroups=[$SG],assignPublicIp=DISABLED}" \
  --overrides '{"containerOverrides":[{"name":"api","command":["python","-m","app.migrate"],"environment":[{"name":"CONFIRM_SYNTHETIC_DATABASE","value":"yes"}]}]}' \
  --query 'tasks[0].taskArn' --output text)"
[[ "$TASK_ARN" == arn:aws:ecs:* ]] || { echo 'Failed to launch migration task' >&2; exit 1; }
echo "Migration task: $TASK_ARN"
aws ecs wait tasks-stopped --cluster "$CLUSTER" --tasks "$TASK_ARN" --region "$AWS_REGION"
EXIT="$(aws ecs describe-tasks --cluster "$CLUSTER" --tasks "$TASK_ARN" --region "$AWS_REGION" --query 'tasks[0].containers[?name==`api`].exitCode | [0]' --output text)"
if [[ "$EXIT" != 0 ]]; then
  echo "Migration task failed (exit $EXIT). Inspect CloudWatch logs before proceeding." >&2
  exit 1
fi
echo 'Migration exit 0. Schema initialized; database contents persist across ECS replacements.'
