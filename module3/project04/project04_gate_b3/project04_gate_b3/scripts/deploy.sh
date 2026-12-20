#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}" "${MCP_ISSUER:?}" "${MCP_AUDIENCE:?}" "${MCP_JWKS_URL:?}"
[[ "${ACK_B3_PRIVATE_ONLY:-}" == yes ]] || { echo 'ACK_B3_PRIVATE_ONLY=yes required' >&2; exit 2; }
[[ "${ACK_SYNTHETIC_ONLY:-}" == yes ]] || { echo 'ACK_SYNTHETIC_ONLY=yes required' >&2; exit 2; }
[[ "$MCP_ISSUER" == https://* && "$MCP_JWKS_URL" == https://* ]] || { echo 'Issuer and JWKS must both be HTTPS' >&2; exit 2; }
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || { echo 'AWS account mismatch' >&2; exit 2; }
BASE_STACK=${BASE_STACK:-seir-m3-lab03-gate02}
A4_STACK=${A4_STACK:-seir-m3-project04-a4}
B3_STACK=${B3_STACK:-seir-m3-project04-b3}
B3_TLS_SECRET_NAME=${B3_TLS_SECRET_NAME:-seir/m3/project04/b3/classroom-tls}
if aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$B3_STACK" >/dev/null 2>&1; then
  echo 'B3 stack already exists; inspect resources before modifying' >&2; exit 2
fi
output(){ aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$1" --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue|[0]" --output text; }
resource(){ aws cloudformation describe-stack-resource --region "$AWS_REGION" --stack-name "$1" --logical-resource-id "$2" --query StackResourceDetail.PhysicalResourceId --output text; }
VPC_ID=$(resource "$BASE_STACK" Vpc)
SUB_A=$(output "$A4_STACK" PrivateSubnetA)
SUB_B=$(output "$A4_STACK" PrivateSubnetB)
CLUSTER=$(output "$A4_STACK" ClusterArn)
DB_HOST=$(resource "$BASE_STACK" Database)
DB_HOST=$(aws rds describe-db-instances --region "$AWS_REGION" --db-instance-identifier "$DB_HOST" --query 'DBInstances[0].Endpoint.Address' --output text)
DB_SG=$(resource "$BASE_STACK" DatabaseSecurityGroup)
READER=$(resource "$A4_STACK" ReaderSecret)
TOKEN=$(resource "$A4_STACK" SharedToken)
CURSOR=$(resource "$A4_STACK" CursorSecret)
TLS_ARN=$(aws secretsmanager describe-secret --region "$AWS_REGION" --secret-id "$B3_TLS_SECRET_NAME" --query ARN --output text)
[[ -n "$TLS_ARN" && "$TLS_ARN" != None ]] || { echo 'Create TLS secret first using scripts/create_lab_tls_secret.sh' >&2; exit 2; }
for name in seir-m3-project04-b3-gateway seir-m3-project04-b3-bank seir-m3-project04-b3-opa; do
  if aws ecr describe-repositories --region "$AWS_REGION" --repository-names "$name" >/dev/null 2>&1; then
    echo "ECR repository $name already exists; inspect and clean only after confirming ownership" >&2; exit 2
  fi
done
command -v docker >/dev/null || { echo 'Docker required' >&2; exit 2; }
aws cloudformation validate-template --region "$AWS_REGION" --template-body file://infra/b3.yaml >/dev/null
reg="$actual.dkr.ecr.$AWS_REGION.amazonaws.com"
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$reg" >/dev/null
for component in gateway bank opa; do
 repo="seir-m3-project04-b3-$component"
 aws ecr create-repository --region "$AWS_REGION" --repository-name "$repo" --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true >/dev/null
 docker build --platform linux/amd64 -f "Dockerfile.$component" -t "$reg/$repo:b3" .
 docker push "$reg/$repo:b3"
done
image(){ local repo="seir-m3-project04-b3-$1"; local sha; sha=$(aws ecr describe-images --region "$AWS_REGION" --repository-name "$repo" --image-ids imageTag=b3 --query 'imageDetails[0].imageDigest' --output text); printf '%s/%s@%s' "$reg" "$repo" "$sha"; }
aws cloudformation deploy --region "$AWS_REGION" --stack-name "$B3_STACK" --template-file infra/b3.yaml \
  --capabilities CAPABILITY_IAM --parameter-overrides \
  "VpcId=$VPC_ID" "PrivateSubnetA=$SUB_A" "PrivateSubnetB=$SUB_B" "ClusterArn=$CLUSTER" \
  "DatabaseEndpoint=$DB_HOST" "DatabaseSecurityGroupId=$DB_SG" \
  "ReaderSecretArn=$READER" "SharedTokenArn=$TOKEN" "CursorSecretArn=$CURSOR" "TlsSecretArn=$TLS_ARN" \
  "GatewayImage=$(image gateway)" "BankImage=$(image bank)" "OpaImage=$(image opa)" \
  "McpIssuer=$MCP_ISSUER" "McpAudience=$MCP_AUDIENCE" "McpJwksUrl=$MCP_JWKS_URL"
printf '%s\n' 'Deployment submitted. Validate B3, then deliberately retire A4 legacy MCP service.'
