#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/lib.sh
require_account
[[ "${ACK_A4_PRIVATE_ONLY:-}" == yes ]] || { echo 'ACK_A4_PRIVATE_ONLY=yes required' >&2; exit 2; }
[[ "${ACK_SYNTHETIC_ONLY:-}" == yes ]] || { echo 'ACK_SYNTHETIC_ONLY=yes required' >&2; exit 2; }
load_base
if aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$A4_STACK" >/dev/null 2>&1; then
  echo "A4 stack $A4_STACK already exists; inspect it before deploying" >&2; exit 2
fi
for repo in "$A4_ECR_MCP" "$A4_ECR_BANK"; do
  if aws ecr describe-repositories --region "$AWS_REGION" --repository-names "$repo" >/dev/null 2>&1; then
    echo "ECR repo exists: $repo. Refusing to overwrite images." >&2; exit 2
  fi
done
[[ "$(command -v docker || true)" ]] || { echo 'Docker required for build' >&2; exit 2; }
aws ecr create-repository --region "$AWS_REGION" --repository-name "$A4_ECR_MCP" \
  --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true >/dev/null
aws ecr create-repository --region "$AWS_REGION" --repository-name "$A4_ECR_BANK" \
  --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true >/dev/null
registry="$(aws sts get-caller-identity --query Account --output text).dkr.ecr.$AWS_REGION.amazonaws.com"
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$registry" >/dev/null
for item in "mcp:$A4_ECR_MCP:Dockerfile.mcp" "bank:$A4_ECR_BANK:Dockerfile.bank-read"; do
  IFS=: read -r name repo dockerfile <<< "$item"
  docker build --platform linux/amd64 -f "$dockerfile" -t "$registry/$repo:a4" .
  docker push "$registry/$repo:a4"
done
mcp_digest="$(aws ecr describe-images --region "$AWS_REGION" --repository-name "$A4_ECR_MCP" --image-ids imageTag=a4 --query 'imageDetails[0].imageDigest' --output text)"
bank_digest="$(aws ecr describe-images --region "$AWS_REGION" --repository-name "$A4_ECR_BANK" --image-ids imageTag=a4 --query 'imageDetails[0].imageDigest' --output text)"
aws cloudformation validate-template --region "$AWS_REGION" --template-body file://infra/a4.yaml >/dev/null
aws cloudformation deploy --region "$AWS_REGION" --stack-name "$A4_STACK" --template-file infra/a4.yaml \
  --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset \
  --parameter-overrides "VpcId=$VPC_ID" "PrivateSubnetA=$PRIVATE_A" "PrivateSubnetB=$PRIVATE_B" \
  "ClusterArn=$CLUSTER_ARN" "DatabaseEndpoint=$DB_HOST" "DatabaseSecurityGroupId=$DB_SG" \
  "DatabaseAdminSecretArn=$DB_ADMIN_SECRET" \
  "McpImage=$registry/$A4_ECR_MCP@$mcp_digest" "BankImage=$registry/$A4_ECR_BANK@$bank_digest"
echo "A4 stack deployed. Next: ACK_PROVISION_READER=yes bash scripts/provision.sh"
