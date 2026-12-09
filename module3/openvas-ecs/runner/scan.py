#!/usr/bin/env python3
"""OpenVAS scan runner.

Runs as the essential container in the ECS scan task:
  1. wait for gvmd's GMP socket
  2. wait until feeds are loaded (scan config, port list, scanner reachable)
  3. create target + task, start the scan, poll to completion
  4. export XML / CSV / TXT reports + summary.json to S3
  5. exit, which stops the task and lets the host scale to zero

GMP is spoken as raw XML through python-gvm's send_command, so it doesn't
depend on python-gvm's version-specific helper signatures.

Exit codes: 0 = scan Done, 2 = stopped/interrupted/timed out (partial report
still uploaded), 1 = error before a report existed.
"""

import base64
import json
import logging
import os
import sys
import time
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone

import boto3
from gvm.connections import UnixSocketConnection
from gvm.errors import GvmError
from gvm.protocols.gmp import Gmp
from gvm.transforms import EtreeCheckCommandTransform
from lxml import etree

log = logging.getLogger("runner")

# Built-in object IDs shipped with the Greenbone feed
OPENVAS_SCANNER_ID = "08b69003-5fc2-4037-a479-93b440211c73"
FMT_XML = "a994b278-1f62-11e1-96ac-406186ea4fc5"
FMT_CSV = "c1645568-627a-11e3-a660-406186ea4fc5"
FMT_TXT = "a3810a62-1f62-11e1-9219-406186ea4fc5"

TERMINAL_OK = {"Done"}
TERMINAL_BAD = {"Stopped", "Interrupted"}


def env(name, default=None, required=False):
    val = os.environ.get(name, default)
    if required and not val:
        log.error("missing required env var %s", name)
        sys.exit(1)
    return val


def csv_env(name):
    return [h.strip() for h in (os.environ.get(name) or "").split(",") if h.strip()]


CFG = {
    "socket": env("GVMD_SOCKET", "/run/gvmd/gvmd.sock"),
    "user": env("GVM_USERNAME", "admin"),
    "password": env("GVM_PASSWORD", "admin"),
    "targets": csv_env("TARGETS"),
    "exclude": csv_env("EXCLUDE_HOSTS"),
    "alive_test": env("ALIVE_TEST", "ICMP & TCP-ACK Service Ping"),
    "config_id": env("SCAN_CONFIG_ID", "daba56c8-73ec-11df-a475-002264764cea"),
    "port_list_id": env("PORT_LIST_ID", "33d0cd82-57c6-11e1-8ed1-406186ea4fc5"),
    "max_hosts": env("MAX_HOSTS", "20"),
    "max_checks": env("MAX_CHECKS", "4"),
    "max_scan_hours": float(env("MAX_SCAN_HOURS", "168")),
    "feed_wait_hours": float(env("FEED_WAIT_HOURS", "8")),
    "min_qod": env("MIN_QOD", "70"),
    "bucket": env("S3_BUCKET"),
    "prefix": env("S3_PREFIX", "reports").strip("/"),
    "scan_name": env("SCAN_NAME", "openvas-scan"),
    "poll_seconds": int(env("POLL_SECONDS", "60")),
}


# ---------------------------------------------------------------- GMP helpers

@contextmanager
def gmp_session():
    """Fresh authenticated session. Short-lived on purpose: scans run for hours."""
    conn = UnixSocketConnection(path=CFG["socket"], timeout=900)
    with Gmp(connection=conn, transform=EtreeCheckCommandTransform()) as gmp:
        gmp.authenticate(CFG["user"], CFG["password"])
        yield gmp


def cmd(gmp, element):
    xml = element if isinstance(element, str) else etree.tostring(element, encoding="unicode")
    return gmp.send_command(xml)


def el(tag, text=None, **attrs):
    e = etree.Element(tag, **{k: str(v) for k, v in attrs.items()})
    if text is not None:
        e.text = str(text)
    return e


def sub(parent, tag, text=None, **attrs):
    e = etree.SubElement(parent, tag, **{k: str(v) for k, v in attrs.items()})
    if text is not None:
        e.text = str(text)
    return e


# ---------------------------------------------------------------- readiness

