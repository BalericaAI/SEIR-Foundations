#!/usr/bin/env python3
"""Week 9 — post a Terraform plan to Jira as a change control (CR) ticket.

What it does:
  1. Reads a plan you saved as text:
       terraform show -no-color network.tfplan > "network-plan-$(date +%s).txt"
  2. Pulls out the plan summary ("Plan: 17 to add, 0 to change, 0 to destroy.")
     and every resource Terraform will create / change / destroy.
  3. Creates a Task in your Jira space, labelled change-request, with the CR
     headings from Week 7 (BAM_7.3) filled in from the plan.
  4. Attaches the full plan .txt to the ticket.

Install:   python3 -m pip install requests python-dotenv
Configure: the SAME Jira settings you used for jira.py (JIRA_SITE_URL, JIRA_EMAIL,
           JIRA_API_TOKEN) in a .env file. Keep that .env OUTSIDE every Git repo.
Run:
  python3 tfplan_to_jira.py --project NET --plan-txt network-plan-1765263000.txt --dry-run
  python3 tfplan_to_jira.py --project NET --plan-txt network-plan-1765263000.txt --verify --env-file ~/seir/.env
  python3 tfplan_to_jira.py --project NET --plan-txt network-plan-1765263000.txt --env-file ~/seir/.env

Docs:
  Create issue:   https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/#api-rest-api-3-issue-post
  Add attachment: https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-attachments/#api-rest-api-3-issue-issueidorkey-attachments-post
  terraform show: https://developer.hashicorp.com/terraform/cli/commands/show
"""

import argparse
import os
import re
import sys
from urllib.parse import urlparse

TIMEOUT_SECONDS = 30
LABELS = ["change-request", "terraform-plan"]
MAX_LISTED = 40  # resources listed in the description; the full plan is attached

ACTION_RE = re.compile(r"^\s*# (\S+) (will be created|will be destroyed|will be updated in-place|must be replaced|will be read during apply)", re.MULTILINE)
SUMMARY_RE = re.compile(r"Plan: (\d+) to add, (\d+) to change, (\d+) to destroy")
ACCOUNT_RE = re.compile(r"\b\d{12}\b")  # a 12-digit AWS account number


# ---------- read the plan --------------------------------------------------

def read_plan(path):
    if not os.path.isfile(path):
        sys.exit(f"STOP: {path} not found. Save it first with:\n"
                 '  terraform show -no-color network.tfplan > "network-plan-$(date +%s).txt"')
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    if "\x1b[" in text:
        sys.exit("STOP: the plan has color codes. Re-save it with terraform show -no-color.")
    return text


def parse_plan(text):
    """Return (summary_dict, [(address, action), ...])."""
    m = SUMMARY_RE.search(text)
    if m:
        summary = {"add": int(m.group(1)), "change": int(m.group(2)), "destroy": int(m.group(3))}
    elif "No changes." in text:
        summary = {"add": 0, "change": 0, "destroy": 0}
    else:
        sys.exit("STOP: no 'Plan: X to add, Y to change, Z to destroy.' line found. "
                 "Is this really the output of terraform show on a saved plan?")
    actions = [(a, act.replace("will be ", "").replace("must be ", "")) for a, act in ACTION_RE.findall(text)]
    return summary, actions


def build_ticket(summary, actions, plan_name, why):
    s = summary
    headline = f"{s['add']} to add, {s['change']} to change, {s['destroy']} to destroy"
    types = {a.split(".")[0] for a, _ in actions}
    listed = [f"{act:<20} {addr}" for addr, act in actions[:MAX_LISTED]]
    if len(actions) > MAX_LISTED:
        listed.append(f"... and {len(actions) - MAX_LISTED} more (see the attached plan)")

    risk = ["Every resource is created from a reviewed, saved plan file."]
    if "aws_nat_gateway" in types or "aws_eip" in types:
        risk.append("COST: the NAT gateway and its Elastic IP bill by the hour. Destroy after the lab.")
    if s["destroy"] > 0:
        risk.append(f"RISK: this plan DESTROYS {s['destroy']} resource(s). Confirm each one before approving.")
    if s["change"] > 0:
        risk.append(f"RISK: this plan CHANGES {s['change']} existing resource(s) in place.")

    sections = [
        ("WHAT IS CHANGING", [f"Terraform plan: {headline}.", f"Plan file: {plan_name}"] + listed),
        ("WHY", [why]),
        ("IMPLEMENTATION PLAN", [f"After approval: terraform apply on the saved plan that produced {plan_name}.",
                                 "Do not re-plan between approval and apply."]),
        ("VALIDATION PLAN", ["terraform state list shows every resource above.",
                             "VPC -> Your VPCs -> Resource map matches the plan."]),
        ("ROLLBACK PLAN", ["terraform plan -destroy -out=destroy.tfplan, review it, then terraform apply destroy.tfplan.",
                           "Confirm NAT gateway is Deleted and the Elastic IP is released."]),
        ("RISK AND COST", risk),
        ("APPROVER", ["(classmate or admin name — add in a comment)"]),
    ]
    title = f"CR: Terraform plan — {headline} ({plan_name})"[:255]
    return title, sections


# ---------- Jira -----------------------------------------------------------

def adf(sections):
    """Atlassian Document Format: one heading + a code block per CR section."""
    content = []
    for heading, lines in sections:
        content.append({"type": "heading", "attrs": {"level": 3},
                        "content": [{"type": "text", "text": heading}]})
        content.append({"type": "codeBlock", "attrs": {},
                        "content": [{"type": "text", "text": "\n".join(lines) or " "}]})
    return {"type": "doc", "version": 1, "content": content}


