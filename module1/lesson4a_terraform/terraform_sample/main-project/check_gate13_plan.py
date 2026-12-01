#!/usr/bin/env python3
"""
check_gate13_plan.py
Gate 13 — Terraform Commands and Execution Plans

Narrow automated guard for the Gate 13 EC2 tag change exercise.
Verifies that a saved plan contains EXACTLY one managed change:
an in-place update of aws_instance.balerica_bank that only adds or
removes the TrainingGate = "13" tag.

This is an ADDITIONAL guard, not an approval system. Human review is
still required before every apply.

Usage:
    python3 check_gate13_plan.py PLANFILE add      # validate tag-add plan
    python3 check_gate13_plan.py PLANFILE remove   # validate tag-remove plan

Exit codes:
    0  PASS (human approval still required)
    1  FAIL (do not apply; investigate)
"""

import json
import subprocess
import sys


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in {"add", "remove"}:
        sys.exit("Usage: python3 check_gate13_plan.py PLAN add|remove")

    try:
        result = subprocess.run(
            ["terraform", "show", "-json", sys.argv[1]],
            check=True,
            capture_output=True,
            text=True,
        )
        plan = json.loads(result.stdout)
    except (OSError, subprocess.CalledProcessError, ValueError):
        sys.exit("FAIL: unable to read saved plan; inspect locally")

    if plan.get("errored") or plan.get("applyable") is False:
        sys.exit("FAIL: plan is not applyable")

    if plan.get("resource_drift"):
        sys.exit("FAIL: drift reported; investigate before approval")

    changes = [
        r
        for r in plan.get("resource_changes", [])
        if r.get("mode") == "managed" and r["change"]["actions"] != ["no-op"]
    ]
    if len(changes) != 1:
        sys.exit("FAIL: expected exactly one managed change")

    r = changes[0]
    c = r["change"]
    if r["address"] != "aws_instance.balerica_bank" or c["actions"] != ["update"]:
        sys.exit("FAIL: expected in-place Balerica EC2 update")

    before, after = c.get("before"), c.get("after")
    if not isinstance(before, dict) or not isinstance(after, dict):
        sys.exit("FAIL: missing before/after values")

    # Only tags and tags_all may change.
    for key in set(before) | set(after):
        if key not in {"tags", "tags_all"} and before.get(key) != after.get(key):
            sys.exit("FAIL: unexpected non-tag attribute change")

    def any_unknown(value):
        if isinstance(value, dict):
            return any(any_unknown(v) for v in value.values())
        if isinstance(value, list):
            return any(any_unknown(v) for v in value)
        return value is True

    if any_unknown(c.get("after_unknown", {})):
        sys.exit("FAIL: unknown planned values require manual review")

    for field in ("tags", "tags_all"):
        old = dict(before.get(field) or {})
        new = dict(after.get(field) or {})
        expected = dict(old)
        if sys.argv[2] == "add":
            if "TrainingGate" in old:
                sys.exit("FAIL: tag already exists")
            expected["TrainingGate"] = "13"
        else:
            if old.get("TrainingGate") != "13":
                sys.exit("FAIL: expected training tag absent or different")
            expected.pop("TrainingGate")
        if new != expected:
            sys.exit("FAIL: unexpected tag differences")

    print("PASS: expected EC2 tag-only change; human approval still required")


if __name__ == "__main__":
    main()
