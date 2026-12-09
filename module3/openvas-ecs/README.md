# OpenVAS on ECS: monthly internal VPC scans

This stack runs Greenbone Community Edition (OpenVAS) as an ephemeral ECS task on EC2. It is launched monthly by EventBridge Scheduler, reports go to S3, and you operate it with `scanctl`.

```
EventBridge Scheduler (monthly) ─┐
scanctl run (ad hoc) ────────────┴─► ECS RunTask ─► capacity provider scales ASG 0 → 1
                                                     │
                       ┌─────────────── one ECS task (awsvpc ENI in your private subnet) ───────────────┐
                       │ feed data containers → copy feeds into task volumes → exit                       │
                       │ redis · pg-gvm · gvmd · openvasd (notus) · ospd-openvas (privileged)              │
                       │ runner (essential): wait for feeds → create target/task → scan → export → exit   │
                       └──────────────────────────────────────────────────────────────────────────────────┘
                                                     │ runner exits → task stops → ASG 1 → 0
                                                     ▼
                         s3://<bucket>/reports/YYYY/MM/<run_id>/{report.xml,report.csv,report.txt,summary.json}
```

## Design decisions

| Decision | Why |
|---|---|
| ECS **on EC2**, not Fargate | `ospd-openvas` needs NET_ADMIN/NET_RAW and unconfined seccomp. Fargate allows neither. |
| **Scale to zero** between runs | A monthly cadence doesn't justify an always-on host. You pay only while a scan runs. |
| **Fresh state every run** (task-scoped volumes) | Feeds are always current, there's no Postgres-on-EFS, and no state to back up or migrate. The cost is 1–3 h of feed loading at the start of each run, which is fine for a monthly scan with no deadline. |
| GMP over a **Unix socket only** | gvmd is never exposed on the network. The default `admin/admin` account exists only inside the task and is discarded afterwards. |
| Runner speaks **raw GMP XML** | It doesn't depend on python-gvm's version-specific helper signatures. |
| No GSA/web UI | You asked for CLI only. The S3 XML report can be imported into a GSA elsewhere if you ever want one. |

**Trade-off:** because every run starts with an empty database, there are no "delta" reports across months inside gvmd. Diff `summary.json` or the CSVs between months instead, or ask and I'll add a diff step to the runner.

## Prerequisites

- Private subnets in a VPC that can **route to every target VPC** (peering or Transit Gateway).
- **Outbound internet through NAT** from those subnets, for `registry.community.greenbone.net` image pulls, ECR, S3, CloudWatch Logs and SSM. VPC endpoints for ECR/S3/Logs/SSM reduce NAT traffic, but the Greenbone registry still needs NAT. Alternatively, mirror those images into ECR.
- **Target security groups and NACLs** must allow inbound from the scanner. In the same VPC or across peering, reference the `scanner_security_group_id` output. Across a TGW, allow the scanner subnet CIDRs.
- Locally: Terraform ≥ 1.6, AWS CLI v2, `jq`, Docker (to build the runner), and the Session Manager plugin (for `exec`/`gvm`).

## Deploy

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars   # fill in VPC, subnets, targets
terraform init
terraform apply

cd ..
chmod +x scanctl
./scanctl build            # build + push the runner image to the new ECR repo
./scanctl run 10.10.5.0/24 # smoke test on a small range first
./scanctl logs -f
```

To ship a new runner version, bump `runner_image_tag` in tfvars (the repo uses immutable tags), then run `scanctl build` and `terraform apply`.

## Operating

```bash
scanctl status                      # what's running
scanctl logs -f                     # runner progress (feeds → scan % → upload)
scanctl logs -f ospd-openvas        # scanner logs
scanctl gvm '<get_tasks/>'          # raw GMP against the live gvmd
scanctl gvm '<get_feeds/>'
scanctl exec                        # shell in the runner (gvm-cli available)
scanctl reports 2026/12             # list runs
scanctl fetch reports/2026/12/20261201T080000Z
scanctl stop                        # abort (no report). For a graceful stop with a partial report:
scanctl gvm '<stop_task task_id="..."/>'
```

`scanctl schedule on|off` re-applies Terraform with `schedule_enabled`. Set it in `terraform.tfvars` to make the change permanent.

## Timeline of a run

1. **0–5 min:** an instance launches and joins the cluster. The task sits in PROVISIONING, then PENDING while images pull (several GB).
2. **~1–3 h:** gvmd loads NVTs, SCAP and CERT data. The runner logs `feeds still loading`, and gives up after `FEED_WAIT_HOURS` (default 8).
3. **Scan:** the duration depends on host count, port list and `max_hosts`/`max_checks`. It is capped by `max_scan_hours` (default 168), after which the scan is stopped and a partial report is still exported.
4. **Export:** XML (source of truth), CSV, TXT and `summary.json` go to S3. The task then stops and the instance terminates.

Runner exit codes: `0` = Done, `2` = stopped/interrupted/timed out (partial report uploaded), `1` = failed before a report existed. The ECS task's `stoppedReason` and the runner container's exit code show which one happened.

## Tuning

- **Alive test:** AWS security groups often drop ICMP. The default is `ICMP & TCP-ACK Service Ping`. Use `Consider Alive` if hosts are being missed; it is slower on sparse /16s.
- **Port list:** the default is All IANA TCP. Set `port_list_id = "730ef368-57e2-11e1-a90f-406186ea4fc5"` to add the Nmap top 100 UDP ports.
- **Big target sets:** raise `instance_type` (e.g. `m6i.2xlarge`) together with `task_memory_mib` and `max_hosts`.
- **Authenticated scans:** not wired up yet. The next step would be credentials from Secrets Manager → `create_credential` → `ssh_credential`/`smb_credential` on the target.

## Things to verify on first deployment

- The task definition mirrors Greenbone's current community compose file (feed release 24.10, openvasd in Notus mode). If Greenbone changes container names, mounts or commands, diff against https://greenbone.github.io/docs/latest/22.4/container/ and adjust `terraform/task.tf`.
- The feed data containers are expected to copy their data and **exit 0** when `KEEP_ALIVE` is unset (compose sets `KEEP_ALIVE=1` only to keep them listed as running). If one keeps running, everything that depends on it will wait and never start. In that case, check its logs (`scanctl logs <name>`).
- `ospd-openvas` runs `privileged = true` because ECS can't set `seccomp=unconfined`. If your policy forbids privileged containers, try `linuxParameters.capabilities.add = ["NET_ADMIN","NET_RAW"]` alone and confirm scans still detect hosts.
- Pin `greenbone_image_tag` once a run succeeds, so monthly runs are reproducible.
