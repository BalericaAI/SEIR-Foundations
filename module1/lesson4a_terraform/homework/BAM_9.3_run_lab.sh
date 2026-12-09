#!/usr/bin/env bash
# run_lab.sh — BAM_9.3: one IPAD run of the class lab, with a human at every gate.
#
# Usage (from inside class5_21runs):
#   ./run_lab.sh <run number 1-21> <your Week 7 second octet, e.g. 180>
#   ./run_lab.sh 4 180      -> renames to run04, CIDR 10.183.0.0/16
#
# What it does, in IPAD order:
#   0. Safety checks: right folder, empty state, no more than 7 runs today.
#   -  Renames the VPC resource + Name tag and re-addresses the CIDRs.
#   I. terraform init + validate
#   P. terraform plan -out=tfplan-<epoch>.plan, saved as text too.
#      Stops unless the plan says "18 to add, 0 to change, 0 to destroy."
#      Stops until YOU type the run name (you read the plan first).
#   A. terraform apply of that exact saved plan. Pauses for your screenshot.
#   D. terraform destroy (it asks you to type yes), then checks state is empty.
#
# The script never types "yes" for you, and never deletes state.
# Docs: https://developer.hashicorp.com/terraform/cli/commands/plan
#       https://developer.hashicorp.com/terraform/cli/commands/show
#       https://developer.hashicorp.com/terraform/cli/commands/destroy

set -euo pipefail

if [ $# -ne 2 ]; then
  echo "Usage: ./run_lab.sh <run number 1-21> <Week 7 second octet, e.g. 180>"
  exit 1
fi

RUN=$1
BASE=$2
NN=$(printf "%02d" "$RUN")
NEW_NAME="run${NN}"
NEW_OCTET=$((BASE + RUN - 1))

echo "== $(whoami) | $(date) | run ${NN} -> aws_vpc.${NEW_NAME}, 10.${NEW_OCTET}.0.0/16"

# ---------- 0. Safety checks ----------
if [ "$(basename "$PWD")" != "class5_21runs" ]; then
  echo "STOP: run this from inside class5_21runs (you are in $PWD)."
  exit 1
fi

if [ -n "$(terraform state list 2>/dev/null || true)" ]; then
  echo "STOP: state is not empty. Destroy the last run first:  terraform destroy"
  exit 1
fi

# Count today's plans by the epoch in each file name (same rule as Section 10).
TODAY=$(date +%F)
COUNT=0
for f in tfplan-*.txt; do
  [ -e "$f" ] || continue
  ts=${f#tfplan-}; ts=${ts%.txt}
  d=$(date -d "@$ts" +%F 2>/dev/null || date -r "$ts" +%F)   # GNU/Git Bash || macOS
  if [ "$d" = "$TODAY" ]; then COUNT=$((COUNT + 1)); fi
done
if [ "$COUNT" -ge 7 ]; then
  echo "STOP: you already have $COUNT runs today. The limit is 7. Come back tomorrow."
  exit 1
fi

# ---------- Rename + re-address ----------
CUR_NAME=$(grep -oE 'resource "aws_vpc" "[^"]+"' 1-VPC.tf | cut -d'"' -f4)
CUR_OCTET=$(grep -oE '"10\.[0-9]+\.0\.0/16"' 1-VPC.tf | cut -d. -f2)

if [ -z "$CUR_NAME" ] || [ -z "$CUR_OCTET" ]; then
  echo "STOP: couldn't find the VPC name or CIDR in 1-VPC.tf."
  exit 1
fi

if [ "$CUR_NAME" != "$NEW_NAME" ] || [ "$CUR_OCTET" != "$NEW_OCTET" ]; then
  echo "== Renaming ${CUR_NAME} -> ${NEW_NAME} and 10.${CUR_OCTET}. -> 10.${NEW_OCTET}."
  # -i.bak works with both GNU sed (Linux, Git Bash) and BSD sed (macOS).
  sed -i.bak "s/${CUR_NAME}/${NEW_NAME}/g; s/10\.${CUR_OCTET}\./10.${NEW_OCTET}./g" ./*.tf
  rm -f ./*.tf.bak
fi

# ---------- I: init ----------
terraform init -input=false
terraform validate

# ---------- P: plan, saved + as text ----------
PLAN="tfplan-$(date +%s)"
terraform plan -input=false -out="${PLAN}.plan"
terraform show -no-color "${PLAN}.plan" > "${PLAN}.txt"

if ! grep -q "Plan: 18 to add, 0 to change, 0 to destroy." "${PLAN}.txt"; then
  echo "STOP: this plan is not '18 to add, 0 to change, 0 to destroy'."
  echo "Something was left over or a reference was missed. Read ${PLAN}.txt."
  rm -f "${PLAN}.plan" "${PLAN}.txt"   # a failed plan doesn't count toward today's 7
  exit 1
fi

echo
echo "== Plan saved: ${PLAN}.txt (18 to add). READ IT before you continue."
read -r -p "Type ${NEW_NAME} to apply this exact plan (anything else stops): " ANSWER
if [ "$ANSWER" != "$NEW_NAME" ]; then
  echo "Stopped before apply. Nothing was built."
  rm -f "${PLAN}.plan" "${PLAN}.txt"   # an unapplied plan doesn't count toward today's 7
  exit 1
fi

# ---------- A: apply the saved plan ----------
terraform apply "${PLAN}.plan"
echo "== Resources in state: $(terraform state list | wc -l | tr -d ' ') (expect 18)"
echo
echo ">> Screenshot NOW: VPC console (eu-west-1) -> ${NEW_NAME} -> Resource map, with your clock showing."
read -r -p "Press Enter when your screenshot is saved... " _

# ---------- D: destroy ----------
terraform destroy          # Terraform shows the destroy plan and asks YOU to type yes
if [ -n "$(terraform state list 2>/dev/null || true)" ]; then
  echo "WARNING: state is NOT empty. Run terraform destroy again before the next run."
  exit 1
fi
rm -f "${PLAN}.plan"       # never commit binary plans; the .txt is your evidence

echo "== Run ${NN} complete: ${PLAN}.txt + your screenshot -> runs/${NEW_NAME}/ in your homework repo."
