#!/usr/bin/env python3
"""
generate_backend_policy.py
Gate 09 — State Locking, Versioning and Security

Generates a least-privilege IAM identity policy for the runtime deployment
role to access the Terraform S3 state backend. The policy intentionally:

  - Allows ListBucket on the bucket (needed for workspace discovery)
  - Allows Get/Put on the state object
  - Allows Get/Put/Delete on the lock object (needed for lock acquire/release)
  - DENIES Delete on the state object (protect persistent state)
  - DENIES DeleteObjectVersion on all objects (protect version history)
  - DENIES bucket-level destructive/configuration actions

This is an identity policy, not a bucket policy. Attach it to the deployment
role via the IAM console (Roles > role > Add permissions > Create inline policy)
or via an instructor-approved CLI procedure. Do NOT replace the Gate 08 TLS
bucket policy with this output.

Usage (from the main-project directory, after running bootstrap_state.sh):

    source .bootstrap-venv/bin/activate    # if using the venv
    # Export verified values from terraform.tfvars / backend.hcl:
    export ACCOUNT=<your-12-digit-account-id>
    export REGION=us-east-1
    export BUCKET=<bucket-name-from-backend.hcl>
    export KEY=module1/lab4a/terraform.tfstate
    python generate_backend_policy.py
"""

import json
import os
import re
from pathlib import Path

account = os.environ["ACCOUNT"]
region = os.environ["REGION"]
bucket = os.environ["BUCKET"]
key = os.environ["KEY"]

assert re.fullmatch(r"[0-9]{12}", account), "Invalid account ID"
assert region == "us-east-1", "This lab targets us-east-1"
assert re.fullmatch(r"[a-z][a-z0-9-]{1,38}[a-z0-9]-" + account + "-us-east-1", bucket), "Unexpected bucket name pattern"
assert len(bucket) <= 63, "Bucket name too long"
assert key == "module1/lab4a/terraform.tfstate", "Unexpected state key"

arn = f"arn:aws:s3:::{bucket}"
state = f"{arn}/{key}"
lock = state + ".tflock"

policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "ListBackend",
            "Effect": "Allow",
            "Action": "s3:ListBucket",
            "Resource": arn,
        },
        {
            "Sid": "ReadWriteState",
            "Effect": "Allow",
            "Action": ["s3:GetObject", "s3:PutObject"],
            "Resource": state,
        },
        {
            "Sid": "ManageLock",
            "Effect": "Allow",
            "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"],
            "Resource": lock,
        },
        {
            "Sid": "DenyStateDeletion",
            "Effect": "Deny",
            "Action": ["s3:DeleteObject", "s3:DeleteObjectVersion"],
            "Resource": state,
        },
        {
            "Sid": "DenyVersionDeletion",
            "Effect": "Deny",
            "Action": "s3:DeleteObjectVersion",
            "Resource": arn + "/*",
        },
        {
            "Sid": "DenyBackendControlChanges",
            "Effect": "Deny",
            "Action": [
                "s3:DeleteBucket",
                "s3:PutBucketVersioning",
                "s3:PutBucketPolicy",
                "s3:DeleteBucketPolicy",
                "s3:PutBucketPublicAccessBlock",
                "s3:PutEncryptionConfiguration",
                "s3:PutBucketOwnershipControls",
                "s3:PutLifecycleConfiguration",
                "s3:PutReplicationConfiguration",
                "s3:PutBucketAcl",
            ],
            "Resource": arn,
        },
    ],
}

output_path = Path("backend-runtime-policy.json")
with output_path.open("x") as f:  # exclusive create; refuses to overwrite
    json.dump(policy, f, indent=2)
    f.write("\n")

print(f"Written to {output_path}")
print("Review with: python -m json.tool backend-runtime-policy.json")
print("Ignore backend-runtime-policy.json in Git (account-specific).")
