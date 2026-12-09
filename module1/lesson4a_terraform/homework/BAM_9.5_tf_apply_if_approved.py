#!/usr/bin/env python3
"""
tf_apply_if_approved.py — BAM_9.5: an approval gate between Jira and `terraform apply`.

It applies a saved Terraform plan ONLY if:
  1. the Jira ticket is labelled `change-request`,
  2. the ticket's status is your "approved" status (default: Approved), and
  3. the plan text attached to the ticket is byte-for-byte the same plan you're
     about to apply (SHA-256 of `terraform show -no-color <plan>` vs the attachment).

Then it applies the plan and comments on the ticket with what was applied and when.
If anything can't be checked, it stops ("fail closed") — it never applies on a guess.

Usage (from class5/):
  python3 tf_apply_if_approved.py --issue NET-12 --plan-file network.tfplan --env-file ~/seir/.env --check-only
  python3 tf_apply_if_approved.py --issue NET-12 --plan-file network.tfplan --env-file ~/seir/.env

Settings come from the same .env as tfplan_to_jira.py (keep it OUTSIDE every Git repo):
  JIRA_SITE_URL=https://yoursite.atlassian.net
  JIRA_EMAIL=you@example.com
  JIRA_API_TOKEN=...

Docs:
  Get issue:            https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/#api-rest-api-3-issue-issueidorkey-get
  Get attachment content: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-attachments/#api-rest-api-3-attachment-content-id-get
  Add comment:          https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-comments/#api-rest-api-3-issue-issueidorkey-comment-post
  terraform show:       https://developer.hashicorp.com/terraform/cli/commands/show
  terraform apply:      https://developer.hashicorp.com/terraform/cli/commands/apply
"""
import argparse
import datetime
import getpass
import hashlib
import os
import subprocess
import sys

try:
    import requests
    from dotenv import load_dotenv
except ImportError:
    sys.exit("Install the packages first:  python3 -m pip install requests python-dotenv")


def die(msg):
    sys.exit(f"STOP: {msg}")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Apply a saved Terraform plan only if its Jira CR is approved.")
    ap.add_argument("--issue", required=True, help="Jira ticket key, e.g. NET-12")
    ap.add_argument("--plan-file", required=True, help="The saved binary plan, e.g. network.tfplan")
    ap.add_argument("--approved-status", default="Approved", help='Status that means approved (default "Approved")')
    ap.add_argument("--env-file", default=None, help="Path to your .env (outside every Git repo)")
    ap.add_argument("--check-only", action="store_true", help="Run every check, but don't apply or comment")
    args = ap.parse_args()

    load_dotenv(args.env_file)
    site = (os.getenv("JIRA_SITE_URL") or "").rstrip("/")
    email = os.getenv("JIRA_EMAIL")
    token = os.getenv("JIRA_API_TOKEN")
    if not (site and email and token):
        die("JIRA_SITE_URL, JIRA_EMAIL, and JIRA_API_TOKEN must be set in your .env.")
    if not os.path.isfile(args.plan_file):
        die(f"plan file not found: {args.plan_file}")

    s = requests.Session()
    s.auth = (email, token)
    s.headers["Accept"] = "application/json"

    # ---- 1 + 2: label and status -------------------------------------------
    r = s.get(f"{site}/rest/api/3/issue/{args.issue}",
              params={"fields": "status,labels,attachment,summary"}, timeout=30)
    if r.status_code != 200:
        die(f"couldn't read {args.issue} (HTTP {r.status_code}). Check the key, site URL, and token.")
    fields = r.json()["fields"]
    status = fields["status"]["name"]
    labels = fields.get("labels", [])
    print(f"Ticket   : {args.issue} — {fields.get('summary', '')}")
    print(f"Status   : {status}")
    print(f"Labels   : {', '.join(labels) or '(none)'}")

    if "change-request" not in labels:
        die("this ticket isn't labelled change-request. Is it really a change control ticket?")
    if status.casefold() != args.approved_status.casefold():
        die(f'status is "{status}", not "{args.approved_status}". No approval, no apply.')

    # ---- 3: the attached plan must be the plan we're about to apply ----------
    show = subprocess.run(["terraform", "show", "-no-color", args.plan_file],
                          capture_output=True, check=False)
    if show.returncode != 0:
        die("terraform show failed. Is this a valid saved plan, in this folder?")
    local_hash = sha256(show.stdout)
    print(f"Local plan SHA-256 : {local_hash[:16]}…")

    txts = [a for a in fields.get("attachment", []) if a.get("filename", "").endswith(".txt")]
    if not txts:
        die("no .txt plan is attached to this ticket.")

    match = None
    for a in txts:
        c = s.get(a["content"], timeout=60)   # follows Jira's redirect to the file
        if c.status_code != 200:
            die(f"couldn't download attachment {a['filename']} (HTTP {c.status_code}).")
        h = sha256(c.content)
        print(f"Attached {a['filename']:<34} SHA-256 : {h[:16]}…")
        if h == local_hash:
            match = a["filename"]
    if not match:
        die("none of the attached plans matches this plan file. "
            "The approved plan is NOT the plan you're about to apply. Re-plan and get it re-approved.")
    print(f"MATCH    : {args.plan_file} is the approved plan ({match}).")

    if args.check_only:
        print("Check only — every gate passed. Nothing applied.")
        return

    # ---- apply the exact saved plan ------------------------------------------
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    result = subprocess.run(["terraform", "apply", args.plan_file], check=False)
    outcome = "SUCCEEDED" if result.returncode == 0 else f"FAILED (exit {result.returncode})"

    # ---- leave an audit trail on the ticket ----------------------------------
    text = (f"terraform apply {args.plan_file} {outcome}. Started {started} by {getpass.getuser()}. "
            f"Plan SHA-256 {local_hash} matched attachment {match}.")
    body = {"body": {"type": "doc", "version": 1,
                     "content": [{"type": "paragraph", "content": [{"type": "text", "text": text}]}]}}
    cr = s.post(f"{site}/rest/api/3/issue/{args.issue}/comment", json=body, timeout=30)
    print(f"Jira comment: {'added' if cr.status_code == 201 else f'FAILED (HTTP {cr.status_code})'}")
    print(text)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
