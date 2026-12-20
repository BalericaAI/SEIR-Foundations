#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}"
[[ "${ACK_RETIRE_A4_MCP:-}" == yes && "${ACK_B3_POSITIVE_TEST_PASSED:-}" == yes && "${ACK_B3_NEGATIVE_TEST_PASSED:-}" == yes ]] || { echo 'Set ACK_RETIRE_A4_MCP=yes, ACK_B3_POSITIVE_TEST_PASSED=yes and ACK_B3_NEGATIVE_TEST_PASSED=yes after testing' >&2; exit 2; }
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || { echo 'AWS account mismatch' >&2; exit 2; }
A4_STACK=${A4_STACK:-seir-m3-project04-a4}
B3_STACK=${B3_STACK:-seir-m3-project04-b3}
output(){ aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$1" --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue|[0]" --output text; }
cluster=$(output "$B3_STACK" ClusterArn)
b3=$(output "$B3_STACK" GatewayServiceName)
legacy=$(output "$A4_STACK" McpServiceName)
running=$(aws ecs describe-services --region "$AWS_REGION" --cluster "$cluster" --services "$b3" --query 'services[0].runningCount' --output text)
[[ "$running" -ge 1 ]] || { echo 'B3 gateway not running; refusing A4 retirement' >&2; exit 2; }
aws ecs update-service --region "$AWS_REGION" --cluster "$cluster" --service "$legacy" --desired-count 0 >/dev/null
aws ecs wait services-stable --region "$AWS_REGION" --cluster "$cluster" --services "$legacy"
echo 'A4 MCP scaled to zero. Warning: this deliberately drifts the A4 CloudFormation DesiredCount=1; reconcile before future A4 stack updates.'
