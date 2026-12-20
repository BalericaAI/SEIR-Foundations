#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}"
[[ "${ACK_B3_DELETE:-}" == yes ]] || { echo 'ACK_B3_DELETE=yes required; deletes only B3 stack, NOT ledger' >&2; exit 2; }
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || exit 2
B3_STACK=${B3_STACK:-seir-m3-project04-b3}
aws cloudformation delete-stack --region "$AWS_REGION" --stack-name "$B3_STACK"
aws cloudformation wait stack-delete-complete --region "$AWS_REGION" --stack-name "$B3_STACK"
echo 'B3 stack deleted. ECR images and lab TLS secret are retained for separate ownership-aware cleanup.'
echo 'A4 MCP service is NOT automatically reenabled; review authorization and its public/private network boundary first.'
