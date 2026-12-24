#!/usr/bin/env python3
"""
slack_gate.py - BAM_11.6: a yes / no / investigate approval gate in Slack.

GitHub Actions runs this script in a job that sits BETWEEN plan and apply (or in
front of destroy). It has two modes:

  gate    Post "approval needed" to your channel, then read the message's THREAD
          until an approver replies:
              yes          -> exit 0, so the next job (apply/destroy) runs
              no           -> exit 1, so the next job is skipped
              investigate  -> hold: nothing runs, and the clock restarts so the
                              approver has time to look. They still have to
                              answer yes or no afterwards.
          No answer before the timeout counts as NO. That's called "fail closed".

  notify  Post one line of history ("triggered", "apply finished: success").

Replies from anyone who isn't on the approver list are ignored.

Environment variables (set them in the workflow, never in this file):
  SLACK_BOT_TOKEN      secret    starts with xoxb-   SECURITY: never print this
  SLACK_CHANNEL_ID     variable  starts with C       (not the channel's name)
  SLACK_APPROVER_IDS   variable  U0123ABCD,U0456EFGH (member IDs, not names)

GitHub sets these for you: GITHUB_REPOSITORY, GITHUB_RUN_ID, GITHUB_RUN_NUMBER,
GITHUB_ACTOR, GITHUB_SHA, GITHUB_WORKFLOW, GITHUB_EVENT_NAME, GITHUB_SERVER_URL

Usage:
  python3 scripts/slack_gate.py gate   --action apply --summary "Plan: 1 to add..."
  python3 scripts/slack_gate.py notify --message "apply finished: success"

Docs:
  Post a message: https://docs.slack.dev/reference/methods/chat.postMessage/
  Read a thread:  https://docs.slack.dev/reference/methods/conversations.replies/
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# Overridable so the script can be tested without touching real Slack.
API = os.getenv("SLACK_API_BASE", "https://slack.com/api")

ANSWERS = ("yes", "no", "investigate")


def die(message):
    sys.exit(f"STOP: {message}")


def setting(name):
    value = os.getenv(name, "").strip()
    if not value:
        die(f"{name} is not set. Check your repository's secrets and variables.")
    return value


def slack(method, params):
    """Call one Slack Web API method and return its JSON, or stop."""
    request = urllib.request.Request(
        f"{API}/{method}",
        data=urllib.parse.urlencode(params).encode(),
        headers={"Authorization": f"Bearer {setting('SLACK_BOT_TOKEN')}"},
    )
    for _ in range(5):
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                body = json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code == 429:  # Slack says "slow down" and tells us how long
                time.sleep(int(exc.headers.get("Retry-After", "30")))
                continue
            die(f"Slack returned HTTP {exc.code} for {method}.")
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5)  # a network blip is not an answer, so try again
            continue
        if not body.get("ok"):
            # Slack answers HTTP 200 even for errors; the reason is in "error".
            die(f"Slack refused {method}: {body.get('error')}")
        return body
    die(f"could not reach Slack for {method}.")


def context():
    """Who triggered what, from where - the history line for every message."""
    env = os.environ.get
    repo = env("GITHUB_REPOSITORY", "local-test")
    url = f"{env('GITHUB_SERVER_URL', 'https://github.com')}/{repo}/actions/runs/{env('GITHUB_RUN_ID', '0')}"
    return (
        f"*Workflow:* {env('GITHUB_WORKFLOW', '-')} (run #{env('GITHUB_RUN_NUMBER', '-')})\n"
        f"*Repo:* {repo}   *Commit:* `{env('GITHUB_SHA', '-------')[:7]}`\n"
        f"*Triggered by:* {env('GITHUB_ACTOR', '-')} ({env('GITHUB_EVENT_NAME', '-')})\n"
        f"<{url}|Open the run in GitHub>"
    )


def post(text, thread=None):
    params = {"channel": setting("SLACK_CHANNEL_ID"), "text": text}
    if thread:
        params["thread_ts"] = thread
    return slack("chat.postMessage", params)["ts"]


def new_replies(thread, last_seen):
    """Every human reply in the thread that we haven't handled yet, in order."""
    replies, cursor = [], ""
    while True:
        params = {"channel": setting("SLACK_CHANNEL_ID"), "ts": thread, "oldest": last_seen, "limit": 100}
        if cursor:
            params["cursor"] = cursor
        body = slack("conversations.replies", params)
        for message in body.get("messages", []):
            # Skip the parent message, the bot's own posts, and old replies.
            if message["ts"] == thread or message.get("bot_id"):
                continue
            if float(message["ts"]) > float(last_seen):
                replies.append(message)
        cursor = body.get("response_metadata", {}).get("next_cursor", "")
        if not cursor:
            return replies


