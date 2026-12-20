#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/lib.sh
require_account
[[ "${ACK_PROVISION_READER:-}" == yes ]] || { echo 'ACK_PROVISION_READER=yes required' >&2; exit 2; }
run_private_task "$(a4_output ProvisionTaskArn)" BankSG
run_private_task "$(a4_output VerifyTaskArn)" BankSG
echo 'Role provision and permission checks exited 0; inspect CloudWatch evidence.'
