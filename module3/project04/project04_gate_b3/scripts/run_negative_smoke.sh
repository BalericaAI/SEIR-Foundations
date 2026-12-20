#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}"
[[ "$(aws sts get-caller-identity --query Account --output text)" == "$CONFIRM_ACCOUNT_ID" ]] || exit 2
B3_STACK=${B3_STACK:-seir-m3-project04-b3}
output(){ aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$B3_STACK" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue|[0]" --output text; }
cluster=$(output ClusterArn)
taskdef=$(output SmokeTaskArn)
sub_a=$(aws cloudformation describe-stack-resource --region "$AWS_REGION" --stack-name "${BASE_STACK:-seir-m3-lab03-gate02}" --logical-resource-id PrivateSubnetA --query StackResourceDetail.PhysicalResourceId --output text)
sub_b=$(aws cloudformation describe-stack-resource --region "$AWS_REGION" --stack-name "${BASE_STACK:-seir-m3-lab03-gate02}" --logical-resource-id PrivateSubnetB --query StackResourceDetail.PhysicalResourceId --output text)
sg=$(output ClientSG)
arn=$(aws ecs run-task --region "$AWS_REGION" --cluster "$cluster" --task-definition "$taskdef" --launch-type FARGATE   --network-configuration "awsvpcConfiguration={subnets=[$sub_a,$sub_b],securityGroups=[$sg],assignPublicIp=DISABLED}"   --query 'tasks[0].taskArn' --output text)
[[ -n "$arn" && "$arn" != None ]] || { echo 'RunTask failed' >&2; exit 2; }
aws ecs wait tasks-stopped --region "$AWS_REGION" --cluster "$cluster" --tasks "$arn"
code=$(aws ecs describe-tasks --region "$AWS_REGION" --cluster "$cluster" --tasks "$arn" --query 'tasks[0].containers[0].exitCode' --output text)
[[ "$code" == 0 ]] || { echo "Smoke task failed exitCode=$code; inspect CloudWatch" >&2; exit 3; }
echo 'B3 negative smoke task exited zero; inspect CloudWatch for B3_NEGATIVE_SMOKE_OK'
