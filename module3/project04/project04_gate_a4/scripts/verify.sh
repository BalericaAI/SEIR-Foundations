#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/lib.sh
require_account
mcp="$(a4_output McpServiceName)"; bank="$(a4_output BankServiceName)"; cluster="$(a4_output ClusterArn)"
for svc in "$mcp" "$bank"; do
  state="$(aws ecs describe-services --region "$AWS_REGION" --cluster "$cluster" --services "$svc" --query 'services[0].[desiredCount,runningCount]' --output text)"
  echo "$svc desired/running: $state"
  [[ "$state" == $'1\t1' ]] || { echo 'service not ready' >&2; exit 1; }
done
run_private_task "$(a4_output VerifyTaskArn)" BankSG
run_private_task "$(a4_output SmokeTaskArn)" SmokeSG
echo 'A4_VERIFICATION_OK (inspect evidence in CloudWatch)'
