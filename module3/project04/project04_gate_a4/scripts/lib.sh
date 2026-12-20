#!/usr/bin/env bash
set -euo pipefail
AWS_REGION="${AWS_REGION:-us-east-1}"
BASE_STACK="${BASE_STACK:-seir-m3-lab03-gate02}"
A4_STACK="${A4_STACK:-seir-m3-project04-a4}"
A4_ECR_MCP="${A4_ECR_MCP:-seir-project04-mcp-a4}"
A4_ECR_BANK="${A4_ECR_BANK:-seir-project04-bank-a4}"

require_account() {
  local actual
  actual="$(aws sts get-caller-identity --query Account --output text)"
  if [[ -z "${CONFIRM_ACCOUNT_ID:-}" || "$actual" != "$CONFIRM_ACCOUNT_ID" ]]; then
    echo "Account confirmation failed. actual=$actual" >&2; exit 2
  fi
}

base_output() {
  aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$BASE_STACK" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text
}
a4_output() {
  aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$A4_STACK" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text
}
validate_output() { [[ -n "$1" && "$1" != None ]] || { echo "Missing stack output: $2" >&2; exit 2; }; }
load_base() {
  CLUSTER_ARN="$(base_output ClusterName)"
  PRIVATE_A="$(base_output PrivateSubnetA)"
  PRIVATE_B="$(base_output PrivateSubnetB)"
  DB_HOST="$(base_output DatabaseEndpoint)"
  DB_ADMIN_SECRET="$(base_output DbSecretArn)"
  for n in CLUSTER_ARN PRIVATE_A PRIVATE_B DB_HOST DB_ADMIN_SECRET; do validate_output "${!n}" "$n"; done
  VPC_ID="$(aws ec2 describe-subnets --region "$AWS_REGION" --subnet-ids "$PRIVATE_A" --query 'Subnets[0].VpcId' --output text)"
  DB_SG="$(aws cloudformation describe-stack-resource --region "$AWS_REGION" --stack-name "$BASE_STACK" --logical-resource-id DatabaseSecurityGroup --query 'StackResourceDetail.PhysicalResourceId' --output text)"
  validate_output "$VPC_ID" VPC_ID
  validate_output "$DB_SG" DB_SG
}

run_private_task() {
  local definition="$1" group="$2" a b security task exit_code last
  a="$(a4_output PrivateSubnetA)"; b="$(a4_output PrivateSubnetB)"; security="$(a4_output "$group")"
  task="$(aws ecs run-task --region "$AWS_REGION" --cluster "$(a4_output ClusterArn)" \
    --launch-type FARGATE --task-definition "$definition" \
    --network-configuration "awsvpcConfiguration={subnets=[$a,$b],securityGroups=[$security],assignPublicIp=DISABLED}" \
    --query 'tasks[0].taskArn' --output text)"
  validate_output "$task" task
  echo "Task: $task"
  aws ecs wait tasks-stopped --region "$AWS_REGION" --cluster "$(a4_output ClusterArn)" --tasks "$task"
  exit_code="$(aws ecs describe-tasks --region "$AWS_REGION" --cluster "$(a4_output ClusterArn)" --tasks "$task" --query 'tasks[0].containers[0].exitCode' --output text)"
  last="$(aws ecs describe-tasks --region "$AWS_REGION" --cluster "$(a4_output ClusterArn)" --tasks "$task" --query 'tasks[0].stoppedReason' --output text)"
  echo "exitCode=$exit_code stoppedReason=$last"
  [[ "$exit_code" == 0 ]] || { echo "One-off task failed; inspect CloudWatch logs" >&2; exit 1; }
}
