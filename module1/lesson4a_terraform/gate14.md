# SEIR Foundations | Module 1 | Special Lab 4A
# Gate 14 — Balerica Bank Application Validation

**Duration:** 90–120 minutes. **Prerequisites:** Gates 01–13 completed. **Scope:** dedicated student lab, synthetic data only. No new infrastructure is required.

## 1. Mission

A successful Terraform apply is not proof of a working application. Validate AWS, Linux, systemd, Python, COBOL, SQLite and business behavior independently. Establish a baseline for the future Aurora migration. Do not reinstall the application to conceal an AMI defect.

## 2. Acceptance criteria

- Correct AWS account, custom VPC, subnet, AMI and security group.
- EC2 running with passing status checks; IMDSv2 required.
- Enabled and active non-root banking service; TCP 8000 listening.
- Local and authorized remote HTTP status and account lookup succeed.
- COBOL binaries available and executable; SQLite integrity check returns `ok`.
- Optional approved synthetic payment reconciles against the account and transaction ledger.
- No unexpected Terraform changes; evidence contains no secrets or state.

## 3. Workstation preflight

Run in `lesson4a_terraform` using the same authorized credentials and backend as Gate 12. Compare STS account to `expected_account_id` in tfvars. Stop on mismatch. Do not switch workspaces or initialize another backend to fix an error.

```bash
aws sts get-caller-identity
terraform workspace show
terraform validate
terraform state list
INSTANCE_ID=$(terraform output -raw instance_id)
VPC_ID=$(terraform output -raw vpc_id)
SUBNET_ID=$(terraform output -raw instance_subnet_id)
SG_ID=$(terraform output -raw security_group_id)
PUBLIC_IP=$(terraform output -raw instance_public_ip)
APP_URL=$(terraform output -raw application_url)
```

Expected workspace: default. Expected managed resources: 29, excluding data sources. Inspect the addresses, not just the count.

## 4. AWS infrastructure validation

```bash
aws ec2 wait instance-status-ok --region us-east-1 --instance-ids "$INSTANCE_ID"
aws ec2 describe-instances --region us-east-1 --instance-ids "$INSTANCE_ID" \
  --query 'Reservations[0].Instances[0].{State:State.Name,VPC:VpcId,Subnet:SubnetId,AMI:ImageId,IP:PublicIpAddress,SG:SecurityGroups,Metadata:MetadataOptions}'
aws ec2 describe-vpcs --region us-east-1 --vpc-ids "$VPC_ID" \
  --query 'Vpcs[0].{ID:VpcId,Default:IsDefault,CIDR:CidrBlock}'
aws ec2 describe-route-tables --region us-east-1 \
  --filters "Name=association.subnet-id,Values=$SUBNET_ID"
aws ec2 describe-security-group-rules --region us-east-1 \
  --filters "Name=group-id,Values=$SG_ID"
```

Compare actual values to Terraform outputs and tfvars. Confirm nondefault VPC, active IGW route, only intended SG, TCP 22 and 8000 from approved /32, and required metadata tokens. Review EC2 volume encryption. Do not widen ingress for testing. AWS status checks do not test FastAPI.

## 5. Remote HTTP smoke test

From the authorized workstation only:

```bash
curl --fail --show-error --connect-timeout 5 --max-time 15 "$APP_URL/status"
curl --fail --show-error --connect-timeout 5 --max-time 15 "$APP_URL/accounts/100001"
```

Expect HTTP 200 and meaningful JSON. Verify the returned account is the intended synthetic account. A 200 alone is not sufficient. This lab uses HTTP, not TLS: never send real customer data, passwords or tokens. If your public IP changed, use the approved Terraform change workflow to update the /32.

## 6. SSH and operating system checks

Use your matching key and verify the SSH host key using a trusted source. Replace the example path with your local key path.

```bash
ssh -i /path/to/student-key.pem ec2-user@"$PUBLIC_IP"
```

On EC2:

```bash
cat /etc/os-release
uname -m
id
uptime
df -h /opt/balerica-bank
free -h
ls -ld /opt/balerica-bank /opt/balerica-bank/data
```

Expected Amazon Linux 2023, x86_64, adequate free storage and memory. Do not change ownership recursively or use chmod 777.

## 7. Service and listener validation

```bash
systemctl is-enabled balerica-bank.service
systemctl is-active balerica-bank.service
systemctl show balerica-bank.service -p User -p Group -p WorkingDirectory -p MainPID -p NRestarts
sudo systemctl status balerica-bank.service --no-pager
sudo ss -ltnp 'sport = :8000'
sudo journalctl -u balerica-bank.service -b -n 50 --no-pager
```

Expected enabled, active, non-root service, correct working directory, and listener on 0.0.0.0:8000. Inspect logs locally; redact before sharing. A restart counter increasing repeatedly indicates a problem even if the service appears active.

## 8. Python and COBOL runtime

Gate 04 uses `/opt/balerica-bank/.venv`; if your approved image uses another path, use the actual ExecStart interpreter.