def gate(action, summary, timeout_minutes, poll_seconds):
    approvers = {a.strip() for a in setting("SLACK_APPROVER_IDS").split(",") if a.strip()}
    mentions = " ".join(f"<@{a}>" for a in sorted(approvers))

    thread = post(
        f":rotating_light: *APPROVAL NEEDED: terraform {action}*\n"
        f"*Plan:* {summary}\n{context()}\n\n"
        f"{mentions} reply *in this thread* with `yes`, `no`, or `investigate`. "
        f"No answer in {timeout_minutes} minutes means *no*."
    )
    print(f"Asked Slack for approval to {action}. Waiting for a reply in the thread.", flush=True)

    window = timeout_minutes * 60
    deadline = time.monotonic() + window
    last_seen = thread

    while time.monotonic() < deadline:
        time.sleep(poll_seconds)
        for message in new_replies(thread, last_seen):
            last_seen = message["ts"]
            answer = message.get("text", "").strip().lower().rstrip(".!")
            who = message.get("user", "unknown")

            if answer not in ANSWERS:
                continue  # ordinary conversation in the thread
            if who not in approvers:
                post(f"<@{who}> isn't on the approver list, so `{answer}` doesn't count.", thread)
                continue

            if answer == "yes":
                post(f":white_check_mark: *{action} APPROVED* by <@{who}>.", thread)
                print(f"APPROVED by Slack member {who}.")
                return 0
            if answer == "no":
                post(f":no_entry: *{action} REJECTED* by <@{who}>. Nothing was changed.", thread)
                print(f"REJECTED by Slack member {who}.")
                return 1

            # investigate: hold everything and give the approver a fresh window.
            deadline = time.monotonic() + window
            post(
                f":mag: *ON HOLD*. <@{who}> is investigating. Nothing will run. "
                f"Read the plan in GitHub, then reply `yes` or `no` within {timeout_minutes} minutes.",
                thread,
            )
            print(f"ON HOLD: Slack member {who} is investigating.", flush=True)

    post(f":hourglass: *{action} TIMED OUT*. No answer counts as no. Nothing was changed.", thread)
    print("TIMED OUT: no approval, no change.")
    return 1


def main():
    parser = argparse.ArgumentParser(description="Slack approval gate for GitHub Actions")
    modes = parser.add_subparsers(dest="mode", required=True)

    g = modes.add_parser("gate", help="ask for approval and wait for the answer")
    g.add_argument("--action", choices=("apply", "destroy"), required=True)
    g.add_argument("--summary", default="(no plan summary)")
    g.add_argument("--timeout-minutes", type=int, default=15)
    g.add_argument("--poll-seconds", type=float, default=10)

    n = modes.add_parser("notify", help="post one line of history")
    n.add_argument("--message", required=True)

    args = parser.parse_args()
    if args.mode == "notify":
        post(f":scroll: *{args.message}*\n{context()}")
        print("Posted to Slack.")
        return 0
    return gate(args.action, args.summary, args.timeout_minutes, args.poll_seconds)


if __name__ == "__main__":
    sys.exit(main())
