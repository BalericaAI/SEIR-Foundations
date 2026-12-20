#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/lib.sh
require_account
[[ "${ACK_DELETE_A4:-}" == yes ]] || { echo 'ACK_DELETE_A4=yes required' >&2; exit 2; }
[[ "${ACK_READER_ROLE_PERSISTS:-}" == yes ]] || { echo 'ACK_READER_ROLE_PERSISTS=yes required: role is left in existing RDS' >&2; exit 2; }
aws cloudformation delete-stack --region "$AWS_REGION" --stack-name "$A4_STACK"
aws cloudformation wait stack-delete-complete --region "$AWS_REGION" --stack-name "$A4_STACK"
for repo in "$A4_ECR_MCP" "$A4_ECR_BANK"; do
  aws ecr delete-repository --region "$AWS_REGION" --repository-name "$repo" --force >/dev/null
done
echo 'A4 stack and dedicated ECR repos deleted. Lab03 and database unchanged.'
echo 'The seir_bank_reader DB role remains: disable/revoke manually if retiring the lab.'