def wait_for_socket(deadline):
    log.info("waiting for gvmd socket %s", CFG["socket"])
    while time.time() < deadline:
        if os.path.exists(CFG["socket"]):
            try:
                with gmp_session() as gmp:
                    ver = cmd(gmp, "<get_version/>").findtext("version")
                    log.info("connected to gvmd, GMP %s", ver)
                    return
            except (GvmError, OSError) as exc:
                log.info("gvmd not ready yet: %s", exc)
        time.sleep(30)
    raise TimeoutError("gvmd socket never became available")


def feeds_ready(gmp):
    feeds = cmd(gmp, "<get_feeds/>")
    syncing = [f.findtext("name") for f in feeds.iter("feed") if f.find("currently_syncing") is not None]
    if syncing:
        log.info("feeds still loading: %s", ", ".join(n or "?" for n in syncing))
        return False

    try:
        cfg = cmd(gmp, el("get_configs", config_id=CFG["config_id"]))
        nvt_count = int((cfg.findtext(".//config/nvt_count") or "0").strip() or 0)
        if nvt_count == 0:
            log.info("scan config present but has no NVTs yet")
            return False
        cmd(gmp, el("get_port_lists", port_list_id=CFG["port_list_id"]))
        cmd(gmp, el("get_report_formats", report_format_id=FMT_CSV))
    except GvmError as exc:
        log.info("data objects not loaded yet: %s", exc)
        return False

    try:
        resp = cmd(gmp, el("verify_scanner", scanner_id=OPENVAS_SCANNER_ID))
        log.info("scanner verified, version %s", resp.findtext("version"))
    except GvmError as exc:
        log.info("scanner not reachable yet: %s", exc)
        return False

    log.info("feeds ready: scan config has %d NVTs", nvt_count)
    return True


def wait_for_feeds(deadline):
    while time.time() < deadline:
        try:
            with gmp_session() as gmp:
                if feeds_ready(gmp):
                    return
        except (GvmError, OSError) as exc:
            log.info("readiness check failed: %s", exc)
        time.sleep(120)
    raise TimeoutError("feeds did not finish loading in time")


# ---------------------------------------------------------------- scan

def create_and_start(run_id):
    with gmp_session() as gmp:
        target = el("create_target")
        sub(target, "name", f"{CFG['scan_name']}-{run_id}")
        sub(target, "hosts", ",".join(CFG["targets"]))
        if CFG["exclude"]:
            sub(target, "exclude_hosts", ",".join(CFG["exclude"]))
        sub(target, "port_list", id=CFG["port_list_id"])
        sub(target, "alive_tests", CFG["alive_test"])
        target_id = cmd(gmp, target).get("id")
        log.info("created target %s for %s", target_id, ",".join(CFG["targets"]))

        task = el("create_task")
        sub(task, "name", f"{CFG['scan_name']}-{run_id}")
        sub(task, "config", id=CFG["config_id"])
        sub(task, "target", id=target_id)
        sub(task, "scanner", id=OPENVAS_SCANNER_ID)
        prefs = sub(task, "preferences")
        for key in ("max_hosts", "max_checks"):
            p = sub(prefs, "preference")
            sub(p, "scanner_name", key)
            sub(p, "value", CFG[key])
        task_id = cmd(gmp, task).get("id")

        report_id = cmd(gmp, el("start_task", task_id=task_id)).findtext("report_id")
        log.info("started task %s, report %s", task_id, report_id)
        return task_id, report_id


def wait_for_scan(task_id):
    deadline = time.time() + CFG["max_scan_hours"] * 3600
    last = None
    while True:
        try:
            with gmp_session() as gmp:
                t = cmd(gmp, el("get_tasks", task_id=task_id)).find("task")
                status, progress = t.findtext("status"), t.findtext("progress")
                if (status, progress) != last:
                    log.info("scan status=%s progress=%s%%", status, progress)
                    last = (status, progress)
                if status in TERMINAL_OK | TERMINAL_BAD:
                    return status
                if time.time() > deadline:
                    log.warning("max scan time reached, stopping task")
                    cmd(gmp, el("stop_task", task_id=task_id))
        except (GvmError, OSError) as exc:
            log.warning("status poll failed (will retry): %s", exc)
        time.sleep(CFG["poll_seconds"])


