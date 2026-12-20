#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}"
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || exit 2
BASE_STACK=${BASE_STACK:-seir-m3-lab03-gate02}
A4_STACK=${A4_STACK:-seir-m3-project04-a4}
B3_STACK=${B3_STACK:-seir-m3-project04-b3}
output(){ aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$1" --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue|[0]" --output text; }
cluster=$(output "$B3_STACK" ClusterArn)
for service in "$(output "$B3_STACK" GatewayServiceName)" "$(output "$B3_STACK" BankServiceName)"; do
  aws ecs describe-services --region "$AWS_REGION" --cluster "$cluster" --services "$service" \
    --query 'services[0].{name:serviceName,desired:desiredCount,running:runningCount,status:status}' --output table
  count=$(aws ecs describe-services --region "$AWS_REGION" --cluster "$cluster" --services "$service" --query 'services[0].runningCount' --output text)
  [[ "$count" -ge 1 ]] || { echo "Service $service not healthy" >&2; exit 3; }
done
legacy=$(output "$A4_STACK" McpServiceName)
count=$(aws ecs describe-services --region "$AWS_REGION" --cluster "$cluster" --services "$legacy" --query 'services[0].runningCount' --output text)
if [[ "$count" != 0 ]]; then
  echo "BLOCKER: legacy A4 MCP service still has $count running task(s), bypass remains" >&2;exit 4
fi
printf '%s\n' 'Infrastructure and legacy retirement checks passed.' \
  'Still required: IdP-issued positive/negative token tests, MCP tools calls, TLS hostname validation, OPA denial and audit correlation.'
