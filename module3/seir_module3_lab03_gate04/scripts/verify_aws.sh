#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:=us-east-1}"
: "${STACK_NAME:=seir-m3-lab03-gate02}"
[[ "$STACK_NAME" == 'seir-m3-lab03-gate02' ]] || exit 1
out() { aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$AWS_REGION" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue | [0]" --output text; }
ENDPOINT="$(out Endpoint)"; CLUSTER="$(out ClusterName)"; SERVICE="$(out ServiceName)"; TG="$(out TargetGroupArn)"; DB="$(out DatabaseId)"
echo '--- RDS public access and status ---'
aws rds describe-db-instances --db-instance-identifier "$DB" --region "$AWS_REGION" --query 'DBInstances[0].[DBInstanceStatus,PubliclyAccessible,StorageEncrypted,Engine]' --output table
PUBLIC="$(aws rds describe-db-instances --db-instance-identifier "$DB" --region "$AWS_REGION" --query 'DBInstances[0].PubliclyAccessible' --output text)"
[[ "$PUBLIC" == False ]] || { echo 'RDS is unexpectedly public' >&2; exit 1; }
ENCRYPTED="$(aws rds describe-db-instances --db-instance-identifier "$DB" --region "$AWS_REGION" --query 'DBInstances[0].StorageEncrypted' --output text)"
[[ "$ENCRYPTED" == True ]] || { echo 'RDS storage is not encrypted' >&2; exit 1; }
echo '--- ECS service counts ---'
aws ecs describe-services --cluster "$CLUSTER" --services "$SERVICE" --region "$AWS_REGION" --query 'services[0].[desiredCount,runningCount,pendingCount]' --output table
RUNNING="$(aws ecs describe-services --cluster "$CLUSTER" --services "$SERVICE" --region "$AWS_REGION" --query 'services[0].runningCount' --output text)"
DESIRED="$(aws ecs describe-services --cluster "$CLUSTER" --services "$SERVICE" --region "$AWS_REGION" --query 'services[0].desiredCount' --output text)"
[[ "$DESIRED" -eq 2 && "$RUNNING" -eq 2 ]] || { echo 'Expected desired=2 running=2 tasks' >&2; exit 1; }
echo '--- Target group health ---'
aws elbv2 describe-target-health --target-group-arn "$TG" --region "$AWS_REGION" --query 'TargetHealthDescriptions[*].[Target.Id,TargetHealth.State]' --output table
HEALTHY="$(aws elbv2 describe-target-health --target-group-arn "$TG" --region "$AWS_REGION" --query 'length(TargetHealthDescriptions[?TargetHealth.State==`healthy`])' --output text)"
[[ "$HEALTHY" -eq 2 ]] || { echo 'Expected two healthy ALB targets' >&2; exit 1; }
echo '--- Synthetic ledger API (writes $1.25 to disposable account state) ---'
BASE="$ENDPOINT" bash "$(dirname "$0")/verify.sh"
echo 'PASS: ECS two tasks, ALB targets, private RDS and DB-backed API'
