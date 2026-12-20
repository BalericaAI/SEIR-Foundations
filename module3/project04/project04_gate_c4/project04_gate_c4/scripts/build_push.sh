#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}"
[[ "${ACK_C4_IMAGE:-}" == yes ]] || { echo 'Set ACK_C4_IMAGE=yes' >&2; exit 2; }
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || exit 2
repo=${C4_REPO:-seir-m3-project04-c4}
if ! aws ecr describe-repositories --region "$AWS_REGION" --repository-names "$repo" >/dev/null 2>&1; then
 aws ecr create-repository --region "$AWS_REGION" --repository-name "$repo" --image-tag-mutability IMMUTABLE --image-scanning-configuration scanOnPush=true >/dev/null
fi
reg="$actual.dkr.ecr.$AWS_REGION.amazonaws.com"
aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$reg" >/dev/null
docker build --platform linux/amd64 -t "$reg/$repo:c4" .
docker push "$reg/$repo:c4"
sha=$(aws ecr describe-images --region "$AWS_REGION" --repository-name "$repo" --image-ids imageTag=c4 --query 'imageDetails[0].imageDigest' --output text)
echo "IMAGE_URI=$reg/$repo@$sha"