```bash
cd /opt/balerica-bank
.venv/bin/python --version
.venv/bin/python -c 'import fastapi, uvicorn, sqlite3; print("Python imports OK")'
command -v cobc
cobc -V
ls -l cobol/bin
file cobol/bin/*
```

Check that the account lookup and payment binaries are present and executable by the service user. Use the installed binary names, not guessed names. A compiler version does not prove the bridge works. The HTTP account lookup exercises the application path. Do not manually invoke payment binaries against the live lab data files.

## 9. SQLite validation (read-only)

```bash
sqlite3 -readonly /opt/balerica-bank/data/bank.db 'PRAGMA integrity_check;'
sqlite3 -readonly /opt/balerica-bank/data/bank.db '.tables'
sqlite3 -readonly /opt/balerica-bank/data/bank.db 'PRAGMA table_info(accounts);'
sqlite3 -readonly /opt/balerica-bank/data/bank.db 'PRAGMA table_info(transactions);'
sqlite3 -readonly /opt/balerica-bank/data/bank.db 'SELECT COUNT(*) FROM accounts;'
```

Expected integrity result `ok`, accounts and transactions tables, and synthetic account rows. Inspect actual schema before writing queries. Do not assume balances equal original seed values if earlier tests posted payments. Do not delete journal/WAL files, reseed or edit balances. If sqlite3 CLI is missing, use the installed Python sqlite3 module with URI `file:/opt/balerica-bank/data/bank.db?mode=ro` and `uri=True`.

## 10. Local application tests

```bash
curl -fsS --max-time 10 http://127.0.0.1:8000/status
curl -fsS --max-time 10 http://127.0.0.1:8000/accounts/100001
curl -fsS --max-time 10 http://127.0.0.1:8000/openapi.json | python3 -c 'import json,sys; print("\n".join(json.load(sys.stdin)["paths"]))'
```

Compare local and remote results. Inspect OpenAPI for the actual API contract. Do not assume a particular response envelope across AMI revisions. If local succeeds but remote fails, investigate network and client IP before modifying the application.

## 11. Automated read-only application checker

Create `check_gate14.py` on the authorized workstation. This checker uses only Python standard library and does not send payments. It checks HTTP status, JSON structure, API contract and account identity. Human review of business fields is still required.

```python
import argparse
import json
import sys
from urllib.request import urlopen
from urllib.parse import urlsplit


def get_json(base, path):
    with urlopen(base + path, timeout=15) as response:
        if response.status != 200:
            raise ValueError(f"{path}: HTTP {response.status}")
        if urlsplit(response.geturl()).netloc != urlsplit(base).netloc:
            raise ValueError(f"{path}: unexpected redirect")
        return json.load(response)


def contains_account(value, expected):
    if isinstance(value, dict):
        return any(
            (key in {"account_id", "accountId", "ACCOUNT_ID"}
             and str(item) == expected)
            or contains_account(item, expected)
            for key, item in value.items()
        )
    if isinstance(value, list):
        return any(contains_account(item, expected) for item in value)
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    parsed = urlsplit(base)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment:
        parser.error("Supply the authorized application base URL only")
    try:
        status = get_json(base, "/status")
        if not isinstance(status, dict) or not status:
            raise ValueError("Unexpected status response")
        print("PASS: status endpoint returned JSON object; inspect health fields")
        spec = get_json(base, "/openapi.json")
        paths = spec["paths"]
        for path, method in [("/status", "get"), ("/accounts/{account_id}", "get"), ("/payments", "post"), ("/transactions", "get")]:
            if method not in paths.get(path, {}):
                raise ValueError(f"Missing API operation: {method} {path}")
        print("PASS: expected API operations present")
        account = get_json(base, "/accounts/100001")
        if not contains_account(account, "100001"):
            raise ValueError("Account identity not confirmed; inspect actual response schema")
        print("PASS: synthetic account identity confirmed")
        print("PASS: read-only HTTP checks; business and infrastructure review still required")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
```

```bash
python3 check_gate14.py "$APP_URL"
```

The account field and route contract must match your installed revision. If they differ, inspect OpenAPI and the actual response with the instructor; do not remove checks just to get a green result. The checker does not prove COBOL or database correctness independently, and does not print account contents.

## 12. Optional controlled business transaction

Instructor approval required. Use only your dedicated synthetic database. No concurrent traffic generator, no other writers, no real data. A payment changes application data, not Terraform configuration. Do not run this exercise if the account is inactive, has insufficient funds, or the API contract differs.

First record the current account balance and transaction list locally. Inspect the actual payment schema in OpenAPI. The expected original lab contract uses `reference`, `account_id`, `amount`, `currency`.

```bash
curl -fsS --max-time 15 "$APP_URL/accounts/100001"
curl -fsS --max-time 15 "$APP_URL/transactions"
REF="G14$(date +%s)"
printf 'Record this unique reference before submitting: %s\n' "$REF"
```

Submit exactly once, after approval. Use the same shell so REF is preserved. No automatic retries.

