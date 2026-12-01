#!/usr/bin/env python3
"""
check_gate16_plan.py
Gate 16 — Controlled Teardown and State Preservation

Automated guard for the Gate 16 destruction plan.
Verifies:
  - Exactly 29 managed resource addresses scheduled for deletion
  - Each address matches the expected set derived from Terraform outputs
  - Physical IDs (where checkable) match the pre-teardown outputs
  - No unexpected drift, deferred changes, or non-delete actions

This is an ADDITIONAL guard, not an approval system. Human review and
explicit instructor approval are REQUIRED before applying any destruction plan.

Usage:
    python3 check_gate16_plan.py PLANFILE OUTPUTS_JSON

Where OUTPUTS_JSON is the file saved before teardown:
    terraform output -json > gate16-evidence/outputs-before.json

Exit codes:
    0  PASS (human approval still required)
    1  FAIL (do not apply; investigate)
"""

import json
import re
import subprocess
import sys
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(plan, outputs):
    def value(name):
        return outputs[name]["value"]

    expected = {
        "aws_vpc.balerica": value("vpc_id"),
        "aws_internet_gateway.balerica": value("internet_gateway_id"),
        "aws_instance.balerica_bank": value("instance_id"),
        "aws_security_group.balerica_app": value("security_group_id"),
        "aws_route.public_internet": None,
        "aws_vpc_security_group_ingress_rule.ssh": None,
        "aws_vpc_security_group_ingress_rule.application": None,
        "aws_vpc_security_group_egress_rule.ipv4": None,
    }

    for tier in ("public", "private1", "private2"):
        table = value(f"{tier}_route_table_id")
        expected[f"aws_route_table.{tier}"] = table
        subnets = value(f"{tier}_subnet_ids")
        require(len(subnets) == 3, f"{tier}: expected three subnets")
        for az, subnet in subnets.items():
            require(re.fullmatch(r"us-east-1[a-f]", az), "Unexpected AZ")
            suffix = json.dumps(az)
            expected[f"aws_subnet.{tier}[{suffix}]"] = subnet
            expected[f"aws_route_table_association.{tier}[{suffix}]"] = None

    require(len(expected) == 29, "Expected 29 managed addresses")
    require(not plan.get("errored", False), "Plan contains errors")
    require(plan.get("complete", True), "Plan is incomplete")
    require(plan.get("applyable", True), "Plan is not applyable")
    require(not plan.get("resource_drift"), "Unexpected drift; investigate")
    require(not plan.get("deferred_changes"), "Deferred changes present")

    seen = set()
    for resource in plan.get("resource_changes", []):
        address = resource["address"]
        change = resource["change"]
        actions = change["actions"]

        if resource["mode"] == "data":
            require(
                actions in (["read"], ["no-op"], ["delete"]),
                "Unexpected data-source action",
            )
            continue

        require(resource["mode"] == "managed", "Unexpected resource mode")
        require(
            address in expected and address not in seen,
            f"Unexpected or duplicate address: {address}",
        )
        require(actions == ["delete"], f"Not delete-only: {address}")

        before = change["before"]
        require(
            isinstance(before, dict) and change["after"] is None,
            f"Unexpected change values: {address}",
        )

        if expected[address] is not None:
            require(
                before.get("id") == expected[address],
                f"Physical ID mismatch: {address}",
            )

        # Spot-check route table associations.
        for tier in ("public", "private1", "private2"):
            prefix = f"aws_route_table_association.{tier}["
            if address.startswith(prefix):
                az = json.loads(address[len(prefix):-1])
                require(
                    before.get("subnet_id") == value(f"{tier}_subnet_ids")[az],
                    f"Association subnet mismatch: {address}",
                )
                require(
                    before.get("route_table_id") == value(f"{tier}_route_table_id"),
                    f"Association table mismatch: {address}",
                )

        if address == "aws_route.public_internet":
            require(
                before.get("route_table_id") == value("public_route_table_id")
                and before.get("gateway_id") == value("internet_gateway_id")
                and before.get("destination_cidr_block") == "0.0.0.0/0",
                "Default route mismatch",
            )

        if address.startswith("aws_vpc_security_group_"):
            require(
                before.get("security_group_id") == value("security_group_id"),
                "Security group rule mismatch",
            )

        seen.add(address)

    require(seen == set(expected), "Missing expected managed resources")
    print("PASS: 29 exact managed addresses, delete-only; human approval required")


def main():
    try:
        if len(sys.argv) != 3:
            raise ValueError("Usage: check_gate16_plan.py PLAN OUTPUTS_JSON")
        result = subprocess.run(
            ["terraform", "show", "-json", sys.argv[1]],
            check=True,
            capture_output=True,
            text=True,
        )
        check(
            json.loads(result.stdout),
            json.loads(Path(sys.argv[2]).read_text()),
        )
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
