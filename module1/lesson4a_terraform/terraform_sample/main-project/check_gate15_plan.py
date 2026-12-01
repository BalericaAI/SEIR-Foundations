#!/usr/bin/env python3
"""
check_gate15_plan.py
Gate 15 — Git, Configuration Management and Drift

Narrow plan guard for the Gate 15 ClickOps drift reconciliation exercise.
Accepts ONLY a plan that removes the synthetic Gate15Drift=clickops-demo tag
from aws_instance.balerica_bank as an in-place update with no other changes.

This is an ADDITIONAL guard, not an approval system. Human review is required.

Usage:
    python3 check_gate15_plan.py PLANFILE

Exit codes:
    0  PASS (human approval still required)
    1  FAIL (do not apply; investigate)
"""

import json
import subprocess
import sys

ADDRESS = "aws_instance.balerica_bank"
TAG = "Gate15Drift"
VALUE = "clickops-demo"


def check(plan):
    if str(plan.get("format_version", "")).split(".")[0] != "1":
        raise ValueError("unsupported plan format")
    if plan.get("errored") or plan.get("complete") is False or plan.get("applyable") is False:
        raise ValueError("plan not ready for apply")

    changes = [
        r
        for r in plan.get("resource_changes", [])
        if r.get("mode") == "managed" and r["change"]["actions"] != ["no-op"]
    ]
    if len(changes) != 1 or changes[0]["address"] != ADDRESS:
        raise ValueError("unexpected managed resource scope")

    c = changes[0]["change"]
    if c["actions"] != ["update"]:
        raise ValueError("expected in-place update only")

    before, after = c["before"], c["after"]
    if not before.get("id") or before["id"] != after.get("id"):
        raise ValueError("instance identity changed")

    omit = {"tags", "tags_all"}
    for key in ("tags", "tags_all"):
        old, new = before.get(key), after.get(key)
        if not isinstance(old, dict) or not isinstance(new, dict):
            raise ValueError("missing tag maps")
        expected = dict(old)
        if expected.pop(TAG, None) != VALUE or expected != new:
            raise ValueError("unexpected tag change: " + key)

    if {k: v for k, v in before.items() if k not in omit} != {
        k: v for k, v in after.items() if k not in omit
    }:
        raise ValueError("non-tag attributes changed")

    def unknown(v):
        if isinstance(v, dict):
            return any(unknown(x) for x in v.values())
        if isinstance(v, list):
            return any(unknown(x) for x in v)
        return v is True

    if unknown(c.get("after_unknown", {})):
        raise ValueError("unknown planned values require manual investigation")

    # Allow drift only for the expected tag on the expected resource.
    for r in plan.get("resource_drift", []):
        if r.get("address") != ADDRESS:
            raise ValueError("additional drift detected")
        d = r["change"]
        if d.get("actions") != ["update"]:
            raise ValueError("unexpected drift action")
        b, a = d["before"], d["after"]
        for key in ("tags", "tags_all"):
            expected_drift = dict(b.get(key) or {})
            if TAG in expected_drift:
                raise ValueError("tag already existed in baseline")
            expected_drift[TAG] = VALUE
            if expected_drift != a.get(key):
                raise ValueError("unexpected drift tags")
        if {k: v for k, v in b.items() if k not in omit} != {
            k: v for k, v in a.items() if k not in omit
        }:
            raise ValueError("unexpected non-tag drift")

    for output in plan.get("output_changes", {}).values():
        if output.get("actions") != ["no-op"]:
            raise ValueError("unexpected output change")


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: check_gate15_plan.py PLANFILE")
        result = subprocess.run(
            ["terraform", "show", "-json", sys.argv[1]],
            capture_output=True,
            text=True,
            check=True,
        )
        check(json.loads(result.stdout))
        print("PASS: expected tag removal only; human approval required")
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        print(f"FAIL: plan rejected; investigate securely — {type(exc).__name__}: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
