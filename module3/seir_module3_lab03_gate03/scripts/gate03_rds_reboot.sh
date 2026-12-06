#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:=us-east-1}"
: "${STACK_NAME:=seir-m3-lab03-gate02}"
[[ "$STACK_NAME" == 'seir-m3-lab03-gate02' ]] || { echo 'Unexpected stack name' >&2; exit 1; }
[[ "${ACK_RDS_REBOOT:-}" == 'yes' ]] || { echo 'Set ACK_RDS_REBOOT=yes for disposable RDS reboot only' >&2; exit 1; }
for p in aws; do command -v "$p" >/dev/null || exit 1; done
ACCOUNT="$(aws sts get-caller-identity --query Account --output text --region "$AWS_REGION")"
[[ "${CONFIRM_ACCOUNT_ID:-}" == "$ACCOUNT" ]] || { echo "Account mismatch; expected CONFIRM_ACCOUNT_ID=$ACCOUNT" >&2; exit 1; }
DB="$(aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$AWS_REGION" --query "Stacks[0].Outputs[?OutputKey=='DatabaseId'].OutputValue | [0]" --output text)"
[[ -n "$DB" && "$DB" != None ]] || { echo 'Database output missing' >&2; exit 1; }
echo "RDS instance: $DB / Account: $ACCOUNT / Region: $AWS_REGION"
ENGINE="$(aws rds describe-db-instances --db-instance-identifier "$DB" --region "$AWS_REGION" --query 'DBInstances[0].Engine' --output text)"
[[ "$ENGINE" == postgres ]] || { echo "Unexpected engine $ENGINE" >&2; exit 1; }
echo 'This command reboots the single-AZ teaching RDS instance. It DOES NOT fail over or delete it.'
[[ "${CONFIRM_DB_IDENTIFIER:-}" == "$DB" ]] || { echo "Set CONFIRM_DB_IDENTIFIER=$DB to confirm" >&2; exit 1; }
aws rds reboot-db-instance --db-instance-identifier "$DB" --region "$AWS_REGION" >/dev/null
echo 'Reboot initiated. Observe /db/ready and RDS status manually; reconnect/recovery timing varies.'
