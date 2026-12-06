#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${AWS_REGION:=us-east-1}"
: "${STACK_NAME:=seir-m3-lab03-gate02}"
: "${ECR_REPO:=seir-m3-lab03-gate02}"
[[ "${ACK_COSTS:-}" == "yes" ]] || { echo 'Set ACK_COSTS=yes after reviewing RDS/ALB/NAT/ECS ongoing charges.' >&2; exit 1; }
[[ "${GATE01_VALIDATED:-}" == "yes" ]] || { echo 'Validate Gate01 first; then set GATE01_VALIDATED=yes.' >&2; exit 1; }
[[ "$ECR_REPO" == "seir-m3-lab03-gate02" ]] || { echo 'Lab uses dedicated ECR repository; do not override ECR_REPO.' >&2; exit 1; }
[[ "$STACK_NAME" == "seir-m3-lab03-gate02" ]] || { echo 'Lab uses a dedicated stack name; do not override STACK_NAME.' >&2; exit 1; }
for cmd in aws docker python3; do command -v "$cmd" >/dev/null || { echo "$cmd is required" >&2; exit 1; }; done
[[ "${ALLOWED_CIDR:-}" =~ ^([0-9]{1,3}\.){3}[0-9]{1,3}/32$ ]] || { echo 'ALLOWED_CIDR must be the actual public IPv4/32.' >&2; exit 1; }
export ALLOWED_CIDR
python3 - <<'PY'
import ipaddress,os,sys
n=ipaddress.ip_network(os.environ['ALLOWED_CIDR'],strict=False)
if not isinstance(n,ipaddress.IPv4Network) or not n.is_global:
    sys.exit('ALLOWED_CIDR must be a public IPv4/32')
PY
ACCOUNT="$(aws sts get-caller-identity --region "$AWS_REGION" --query Account --output text)"
[[ "$ACCOUNT" =~ ^[0-9]{12}$ ]] || exit 1
echo "Deploying to AWS account $ACCOUNT in $AWS_REGION"
[[ "${CONFIRM_ACCOUNT_ID:-}" == "$ACCOUNT" ]] || { echo 'Set CONFIRM_ACCOUNT_ID to the printed account number before deploying.' >&2; exit 1; }
if aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$AWS_REGION" >/dev/null 2>&1; then
  echo 'Stack already exists. Gate02 is create-only to protect ledger state; use cleanup after explicit approval.' >&2
  exit 1
fi
if aws ecr describe-repositories --repository-names "$ECR_REPO" --region "$AWS_REGION" >/dev/null 2>&1; then
  echo 'Dedicated ECR repository already exists; refusing to repurpose or overwrite it.' >&2
  exit 1
fi
aws cloudformation validate-template --template-body file://infra/gate02.yaml --region "$AWS_REGION" >/dev/null
aws ecr create-repository --repository-name "$ECR_REPO" --region "$AWS_REGION" \
  --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true \
  --tags Key=SEIRGate,Value=module3-lab03-gate02 >/dev/null
REGISTRY="$ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com"
TAG="gate02-$(date -u +%Y%m%d%H%M%S)"
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$REGISTRY" >/dev/null
docker build --platform linux/amd64 -t "$REGISTRY/$ECR_REPO:$TAG" .
docker push "$REGISTRY/$ECR_REPO:$TAG"
DIGEST="$(aws ecr describe-images --repository-name "$ECR_REPO" --image-ids imageTag="$TAG" --region "$AWS_REGION" --query 'imageDetails[0].imageDigest' --output text)"
[[ "$DIGEST" == sha256:* ]] || { echo 'Image digest missing' >&2; exit 1; }
IMAGE_URI="$REGISTRY/$ECR_REPO@$DIGEST"
echo "Deploying CloudFormation with immutable image $IMAGE_URI"
aws cloudformation deploy --template-file infra/gate02.yaml --stack-name "$STACK_NAME" \
  --capabilities CAPABILITY_IAM --region "$AWS_REGION" \
  --parameter-overrides "ImageUri=$IMAGE_URI" "AllowedCidr=$ALLOWED_CIDR" \
  --tags SEIRGate=module3-lab03-gate02
printf '\nStack completed. Database schema is NOT initialized yet.\n'
echo 'Next: ACK_MIGRATE=yes bash scripts/migrate.sh'