```bash
curl --show-error --max-time 20 -w '\nHTTP %{http_code}\n' \
  -H 'Content-Type: application/json' \
  -X POST "$APP_URL/payments" \
  -d "{\"reference\":\"$REF\",\"account_id\":\"100001\",\"amount\":1.00,\"currency\":\"USD\"}"
```

Expected successful business status POSTED and HTTP 200 for the original API. Verify the actual response, then retrieve the account and transactions again. Confirm balance decreased by exactly USD 1.00 (compare in cents), and exactly one corresponding ledger entry exists. Record transaction ID/reference if exposed. If the request times out, do not retry: inspect the ledger and logs to determine whether it committed. The legacy implementation is not assumed to provide idempotency or concurrency safety. If reconciliation fails, stop and escalate. Do not manually reverse the transaction by editing SQLite. The synthetic payment may remain as lab history.

## 13. Optional reboot persistence test

Only with instructor approval and no active transaction. Record instance ID and current balance, then from the workstation use `aws ec2 reboot-instances --region us-east-1 --instance-ids "$INSTANCE_ID"`. This is a deliberate operational action, not a Terraform configuration change. Wait for the instance and application to return; status waiters alone can return before reboot completes. Confirm a new boot time with `uptime -s`, service enabled/active, account and transaction persistence, and remote checker success. Do not stop/start or replace the instance as a substitute. If not approved, mark this exercise skipped.

## 14. Troubleshooting matrix

| Symptom | Investigate first |
|---|---|
| EC2 status failure | EC2 console and system logs |
| SSH timeout | Client /32, route, NACL, public IP |
| SSH permission denied | Key, user, host identity |
| Local HTTP refused | systemd, listener, journal |
| Local works, remote fails | SG, NACL, route, client IP, host firewall |
| HTTP 500 on account lookup | Bridge logs, executable permissions, data paths |
| SQLite locked | Active writers, transactions; do not delete lock/journal files |
| Payment timeout | Ledger and logs; never blindly retry |
| AMI defect | Correct builder, create approved new AMI; plan replacement separately |

## 15. Terraform convergence

Exit SSH and return to the Terraform project. Run:

```bash
terraform plan -lock-timeout=30s -detailed-exitcode
```

0 means no changes, 1 means error, 2 means proposed changes. Investigate any nonzero result; do not apply automatically. A no-change plan does not verify SQLite balances or application health. Terraform manages infrastructure, not individual banking transactions.

## 16. Evidence and deliverables

Create `gate14-evidence.md` containing date, masked account ID, test names, PASS/FAIL/SKIPPED, sanitized observations, and remediation or ticket reference. Include pre/post synthetic balances and ledger reconciliation only if the optional payment was approved. Keep evidence in the approved class location. Never commit private keys, state, saved plans, database files, credentials, full logs or real customer data.

## 17. Sith policy

- Thou shalt not confuse a running instance with a functioning application.
- Thou shalt not open SSH or HTTP to the world to make a test pass.
- Thou shalt not delete state, HCL, database files or journals to conceal a failure.
- Thou shalt not retry a financial transaction whose outcome is unknown.
- Thou shalt not claim a test passed when it was skipped.

Chewbacca wants a reconciled ledger, not a screenshot of a green EC2 icon.

## 18. Assessment and instructor key

1. Does EC2 status OK prove FastAPI is running? No.
2. Does a successful Terraform apply prove business correctness? No.
3. What starts the application after reboot? Enabled systemd unit.
4. Why use local and remote HTTP tests? Isolate application versus network faults.
5. Why verify the service user? Least privilege and file access.
6. What does `PRAGMA integrity_check` verify? SQLite structural integrity, not business correctness.
7. Does `cobc -V` prove COBOL processing works? No.
8. What does the account lookup exercise? HTTP, application and legacy bridge path.
9. Why inspect OpenAPI? Confirm actual deployed contract.
10. Why capture the balance before a payment? Establish reconciliation baseline.
11. What if a payment times out? Investigate commit outcome before any retry.
12. Does a Terraform plan detect a changed SQLite balance? No.
13. Why not use real data? Lab HTTP and application controls are not production-grade.
14. Why not replace EC2 to fix a transient error? Data loss and unnecessary infrastructure change.
15. What is the future Aurora baseline? Verified API behavior and reconciled business transactions.

## 19. Completion checklist

- [ ] AWS identity and infrastructure verified.
- [ ] OS, service, listener and runtime verified.
- [ ] SQLite integrity and synthetic account lookup verified.
- [ ] Local and remote API checks passed.
- [ ] Automated checker executed and findings reviewed.
- [ ] Optional payment and reboot documented as passed or skipped with reason.
- [ ] Terraform convergence confirmed.
- [ ] Sanitized evidence submitted.

## 20. References

- https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/monitoring-system-instance-status-check.html
- https://www.sqlite.org/pragma.html#pragma_integrity_check
- https://fastapi.tiangolo.com/tutorial/first-steps/
- https://developer.hashicorp.com/terraform/cli/commands/plan

**Next:** Gate 15 — Git, configuration management and drift.