class Jira:
    def __init__(self, project, env_file):
        import requests  # imported here so --dry-run needs no packages
        from dotenv import load_dotenv
        if env_file:
            if not os.path.isfile(env_file):
                sys.exit(f"STOP: --env-file {env_file} not found.")
            load_dotenv(env_file)
        else:
            load_dotenv()
        self.requests = requests
        self.site = os.getenv("JIRA_SITE_URL", "").rstrip("/")
        self.auth = (os.getenv("JIRA_EMAIL", ""), os.getenv("JIRA_API_TOKEN", ""))
        self.project = project
        host = urlparse(self.site).hostname or ""
        if not host.endswith(".atlassian.net") or host.startswith("your-site"):
            sys.exit("STOP: set JIRA_SITE_URL in .env, e.g. https://your-site.atlassian.net")
        if not all(self.auth):
            sys.exit("STOP: set JIRA_EMAIL and JIRA_API_TOKEN in .env (never in this script).")

    def _check(self, r):
        if not r.ok:
            hint = {400: "Check --project and that the space has a Task work type.",
                    401: "Check JIRA_EMAIL and JIRA_API_TOKEN.",
                    403: "Your token can't create work items or attachments in this space.",
                    404: "Check JIRA_SITE_URL and --project.",
                    413: "The plan file is too large to attach.",
                    415: "Attachment upload format rejected."}.get(r.status_code, "")
            # Error bodies can contain private data, so we don't print them.
            sys.exit(f"STOP: Jira HTTP {r.status_code}. {hint}")
        return r.json() if r.content else {}

    def call_json(self, method, path, payload=None):
        try:
            r = self.requests.request(method, f"{self.site}/rest/api/3/{path}", auth=self.auth, json=payload,
                                      headers={"Accept": "application/json", "Content-Type": "application/json"},
                                      timeout=TIMEOUT_SECONDS)
        except self.requests.RequestException as exc:
            sys.exit(f"STOP: cannot reach Jira: {exc}")
        return self._check(r)

    def verify(self):
        p = self.call_json("GET", f"project/{self.project}")
        return p.get("key"), p.get("name")

    def create(self, title, sections):
        fields = {"project": {"key": self.project}, "summary": title, "issuetype": {"name": "Task"},
                  "labels": LABELS, "description": adf(sections)}
        key = self.call_json("POST", "issue", {"fields": fields}).get("key")
        if not key:
            sys.exit("STOP: Jira did not return a key.")
        return key

    def attach(self, key, path):
        # Attachments are multipart/form-data and REQUIRE the X-Atlassian-Token: no-check header.
        try:
            with open(path, "rb") as fh:
                r = self.requests.post(f"{self.site}/rest/api/3/issue/{key}/attachments", auth=self.auth,
                                       headers={"Accept": "application/json", "X-Atlassian-Token": "no-check"},
                                       files={"file": (os.path.basename(path), fh, "text/plain")},
                                       timeout=TIMEOUT_SECONDS)
        except self.requests.RequestException as exc:
            sys.exit(f"STOP: ticket {key} was created, but the attachment failed: {exc}")
        self._check(r)


# ---------- main -----------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Post a Terraform plan to Jira as a change control ticket")
    ap.add_argument("--project", required=True, help="Jira space key, e.g. NET")
    ap.add_argument("--plan-txt", required=True, help="output of: terraform show -no-color <plan> > file.txt")
    ap.add_argument("--why", default="SEIR Foundations Week 9 — class 5 lab: subnets, IGW, NAT, and routes.",
                    help="one sentence for the WHY section")
    ap.add_argument("--env-file", help="path to the .env with your Jira settings (keep it outside Git repos)")
    ap.add_argument("--i-checked-the-account-number", action="store_true",
                    help="post even though the plan contains a 12-digit number")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="print the ticket, send nothing")
    mode.add_argument("--verify", action="store_true", help="check Jira access, send nothing")
    args = ap.parse_args()

    text = read_plan(args.plan_txt)
    if ACCOUNT_RE.search(text) and not args.i_checked_the_account_number:
        sys.exit("STOP: the plan contains a 12-digit number — possibly your AWS account number.\n"
                 "Open the .txt, check it, and only if it's safe to share re-run with --i-checked-the-account-number.")
    summary, actions = parse_plan(text)
    title, sections = build_ticket(summary, actions, os.path.basename(args.plan_txt), args.why)

    if args.dry_run:
        print(f"\nDRY RUN — would create in space {args.project}:\n\nTITLE  {title}\nLABELS {', '.join(LABELS)}\n")
        for heading, lines in sections:
            print(f"## {heading}")
            for line in lines:
                print(f"   {line}")
        print(f"\nATTACH {args.plan_txt}\n\nNothing was sent.")
        return

    jira = Jira(args.project, args.env_file)
    if args.verify:
        key, name = jira.verify()
        print(f"\nJira OK — space {key} ({name}). Nothing was sent.")
        return

    jira.verify()  # fail fast before creating anything
    key = jira.create(title, sections)
    print(f"\nCreated {key}: {title}")
    jira.attach(key, args.plan_txt)
    print(f"Attached {os.path.basename(args.plan_txt)} to {key}")
    print(f"Open: {jira.site}/browse/{key}")


if __name__ == "__main__":
    main()