# ---------------------------------------------------------------- export

def fetch_report(report_id, fmt_id):
    filt = f"apply_overrides=0 min_qod={CFG['min_qod']} rows=-1 first=1 sort-reverse=severity"
    with gmp_session() as gmp:
        resp = cmd(gmp, el(
            "get_reports", report_id=report_id, format_id=fmt_id,
            filter=filt, details=1, ignore_pagination=1,
        ))
    report = resp.find("report")
    if fmt_id == FMT_XML:
        return etree.tostring(report, pretty_print=True, xml_declaration=True, encoding="UTF-8"), report
    rf = report.find("report_format")
    payload = (rf.tail if rf is not None else report.text) or ""
    return base64.b64decode(payload.strip()), None


def summarize(report_xml, meta):
    results = report_xml.findall(".//results/result")
    by_threat = Counter(r.findtext("threat") or "Unknown" for r in results)
    hosts = {(r.findtext("host") or "").strip() for r in results}
    hosts.discard("")
    top = sorted(
        (
            {
                "host": (r.findtext("host") or "").strip(),
                "port": r.findtext("port"),
                "name": r.findtext("name"),
                "severity": float(r.findtext("severity") or 0),
                "oid": (r.find("nvt").get("oid") if r.find("nvt") is not None else None),
            }
            for r in results
        ),
        key=lambda x: x["severity"],
        reverse=True,
    )[:25]
    return {
        **meta,
        "result_count": len(results),
        "results_by_threat": dict(by_threat),
        "hosts_with_results": len(hosts),
        "top_findings": top,
    }


def upload(key, body, content_type):
    boto3.client("s3").put_object(
        Bucket=CFG["bucket"], Key=key, Body=body, ContentType=content_type
    )
    log.info("uploaded s3://%s/%s (%d bytes)", CFG["bucket"], key, len(body))


def export(report_id, run_id, status, started):
    now = datetime.now(timezone.utc)
    base = f"{CFG['prefix']}/{now:%Y/%m}/{run_id}"

    xml_bytes, report_xml = fetch_report(report_id, FMT_XML)
    upload(f"{base}/report.xml", xml_bytes, "application/xml")

    for fmt, name, ctype in ((FMT_CSV, "report.csv", "text/csv"), (FMT_TXT, "report.txt", "text/plain")):
        try:
            data, _ = fetch_report(report_id, fmt)
            upload(f"{base}/{name}", data, ctype)
        except Exception as exc:  # keep going; XML is the source of truth
            log.warning("could not export %s: %s", name, exc)

    summary = summarize(report_xml, {
        "run_id": run_id,
        "status": status,
        "started_utc": started.isoformat(),
        "finished_utc": now.isoformat(),
        "targets": CFG["targets"],
        "excluded": CFG["exclude"],
        "scan_config_id": CFG["config_id"],
        "port_list_id": CFG["port_list_id"],
        "min_qod": int(CFG["min_qod"]),
    })
    upload(f"{base}/summary.json", json.dumps(summary, indent=2).encode(), "application/json")
    log.info("summary: %s", json.dumps(summary["results_by_threat"]))


# ---------------------------------------------------------------- main

def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        stream=sys.stdout,
    )
    if not CFG["targets"]:
        log.error("TARGETS is empty")
        return 1
    if not CFG["bucket"]:
        log.error("S3_BUCKET is empty")
        return 1

    started = datetime.now(timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    log.info("run %s: targets=%s exclude=%s", run_id, CFG["targets"], CFG["exclude"])

    feed_deadline = time.time() + CFG["feed_wait_hours"] * 3600
    wait_for_socket(feed_deadline)
    wait_for_feeds(feed_deadline)

    task_id, report_id = create_and_start(run_id)
    status = wait_for_scan(task_id)
    export(report_id, run_id, status, started)

    if status in TERMINAL_OK:
        log.info("scan complete")
        return 0
    log.warning("scan ended with status %s; partial report uploaded", status)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        log.exception("runner failed")
        sys.exit(1)
