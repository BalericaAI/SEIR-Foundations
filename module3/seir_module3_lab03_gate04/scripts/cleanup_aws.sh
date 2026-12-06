#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:=us-east-1}"
: "${STACK_NAME:=seir-m3-lab03-gate02}"
: "${ECR_REPO:=seir-m3-lab03-gate02}"
[[ "$STACK_NAME" == 'seir-m3-lab03-gate02' && "$ECR_REPO" == 'seir-m3-lab03-gate02' ]] || { echo 'Unexpected resource names' >&2; exit 1; }
[[ "${ACK_PERMANENT_DELETE:-}" == yes ]] || { echo 'This deletes the RDS database and ALL synthetic ledger records. Set ACK_PERMANENT_DELETE=yes.' >&2; exit 1; }
ACCOUNT="$(aws sts get-caller-identity --region "$AWS_REGION" --query Account --output text)"
[[ "${CONFIRM_ACCOUNT_ID:-}" == "$ACCOUNT" ]] || { echo "Confirm AWS account by setting CONFIRM_ACCOUNT_ID=$ACCOUNT" >&2; exit 1; }
if aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$AWS_REGION" >/dev/null 2>&1; then
  aws cloudformation delete-stack --stack-name "$STACK_NAME" --region "$AWS_REGION"
  echo 'Waiting for CloudFormation stack deletion; this can take time, particularly for RDS and network interfaces.'
  aws cloudformation wait stack-delete-complete --stack-name "$STACK_NAME" --region "$AWS_REGION"
fi
if aws ecr describe-repositories --repository-names "$ECR_REPO" --region "$AWS_REGION" >/dev/null 2>&1; then
  TAGGED="$(aws ecr list-tags-for-resource --resource-arn "arn:aws:ecr:$AWS_REGION:$ACCOUNT:repository/$ECR_REPO" --region "$AWS_REGION" --query 'tags[?Key==`SEIRGate`].Value | [0]' --output text)"
  [[ "$TAGGED" == module3-lab03-gate02 ]] || { echo 'ECR repository ownership tag missing; refusing delete.' >&2; exit 1; }
  aws ecr delete-repository --repository-name "$ECR_REPO" --force --region "$AWS_REGION" >/dev/null
fi
echo 'Cleanup complete. Verify no unexpected billable resources remain in AWS console.'
