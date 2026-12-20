#!/usr/bin/env bash
# Read-only infrastructure inspection: will not call RunTask, UpdateService, or change security groups.
set -euo pipefail
: "${AWS_REGION:?Set AWS_REGION}" "${CONFIRM_ACCOUNT_ID:?Set account ID}"
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || { echo 'AWS account mismatch' >&2; exit 2; }
B3_STACK=${B3_STACK:-seir-m3-project04-b3}
A4_STACK=${A4_STACK:-seir-m3-project04-a4}
output(){ aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$1" --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue|[0]" --output text; }
cluster=$(output "$B3_STACK" ClusterArn)
for name in GatewayServiceName BankServiceName; do
 service=$(output "$B3_STACK" "$name")
 counts=$(aws ecs describe-services --region "$AWS_REGION" --cluster "$cluster" --services "$service" --query 'services[0].[desiredCount,runningCount]' --output text)
 echo "$name desired/running: $counts"
 [[ $(awk '{print $2}' <<< "$counts") -ge 1 ]] || { echo 'B3 service not running' >&2; exit 3; }
done
legacy=$(output "$A4_STACK" McpServiceName)
count=$(aws ecs describe-services --region "$AWS_REGION" --cluster "$cluster" --services "$legacy" --query 'services[0].runningCount' --output text)
[[ "$count" == 0 ]] || { echo "FAIL: A4 bypass remains ($count tasks)" >&2; exit 4; }
echo 'A4 MCP service count zero. Additional ingress/egress review required.'
for sg_name in GatewaySG BankSG ClientSG; do
 sg=$(output "$B3_STACK" "$sg_name")
 if [[ "$sg" == None || -z "$sg" ]]; then
   # Not every template revision exports all SG outputs: fallback to describe-stack-resource.
   sg=$(aws cloudformation describe-stack-resource --stack-name "$B3_STACK" --logical-resource-id "$sg_name" --region "$AWS_REGION" --query StackResourceDetail.PhysicalResourceId --output text)
 fi
 aws ec2 describe-security-groups --region "$AWS_REGION" --group-ids "$sg" --query 'SecurityGroups[0].{GroupId:GroupId,Ingress:IpPermissions,Egress:IpPermissions}' --output json
 done
cat <<'EOF'
Manual security review required: confirm no public task IP, no ingress to :8001/:8181, source SG on :8000, only gateway SG to :8765, only bank SG to RDS 5432.
Also independently test TLS hostname/chain, live IdP allowed/denied reads, no token passthrough, OPA fail-closed, CloudWatch correlation, and SELECT-only DB account.
EOF
