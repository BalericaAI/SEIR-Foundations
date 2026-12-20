#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}" "${IMAGE_URI:?must be immutable ECR URI @sha256}" "${VPC_ID:?}" "${PRIVATE_SUBNET_A:?}" "${PRIVATE_SUBNET_B:?}" "${ECS_CLUSTER_ARN:?}"
[[ "${ACK_C4_COSTS:-}" == yes ]] || { echo 'ACK_C4_COSTS=yes required' >&2; exit 2; }
[[ "$IMAGE_URI" == *@sha256:* ]] || { echo 'IMAGE_URI must be pinned by digest' >&2; exit 2; }
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || { echo 'Wrong AWS account' >&2; exit 2; }
stack=${C4_STACK:-seir-m3-project04-c4}
if aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$stack" >/dev/null 2>&1; then
  echo 'Stack exists; refuse implicit overwrite of persistent workflow RDS' >&2; exit 2
fi
aws cloudformation validate-template --region "$AWS_REGION" --template-body file://infra/c4.yaml >/dev/null
aws cloudformation deploy --region "$AWS_REGION" --stack-name "$stack" --template-file infra/c4.yaml \
  --capabilities CAPABILITY_IAM --parameter-overrides \
  "VpcId=$VPC_ID" "PrivateSubnetA=$PRIVATE_SUBNET_A" "PrivateSubnetB=$PRIVATE_SUBNET_B" \
  "ClusterArn=$ECS_CLUSTER_ARN" "ImageUri=$IMAGE_URI"
echo 'Stack created. First run scripts/run_task.sh provision, then migrate.'
